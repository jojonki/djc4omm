# /// script
# requires-python = ">=3.11"
# dependencies = ["trimesh","numpy","scipy","networkx","manifold3d","rtree","shapely>=2"]
# ///
"""djc4omm v2（A04） の組み立て、購入部品の占有範囲と干渉検査。長さは mm。"""
from itertools import combinations
import json
from math import radians, sin, cos, pi, dist
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile
import numpy as np
import trimesh as tm
from build import box, cyl, tube, overlap, rot, CLI, NAMES, flatten

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / 'models/v2'
H, TOP = 22.65, 32.4
DISC = H + 11.2 + 4
HEIGHT = DISC + 1.2
TAB = TOP - 28.3         # v1 のボタン寸法図による端子先端。実物の突き出しを要確認。
POCKET = 1.0
WIRE_DROP = 1.5          # 端子先端より下に見込むはんだと線
X, Y = 0, -39.25
KEYS = {k: (84*sin(radians(a)), -84*cos(radians(a))) for k, a in zip('DFJK', (-54,-26,26,54))}
POSTS = [(X+s*39.35,Y+t*17.75) for s in (-1,1) for t in (-1,1)]
PCB = 8.6
PIN = 6.0                # 樹脂部の下に出るピン。一般的な長さで、実物は要確認。切らずに使う
TAIL = PIN-1             # 試作基板の裏からの突き出し
FLOOR = 2.6
SENSOR_HOLE = 3.55       # 実物は3.5〜3.6
FIX = [(26.6*cos(radians(a)),26.6*sin(radians(a))) for a in (-12,48.5,130.5,192)]
CASE = [(s*x,y) for x,y in ((18,54),(72,-23),(60,-71.5)) for s in (-1,1)]  # v2.scadのbolt_points
PICO = PCB + 1 + 2.54
# 添付図と同じ向き（1番が左、Aが手前）。PicoのUSBも左。
PITCH = 2.54
PX = X + 5*PITCH    # 11〜30番の中央
RAILS = (-23.495, -20.955, 20.955, 23.495)
PADS = [i*PITCH for i in (-5.5,-4.5,-3.5,-2.5,-1.5,1.5,2.5,3.5,4.5,5.5)]
def row_x(i):
    return X + (i-15.5)*PITCH

concat = tm.util.concatenate


def stl(name):
    src = ROOT / 'models/v1' if name in ('ring','nut') else MODEL
    return src / f'stl/{name}.stl'


def printed():
    parts = {}
    for name, z in dict(stand=0, button_cover=TOP, platter_base=H, platter=DISC,
                        grip_plate=DISC, mcu_base=2.6, ring=H-6.8, nut=H-11.5).items():
        m = tm.load(stl(name))
        assert m.is_volume and m.body_count == 1 and abs(m.bounds[0,2]) < .001, name
        assert max(m.extents[:2]) < 256, name
        if name in ('platter', 'button_cover'):
            m.apply_transform(rot(pi,[1,0,0]))
        parts[name] = m.apply_translation([X,Y,z] if name == 'mcu_base' else [0,0,z])
    return parts


def usb_path():
    """外径4の仮配線。長さ27.6のプラグの左で半径15の円弧を描き、奥で床側へ下ろす。"""
    z = PICO+2.4
    end, r = PX-54.5, 15
    pts = [(end-r*sin(a), Y+r*(1-cos(a)),z) for a in np.linspace(0,pi/2,25)]
    for u in np.linspace(0,1,33)[1:]:
        t = u*u*(3-2*u)
        pts.append((end-r+(-40-end+r)*t, Y+r+(33-Y-r)*u, z+(8.6-z)*t))
    return np.array(pts+[(-40,79,8.6)])


def sweep(path, radius):
    # 折れ点を球で補い、直線部分と合わせて配線が通る範囲を検査する。
    return concat([tm.creation.cylinder(radius=radius,segment=[a,b],sections=24) for a,b in zip(path,path[1:])]
                  + [tm.creation.icosphere(subdivisions=2,radius=radius).apply_translation(a) for a in path[1:-1]])


def rounded_route(points):
    """線の束を折らずに通す。折れ点の前後を二次ベジェ曲線でつなぐ。"""
    pts = np.asarray(points, dtype=float)
    route = [pts[0]]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        p,q = b+.45*(a-b), b+.45*(c-b)
        route.extend((1-t)**2*p+2*t*(1-t)*b+t*t*q for t in np.linspace(0,1,7))
    return np.array(route+[pts[-1]])


