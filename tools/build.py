# /// script
# requires-python = ">=3.11"
# dependencies = ["manifold3d","trimesh","numpy","scipy","networkx","shapely","rtree"]
# ///
"""djc4omm v1 の部品を検査し、Bambu Studio 用の 3MF を作る。

先に tools/export-stl.mjs で STL を書き出す。
usage: uv run --python 3.12 tools/build.py [--bambu]
"""
from itertools import combinations
from pathlib import Path
import json, math, re, subprocess, sys, tempfile, zipfile
import numpy as np
import trimesh as tm
from manifold3d import Manifold, Mesh

ROOT = Path(__file__).resolve().parents[1]
V1 = ROOT / "models/v1"
NAMES = {"platter": "プラッター", "grip_plate": "溝プレート", "platter_base": "プラッター受け", "ring": "リング", "nut": "ナット",
         "stand": "スタンド", "button_base": "ボタン台", "button_cover": "ボタンカバー", "mcu_base": "マイコン台", "cable_holder": "ケーブルホルダー"}
PLATES = [("プラッター・リング・ナット", ["platter", "ring", "nut"]), ("プラッター受け", ["platter_base"]), ("溝プレート", ["grip_plate"]),
          ("スタンド", ["stand"]), ("ボタン台・ボタンカバー", ["button_cover", "button_base"]),
          ("マイコン台・ケーブルホルダー4個", ["mcu_base"] + ["cable_holder"] * 4)]
HOLDERS = {"ケーブルホルダー（ボタンの線1）": -40, "ケーブルホルダー（ボタンの線2）": -54, "ケーブルホルダー（USB）": 74}  # 輪の上の角度。残り1個は予備
rot = tm.transformations.rotation_matrix
FLIP = rot(math.pi, [1, 0, 0])
cad = (V1 / "cad/buttons.scad").read_text()
v = {k: float(x) for k, x in re.findall(r"^(\w+) = ([\d.]+);", cad, re.M)}


def load(name):
    p = V1 / f"stl/{name}.stl"
    m = tm.load(p)
    m.merge_vertices(digits_vertex=4)
    m.update_faces(np.array([len(set(f)) == 3 for f in m.faces]))  # 細長い三角形は残す（消すと穴が開く）
    m.update_faces(m.unique_faces())
    m.remove_unreferenced_vertices()
    a = Manifold(Mesh(m.vertices.astype("float32"), m.faces.astype("uint32"))).to_mesh()
    m = tm.Trimesh(a.vert_properties[:, :3], a.tri_verts)
    assert m.is_volume and m.body_count == 1 and abs(m.bounds[0, 2]) < 1e-3, (name, m.is_volume, m.body_count, m.bounds)
    m.export(p)
    return m


def tube(r0, r1, z0, z1):
    return tm.creation.annulus(r0, r1, z1 - z0, sections=128).apply_translation([0, 0, (z0 + z1) / 2])


def cyl(d, z0, z1, x=0, y=0):
    return tm.creation.cylinder(d / 2, z1 - z0, sections=96).apply_translation([x, y, (z0 + z1) / 2])


def box(x0, x1, y0, y1, z0, z1):
    return tm.creation.box([x1 - x0, y1 - y0, z1 - z0]).apply_translation([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])


def on_ring(m, angle, r=73.98):
    """寝かせて印刷したケーブルホルダーを起こし、スタンドの輪に付けた位置へ動かす。"""
    m = m.copy().apply_transform([[1, 0, 0, r], [0, 0, -1, m.extents[2] / 2], [0, 1, 0, 0], [0, 0, 0, 1]])
    return m.apply_transform(rot(math.radians(angle), [0, 0, 1]))


def overlap(a, b):
    if (a.bounds[0] > b.bounds[1]).any() or (b.bounds[0] > a.bounds[1]).any():
        return 0
    r = tm.boolean.intersection([a, b])
    return 0 if r.is_empty else abs(r.volume)