# AS5600の裏（床まで3.4）は線を横に並べて右へ出す。基板の外で束ね、右手の柱の間を抜けて基板上へ。
SENSOR_FAN = (-8.5,13.5,-5.2,5.2,FLOOR+.4,FLOOR+3.0)  # 線とはんだの空間。高さ2.6
SENSOR_PATH = rounded_route([(14,0,5.8),(19,2,7),(24,7,8),(34,9,9),(40,4,10),(41,-7,14),
                             (35,-16,19),(24,-27,20),(9,-33,20)])


def button_path(k):
    # D/K は基板の左右、F/J は手前で立ち上げる。パッドへの分岐手前までを検査。
    x,y = KEYS[k]
    if k in 'DK':
        pts = [(56,-49,7),(50,-49,9),(47,-49,15),(40,-49,20),(25,-50,21),(14,-51,21)]
    else:
        pts = [(28,-75,7),(23,-73,9),(20,-70,15),(18,-63,18),(14,-58,18)]
    return rounded_route([(x,y,7)] + [(u if x>0 else -u,v,z) for u,v,z in pts])


def electronics():
    z = PCB+1
    holes = [cyl(2.2,8,11,x,y) for x,y in POSTS] + [cyl(3.2,8,11,X+s*36.85,Y) for s in (-1,1)]
    # 基板の外形は四隅を丸めずに検査する。貫通部を除き、基板下は高さ2までのはんだを径2、その先のピンを径0.9で近似。
    m = {'PCB': tm.boolean.difference([box(X-44.45,X+44.45,Y-26.05,Y+26.05,PCB,z)] + holes),
         'Pico': box(PX-25.5,PX+25.5,Y-10.5,Y+10.5,PICO,PICO+1),
         'USB': box(PX-26.8,PX-19.9,Y-4,Y+4,PICO+1,PICO+3.8),
         'DEBUG': box(PX+19.5,PX+24.8,Y-3.2,Y+3.2,PICO+1,PICO+4),
         'plug': box(PX-54.5,PX-26.9,Y-5.5,Y+5.5,PICO-1.1,PICO+5.9)}
    m['lead'] = sweep(usb_path(),2)
    for s in (-1,1):
        y = Y+s*8.89
        m[f'header {s}'] = box(PX-25.4,PX+25.4,y-1.27,y+1.27,z,PICO)
        m[f'solder {s}'] = concat([tm.boolean.union([cyl(2,PCB-2,PCB,row_x(i),y),cyl(.9,PCB-TAIL,PCB-1,row_x(i),y)])
                                 for i in range(11,31)])
    for i,(x,y) in enumerate(POSTS):
        m[f'M2 head {i}'] = cyl(4,z,z+1.6,x,y)
    return m


def hardware():
    m = electronics()
    m['sensor leads'] = sweep(SENSOR_PATH, 2)
    m['sensor fan'] = box(*SENSOR_FAN)
    for k, (x,y) in KEYS.items():
        # v1 の Gravity KS。爪は全周に張り出した最悪条件で見る。
        tabs = [box(x+s*4-.4,x+s*4+.4,y-1.4,y+1.4,TAB,TOP-19) for s in (-1,1)]
        # 端子の下にさらに1.5 mm、周囲に直径16 mmまで横出しの線とはんだの空間を予約。
        m[k] = tm.boolean.union([cyl(28.9,TOP-19.7,TOP,x,y),cyl(35.6,TOP-12,TOP-3.01,x,y),
                                 *tabs,cyl(33.6,TOP,TOP+2.8,x,y),cyl(25.5,TOP+2.8,TOP+5.6,x,y)])
        m[k+' solder'] = cyl(16,TAB-WIRE_DROP,TOP-19.7,x,y)
        m[k+' leads'] = sweep(button_path(k),2)
    for k,z in [('upper',H+3),('lower',H-7)]:
        # v1 同様、圧入後の内輪で検査
        m[k] = concat([tube(10.06,11.6,z,z+7),tube(14.2,16,z,z+7)])
    # M3 × 16。頭は裏の座ぐりの奥、先は下穴に合わせて細くした軸で検査
    for i,(x,y) in enumerate(FIX):
        m[f'M3 fix {i}'] = tm.boolean.union([cyl(6.5,11.4,14,x,y),cyl(2.55,13.9,30,x,y)])
    m['magnet'] = cyl(4,H-12.5,H-10.5)
    m['AS5600'] = tm.boolean.difference([box(-11.6,11.6,-11.6,11.6,6,7.6)] +
                                      [cyl(SENSOR_HOLE,5,9,x,y) for x in (-7.9,7.9) for y in (-7.9,7.9)])
    m['chip'] = box(-2.5,2.5,-2,2,7.6,9.15)
    return m


def check():
    p, h = printed(), hardware()
    all_parts = p | h
    for k,m in p.items():
        print(k, '×'.join(f'{v:.2f}' for v in m.extents))
    assert np.allclose(p['button_cover'].extents, [182.42,167.75,26.8],atol=.03)
    assert np.allclose(p['mcu_base'].extents, [88.9,52.1,6.0],atol=.01)
    assert np.allclose(p['platter'].extents[:2],120)
    assert abs(p['grip_plate'].bounds[1,2]-39.05)<.01
    assert abs(h['magnet'].bounds[0,2]-h['chip'].bounds[1,2]-1)<.01
    assert abs(dist(KEYS['J'],KEYS['K'])-40.64)<.01
    for k,(x,y) in KEYS.items():
        assert abs(h[k].bounds[1,2]-38.0)<.01
        floor = p['stand']
        local = np.linalg.norm(floor.vertices[:,:2]-[x,y],axis=1)
        assert abs(floor.vertices[local<9.01,2].min()-POCKET)<.01
        assert abs(h[k].bounds[0,2]-POCKET-3.1)<.01
        assert abs(h[k+' solder'].bounds[0,2]-POCKET-1.6)<.01
        panel = p['button_cover']
        edge = np.linalg.norm(panel.vertices[:,:2]-[x,y],axis=1)
        assert abs(edge.min()-15.1)<.001 and abs(np.ptp(panel.vertices[edge<15.11,2])-3)<.01
    for x,y in POSTS:
        post = p['mcu_base'].vertices - [x,y,PCB]
        assert abs(np.linalg.norm(post[post[:,2]>-.01,:2],axis=1).min()-.85)<.01
    assert np.allclose(h['PCB'].extents,[88.9,52.1,1])
    assert np.allclose([row_x(i) for i in range(11,31)], PX+np.arange(-9.5,10)*PITCH)
    assert np.allclose([PADS[2],PADS[7]],[-8.89,8.89])
    assert np.isclose(usb_path()[0,0],h['plug'].bounds[0,0])
    assert h['lead'].is_volume and h['sensor leads'].is_volume
    assert np.isclose(h['plug'].bounds[0,2]-h['PCB'].bounds[1,2],1.44)
    # 切らないピンの先と床。右端の30番は台の枠の切り欠きを通る。
    for sign in (-1,1):
        tails = h[f'solder {sign}']
        assert tails.body_count == 20
        assert overlap(tails.copy().apply_translation([0,0,-.99]),p['stand']) < .001
        assert overlap(tails.copy().apply_translation([0,0,-1.01]),p['stand']) > .001
        # 切り欠きの中でピンが横に0.5ずれても枠に当たらない
        for dx,dy in ((.5,0),(-.5,0),(0,.5),(0,-.5)):
            assert overlap(tails.copy().apply_translation([dx,dy,-.99]),p['mcu_base']) < .001
    # 爪。0.1持ち上げると四隅が穴のふちに掛かる。基板を外側の台が支える
    board = h['AS5600']
    assert overlap(board.copy().apply_translation([0,0,.1]),p['stand']) > .02
    assert overlap(board.copy().apply_translation([0,0,-.1]),p['stand']) > .5
    for x,y in CASE:    # M3 × 12。通し穴を抜け、カバーの下穴に掛かる
        assert overlap(cyl(3.3,-1,7,x,y),p['stand']) < .001 < overlap(cyl(2.9,6,14,x,y),p['button_cover'])
    for x,y in FIX:
        assert overlap(cyl(2.9,H,30,x,y),p['platter_base']) > 1    # ねじ山が掛かる
    clashes = []
    for a,b in combinations(all_parts,2):
        if {a,b} == {'plug','lead'}:
            continue  # 1本のケーブルをプラグと線に分けている
        if a.split()[0] in KEYS and a.split()[0] == b.split()[0]:
            continue  # 同じ端子を線とはんだが包む
        v = overlap(all_parts[a],all_parts[b])
        if v > .05:
            clashes.append((a,b,round(v,3)))
    assert not clashes, clashes
    # 直径4の各束をさらに片側1太らせ、同じ経路で机や他の部品に当たらないか調べる。
    for source in ['sensor', *KEYS]:
        path = SENSOR_PATH if source == 'sensor' else button_path(source)
        space = sweep(path,3)
        assert space.bounds[0,2] >= -.001
        for name,part in all_parts.items():
            if name.split()[0] != source:
                assert overlap(space,part) < .001, (source,name)
    # 天板の上を円板全体が一回転しても当たらない。外周は面取りを無視。
    disc = p['platter'].vertices
    bottom = disc[np.linalg.norm(disc[:,:2],axis=1)>12,2].min()
    gap = bottom-p['button_cover'].bounds[1,2]
    assert abs(gap-1.45)<.01
    assert np.isclose(bottom-h['upper'].bounds[1,2],1.2)
    assert np.isclose(p['platter'].bounds[1,2]-bottom,4)
    assert np.isclose(p['platter'].bounds[0,2],p['nut'].bounds[0,2])
    assert all(overlap(cyl(120,bottom,HEIGHT),m)<.05 for m in h.values())
    nut_sweep = cyl(26,H-11.5,H-7)
    for name,m in h.items():
        if name not in ('magnet','lower'):
            assert overlap(nut_sweep,m)<.001, name
    assert overlap(p['nut'].copy().apply_translation([0,0,-1.5]),p['platter'])>20
    print(f'{len(all_parts)}点、干渉なし。円板下 {gap:.2f} mm、磁石下 1.00 mm、ボタン間 {dist(KEYS["J"],KEYS["K"]):.2f} mm')
    print(f'全高 {HEIGHT:.2f} mm、端子下 {TAB-POCKET:.2f} mm、配線下 {TAB-WIRE_DROP-POCKET:.2f} mm、ピン下 {PCB-TAIL-FLOOR:.2f} mm')
    return p