def main():
    stl = {n: load(n) for n in NAMES}
    for n, m in stl.items():
        print(f"{NAMES[n]:　<7} {m.extents.round(1)} {m.volume / 1000:.1f} cm3")
    # ---- 組み立てた位置（机が z=0、手前が -Y）----
    H = stl["stand"].bounds[1, 2]
    TOP, R = v["panel_top"], v["R"]
    up = lambda m, z: m.apply_translation([0, 0, z])
    parts = {n: m.copy() for n, m in stl.items()}
    up(parts["platter"].apply_transform(FLIP), H + 17.4)
    up(parts["grip_plate"], H + 17.4)
    up(parts["platter_base"], H)
    up(parts["ring"], H - 6.8)
    up(parts["nut"], H - 11.5)
    up(parts["button_cover"].apply_transform(FLIP), TOP)
    holder = parts.pop("cable_holder")
    hung = {n: on_ring(holder, a) for n, a in HOLDERS.items()}
    hung["ケーブルホルダー（腕に付けたとき）"] = holder.apply_transform([[1, 0, 0, 0], [0, 0, -1, -47], [0, 1, 0, 0], [0, 0, 0, 1]])
    side = tm.transformations.translation_matrix([v["mcu_cx"], -v["mcu_shift"], 0]) @ rot(math.pi / 2, [0, 0, 1])
    # ---- 買った部品（軸20.1は内輪20に軽く入る寸法なので、内輪は軸径に合わせて調べる）----
    bought = {}
    for n, z in (("ベアリング上", H + 3), ("ベアリング下", H - 7)):
        bought[n] = tm.util.concatenate([tube(10.06, 11.6, z, z + 7), tube(14.2, 16, z, z + 7)])
    magnet = bought["磁石"] = cyl(4, H - 12.5, H - 10.5)
    holes = [cyl(3.7, 5, 9, x * 7.9, y * 7.9) for x in (-1, 1) for y in (-1, 1)]
    bought["センサー基板"] = tm.boolean.difference([box(-11.8, 11.8, -11.8, 11.8, 6, 7.64)] + holes)
    chip = 6 + 1.6 + 1.55
    bought["センサーのチップ"] = box(-2.5, 2.5, -2, 2, 7.64, chip)
    Z, X = v["mcu_z"], v["mcu_x"]
    T = Z + 1
    pico = [box(X, X + 51, -10.5, 10.5, Z, T), box(X + 45.4, X + 52.3, -4, 4, T, T + 2.8), box(X + .7, X + 6, -3.2, 3.2, T, T + 3),
            box(X, X + 51, 7.6, 10.2, Z - 8.6, Z), box(X, X + 51, -10.2, -7.6, Z - 8.6, Z), box(X + 52.4, X + 80, -5.5, 5.5, T - 2.1, T + 4.9)]
    for n, m in zip(("マイコン基板", "USB", "DEBUG", "ピン左", "ピン右", "USBプラグ"), pico):
        bought[n] = m.apply_transform(side)
    step = 2 * math.asin(v["pitch"] / 2 / R)
    for k, a in zip("DFJK", (-1.5, -.5, .5, 1.5)):
        x, y = R * math.sin(a * step), -R * math.cos(a * step)
        bought[f"ボタン{k}"] = tm.boolean.union([cyl(28.9, TOP - 19.7, TOP, x, y), cyl(35.6, TOP - 12, TOP - v["panel_t"] - .01, x, y),
                                               cyl(16, 3, TOP - 19, x, y), cyl(33.6, TOP + .01, TOP + 2.8, x, y)])
    everything = {NAMES[n]: m for n, m in parts.items()} | hung | bought
    own = {"マイコン基板", "USB", "DEBUG", "ピン左", "ピン右", "USBプラグ"}
    for (a, ma), (b, mb) in combinations(everything.items(), 2):
        if {a, b} <= own or {a, b} == {"センサー基板", "センサーのチップ"}:
            continue
        vol = overlap(ma, mb)
        assert vol < .05, (a, b, vol)
    print(f"全{len(everything)}点の組み合わせで干渉なし")
    gap = magnet.bounds[0, 2] - chip
    assert abs(gap - 1) < .02, gap
    assert overlap(up(parts["nut"].copy(), -1.5), parts["platter"]) > 20, "ナットのネジ山がかかっていない"
    top = parts["grip_plate"].bounds[1, 2]
    print(f"磁石とチップの隙間 {gap:.2f}、プラッターの上面 {top:.2f}、ボタンの押す面 {TOP + 5.6:.2f}")
    outer = parts["platter_base"].extents[0] / 2
    for n in ("マイコン基板", "USB", "USBプラグ", "マイコン台"):
        m = everything[n]
        print(f"{n}の外端 半径{np.linalg.norm(m.vertices[:, :2], axis=1).max():.1f}", end="、")
        assert np.linalg.norm(m.vertices[:, :2], axis=1).max() < 80, n
    print(f"輪の外側は80、プラッター受けは{outer:.0f}")
    a = tm.util.concatenate(list(parts.values()))
    print("本体の幅・奥行き・高さ", a.extents.round(0), "印刷部品の体積", round(sum(m.volume * (4 if n == "cable_holder" else 1) for n, m in stl.items()) / 1000), "cm3")
    if "--bambu" in sys.argv:
        bambu()