# k, Z軸まわりの回転角, STLの原点を置く位置。大物のくぼみを円板に向ける。
PLATES = [
    ("スタンド・回転部", [
        ("stand",135,76,76), ("platter",0,187,187), ("platter_base",0,215,39),
        ("ring",0,50,214), ("nut",0,101,218)]),
    ("ボタンカバー・溝プレート・マイコン台", [
        ("button_cover",-45,77,77), ("grip_plate",0,189,189), ("mcu_base",0,60,218)]),
]
PROCESS = dict(layer_height="0.2", wall_loops="3", bottom_shell_layers="4", top_shell_layers="5",
               sparse_infill_density="15%", sparse_infill_pattern="gyroid", print_sequence="by layer",
               enable_support="0", brim_type="no_brim")
MACHINE = "Bambu Lab P1S 0.4 nozzle"
BED = "Textured PEI Plate"


def layout(tmp, parts):
    """印刷時の向きで投影。穴も考慮し、ベッドの外周・左手前の禁止領域・隣の部品から離す。"""
    from shapely import box as rect
    from shapely.affinity import translate

    assert sorted(k for _,plan in PLATES for k,*_ in plan) == sorted(parts)
    plates, bounds = [], {}
    area = 0
    for label,plan in PLATES:
        objects, outlines = [], []
        for k,angle,x,y in plan:
            path = stl(k)
            mesh = tm.load(path)
            if angle:
                mesh.apply_transform(rot(radians(angle),[0,0,1]))
                path = tmp / path.name
                mesh.export(path)
            shape, = mesh.projected([0,0,1]).polygons_full
            outline = translate(shape,x,y)
            assert rect(7,7,249,249).contains(outline), k
            assert outline.distance(rect(0,0,18,28)) > 7, k
            area += outline.buffer(.5).area
            outlines.append(outline)
            bounds[NAMES[k]] = mesh.bounds + [x,y,0]
            objects.append(dict(path=str(path), count=1, filaments=[1], pos_x=[x], pos_y=[y], pos_z=[0]))
        gap = min(a.distance(b) for a,b in combinations(outlines,2))
        assert gap > 7, (label,gap)
        print(f'{label}　部品間の最小距離 {gap:.2f} mm')
        plates.append(dict(plate_name=label, need_arrange=False, objects=objects))
    print(f'部品の周囲に0.5 mmずつ足した投影面積 {area:.0f} mm²、P1Sの印刷可能面積 {256**2-18*28} mm²')
    (tmp/'list.json').write_text(json.dumps(dict(plates=plates), ensure_ascii=False))
    return bounds