# ---- Bambu Studio ----
APP = Path("/Applications/BambuStudio.app/Contents")
CLI, PROFILES = APP / "MacOS/BambuStudio", APP / "Resources/profiles/BBL"
OVERRIDES = {"layer_height": "0.2", "wall_loops": "4", "top_shell_layers": "5", "bottom_shell_layers": "5",
             "sparse_infill_density": "20%", "enable_support": "0"}


def flatten(kind, name):
    d = json.loads((PROFILES / kind / f"{name}.json").read_text())
    parent = d.pop("inherits", None)
    base = flatten(kind, parent) if parent else {}
    for template in d.pop("include", []):  # P1S専用の開始・終了処理など
        base.update(flatten(kind, template))
    return base | d


def bambu():
    out = V1 / "djc4omm-v1.3mf"
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)

        def preset(kind, name, **extra):
            p = tmp / f"{kind}.json"
            p.write_text(json.dumps(flatten(kind, name) | {"name": name, "from": "system"} | extra, ensure_ascii=False))
            return str(p)

        def run(*args):
            r = subprocess.run([str(CLI), *map(str, args)], cwd=tmp, capture_output=True, text=True)
            if r.returncode:
                raise RuntimeError((r.stdout + r.stderr)[-1500:])
        settings = preset("machine", "Bambu Lab P1S 0.4 nozzle") + ";" + preset(
            "process", "0.20mm Standard @BBL X1C", **OVERRIDES, curr_bed_type="Textured PEI Plate")
        plates = [{"plate_name": label, "need_arrange": True, "objects": [
            {"path": str(V1 / f"stl/{p}.stl"), "count": 1, "filaments": [1], "pos_x": [0], "pos_y": [0], "pos_z": [0]} for p in ps]}
            for label, ps in PLATES]
        (tmp / "list.json").write_text(json.dumps({"plates": plates}, ensure_ascii=False))
        run("--load-settings", settings, "--load-filaments", preset("filament", "Generic PLA"), "--outputdir", t,
            "--export-3mf", "raw.3mf", "--load-assemble-list", tmp / "list.json")
        with zipfile.ZipFile(tmp / "raw.3mf") as zi, zipfile.ZipFile(tmp / out.name, "w", zipfile.ZIP_DEFLATED) as zo:
            for i in zi.infolist():
                d = zi.read(i)
                if i.filename == "Metadata/model_settings.config":
                    s = d.decode()
                    for n, jp in NAMES.items():
                        s = re.sub(rf'key="name" value="{n}(\.stl)?(_1)?"', f'key="name" value="{jp}"', s)
                    objs = dict(re.findall(r'<object id="(\d+)">\s*<metadata key="name" value="([^"]+)"', s))
                    found = []

                    def label(m, it=iter(PLATES)):
                        name, ps = next(it)
                        got = [objs[x] for x in re.findall(r'"object_id" value="(\d+)"', m[0])]
                        assert sorted(got) == sorted(NAMES[p] for p in ps), (name, got)
                        found.append(name)
                        return re.sub(r'key="plater_name" value="[^"]*"', f'key="plater_name" value="{name}"', m[0])
                    s = re.sub(r"<plate>.*?</plate>", label, s, flags=re.S)
                    assert len(found) == len(PLATES), found
                    d = s.encode()
                elif i.filename == "Metadata/project_settings.config":
                    cfg = json.loads(d)
                    assert all(cfg[k] == x for k, x in OVERRIDES.items())
                zo.writestr(i, d)
        total = 0
        for n, (label, _) in enumerate(PLATES, 1):
            run("--slice", n, "--outputdir", t, tmp / out.name)
            f = next(tmp.glob("*.gcode"))
            g = f.read_text()
            f.unlink()
            assert "; FEATURE: Support" not in g
            time, gram = re.search(r"total estimated time: ([^\n]*)", g)[1], float(re.search(r"total filament weight \[g\] : ([\d.]+)", g)[1])
            total += gram
            print(f"プレート{n} {label}: {time}, {gram:.0f} g, サポートなし")
        print(f"合計 {total:.0f} g")
        out.write_bytes((tmp / out.name).read_bytes())


if __name__ == "__main__":
    main()