def bambu(parts):
    """A04の編集可能な3MFを1つ出力。プロジェクトを開き直してプレートごとに検証する。"""
    out = ROOT / 'models/v2/djc4omm-v2.3mf'
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)

        def preset(kind, name, **extra):
            path = tmp / f'{kind}.json'
            path.write_text(json.dumps(flatten(kind, name) | {'name':name, 'from':'system'} | extra))
            return str(path)

        def run(*args):
            r = subprocess.run([CLI,*args], cwd=tmp, capture_output=True, text=True)
            if r.returncode:
                raise RuntimeError((r.stdout+r.stderr)[-2000:])
            return json.loads((tmp/'result.json').read_text())

        bounds = layout(tmp, parts)
        settings = preset('machine', MACHINE) + ';' + preset(
            'process', '0.20mm Standard @BBL X1C', **PROCESS, curr_bed_type=BED)
        filament = preset('filament', 'Generic PLA', filament_colour=['#E5E2DB'])
        run('--load-settings', settings, '--load-filaments', filament, '--orient', '0',
            '--arrange', '0', '--outputdir', folder, '--export-3mf', 'raw.3mf',
            '--load-assemble-list', 'list.json')
        project = tmp/out.name
        with zipfile.ZipFile(tmp/'raw.3mf') as src, zipfile.ZipFile(project,'w') as dest:
            for entry in src.infolist():
                data = src.read(entry)
                if entry.filename == 'Metadata/model_settings.config':
                    xml = data.decode()
                    for k in parts:
                        xml = re.sub(rf'key="name" value="{k}(?:\.stl)?(?:_1)?"',
                                     f'key="name" value="{NAMES[k]}"', xml)
                    data = xml.encode()
                elif entry.filename == 'Metadata/project_settings.config':
                    cfg = json.loads(data)
                    assert cfg['printer_settings_id'] == MACHINE and cfg['curr_bed_type'] == BED
                    assert cfg['filament_settings_id'] == ['Generic PLA']
                    assert all(cfg[k] == value for k,value in PROCESS.items())
                    # CLIの出力は既定のプロセスから変更したキーのリストが空になる。
                    cfg['different_settings_to_system'][0] = ';'.join(sorted(PROCESS))
                    data = json.dumps(cfg,ensure_ascii=False,indent=4).encode()
                dest.writestr(entry, data)

        grams = seconds = 0
        for i,(label,plan) in enumerate(PLATES,1):
            result = run('--slice', str(i), '--outputdir', folder, project)
            plate, = result['sliced_plates']
            assert plate['id'] == i and not plate['warning_message'], plate['warning_message']
            assert sorted(obj['name'] for obj in plate['objects']) == sorted(NAMES[k] for k,*_ in plan)
            for obj in plate['objects']:
                b = obj['bbox']
                # Bambu Studioでは2枚目の原点がベッド幅の1.2倍右にある。
                pos = np.array([b['x']-(i-1)*256*1.2,b['y'],b['z']])
                end = pos+[b['width'],b['depth'],b['height']]
                assert np.allclose([pos,end],bounds[obj['name']],atol=.01), obj
            g = (tmp/f'plate_{i}.gcode').read_text()
            assert '; FEATURE: Support' not in g
            for k,v in PROCESS.items():
                assert f'; {k} = {v}\n' in g, k
            time = re.search(r'total estimated time: (.+)',g)[1]
            weight = float(re.search(r'total filament weight \[g\] : ([\d.]+)',g)[1])
            grams += weight
            seconds += sum(int(n)*{'h':3600,'m':60,'s':1}[unit] for n,unit in re.findall(r'(\d+)([hms])',time))
            print(f'プレート{i} {label}　{time}、{weight:.2f} g')
        print(f'合計 {grams:.1f} g、{seconds//3600}時間{seconds//60%60}分{seconds%60}秒')
        out.parent.mkdir(exist_ok=True)
        out.write_bytes(project.read_bytes())
        print(out)


if __name__ == '__main__':
    parts = check()
    if '--bambu' in sys.argv:
        bambu(parts)
