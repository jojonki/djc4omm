# /// script
# requires-python = ">=3.11"
# dependencies = ["pyvista","trimesh","manifold3d","numpy","scipy","networkx","shapely","pillow"]
# ///
"""models/v1/stl から、資料用の組み立て図・部品図（docs/images/）を作る。

usage: uv run --python 3.12 tools/figures.py [図の名前...]
"""
from pathlib import Path
import math, sys, tempfile
import numpy as np
import pyvista as pv
import trimesh as tm
from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
STL, IMG = ROOT / "models/v1/stl", ROOT / "docs/images"
H, TOP, R = 22.65, 34.5, 110          # 皿受けの裏の高さ、ボタンカバーの上面、皿の中心からボタンまで
Z, X = 12.8, 36.25                    # マイコン基板の下面の高さと、内側の端
STEP = 2 * math.asin(21 / R)
BTN = {k: (R * math.sin(a * STEP), -R * math.cos(a * STEP)) for k, a in zip("DFJK", (-1.5, -.5, .5, 1.5))}
COL = dict(皿="#4a9fe0", 溝プレート="#e88e3c", 皿受け="#dcc389", リング="#5cb56e", ナット="#9a78de", スタンド="#a9b3c0",
           ボタン台="#45b89d", ボタンカバー="#d4668e", マイコン台="#f0b429")
TXT = dict(皿="#1f6fb2", 溝プレート="#b8610f", 皿受け="#8f6d1c", リング="#2f7d43", ナット="#6a45b5", スタンド="#566273",
           ボタン台="#1d7a66", ボタンカバー="#b03a66", マイコン台="#9a6b00")
INK, SUB = "#20242b", "#59637a"
FILE = dict(皿="platter", 溝プレート="grip_plate", 皿受け="platter_base", リング="ring", ナット="nut", スタンド="stand",
            ボタン台="button_base", ボタンカバー="button_cover", マイコン台="mcu_base")
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W{}.ttc"


def font(size, bold=False):
    return ImageFont.truetype(FONT.format(6 if bold else 3), size)


# ---- 部品（組み立てた位置。机が z=0、手前が -Y）----
def part(n):
    m = tm.load(STL / f"{FILE[n]}.stl")
    flip = tm.transformations.rotation_matrix(math.pi, [1, 0, 0])
    if n in ("皿", "ボタンカバー"):
        m.apply_transform(flip)
    m.apply_translation([0, 0, {"皿": H + 17.4, "溝プレート": H + 17.4, "皿受け": H, "リング": H - 6.8, "ナット": H - 11.5,
                                "ボタンカバー": TOP}.get(n, 0)])
    return [(m, COL[n])]


def cyl(d, z0, z1, x=0, y=0):
    return tm.creation.cylinder(d / 2, z1 - z0, sections=96).apply_translation([x, y, (z0 + z1) / 2])


def box(x0, x1, y0, y1, z0, z1):
    return tm.creation.box([x1 - x0, y1 - y0, z1 - z0]).apply_translation([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])


def bearing(z):
    t = lambda a, b: tm.creation.annulus(a, b, 7, sections=128).apply_translation([0, 0, z + 3.5])
    return [(t(10, 11.8), "#d9dde3"), (t(11.8, 14.1), "#3a3f48"), (t(14.1, 16), "#d9dde3")]


def magnet():
    return [(cyl(4, H - 12.5, H - 10.5), "#e03a3a")]


def sensor():
    pcb = tm.boolean.difference([box(-11.6, 11.6, -11.6, 11.6, 6, 7.6)] + [cyl(3.75, 5, 9, x * 7.9, y * 7.9) for x in (-1, 1) for y in (-1, 1)])
    out = [(pcb, "#f4f6fa"), (box(-2.5, 2.5, -2, 2, 7.6, 9.15), "#20242b")]
    return out + [(cyl(1.7, 7.6, 8.1, x, y), "#d9b13b") for x, ys in ((6.6, (-3.81, -1.27, 1.27, 3.81)), (-6.6, (-2.54, 0, 2.54))) for y in ys]


def pico(cable=False):
    t = Z + 1
    out = [(box(X, X + 51, -10.5, 10.5, Z, t), "#2f9e5b"), (box(X + 45.4, X + 52.3, -4, 4, t, t + 2.8), "#d9dde3"),
           (box(X + .7, X + 6, -3, 3, t, t + 3), "#efe9d8"), (box(X + 18, X + 25, -3.5, 3.5, t, t + .9), "#30343c"),
           (box(X + 36, X + 40, 1.5, 4.5, t, t + 1.8), "#f4f1e8")]
    for s in (-1, 1):
        out.append((box(X + .2, X + 50.8, s * 8.9 - 1.25, s * 8.9 + 1.25, Z - 2.5, Z), "#20242b"))
        for i in range(20):
            x = X + 1.05 + i * 2.54
            out += [(box(x, x + .64, s * 8.9 - .32, s * 8.9 + .32, Z - 8.6, Z - 2.5), "#d9b13b"), (cyl(1.7, t, t + .7, x + .32, s * 8.9), "#d9dde3")]
    if cable:
        out += [(box(X + 52.4, X + 68, -5.5, 5.5, t - 2.1, t + 4.9), "#30343c"), (box(X + 68, X + 95, -2, 2, t - .6, t + 3.4), "#30343c")]
    return out


def button(k):
    x, y = BTN[k]
    return [(cyl(28.9, TOP - 19.7, TOP, x, y), "#6a7280"), (cyl(33.6, TOP, TOP + 2.8, x, y), "#f2efe6"), (cyl(25.5, TOP + 2.8, TOP + 5.6, x, y), "#f08a45")] + \
        [(box(x + s * 4 - .4, x + s * 4 + .4, y - 1.4, y + 1.4, TOP - 28.3, TOP - 19.7), "#d9b13b") for s in (-1, 1)]


def move(ms, d=(0, 0, 0), turn=0):
    r = tm.transformations.rotation_matrix(math.radians(turn), [0, 0, 1])
    return [(m.copy().apply_transform(r).apply_translation(d), c) for m, c in ms]


def back(ms):
    return move(ms, turn=60)  # マイコン台の位置（右奥）


def unit():
    return part("皿") + part("皿受け") + bearing(H + 3) + bearing(H - 7) + part("リング") + part("ナット") + magnet()


def cut(ms):
    """手前半分を切り取る。"""
    knife = box(-200, 200, -200, 0, -50, 300)
    out = []
    for m, c in ms:
        r = tm.boolean.difference([m, knife])
        if not r.is_empty:
            out.append((r, c))
    return out


# ---- 描画 ----
def render(ms, size, cam, zoom=1.0, points=None, parallel=False, section=False):
    p = pv.Plotter(off_screen=True, window_size=size)
    p.set_background("white")
    for m, c in ms:
        q = pv.wrap(m).compute_normals(cell_normals=True, point_normals=False, split_vertices=False, consistent_normals=False, auto_orient_normals=False)
        rgb = np.tile(np.array(pv.Color(c).int_rgb, float), (q.n_cells, 1))
        n, ctr = m.face_normals, m.triangles_center
        if c == COL["溝プレート"]:  # 溝の底を暗くして見やすくする
            rgb[(n[:, 2] > .99) & (ctr[:, 2] < m.bounds[1, 2] - .5)] *= .45
        if section:
            face = (n[:, 1] < -.99) & (abs(ctr[:, 1]) < .01)
            rgb[~face] = rgb[~face] * .45 + 255 * .55
        q.cell_data["c"] = rgb.astype("uint8")
        p.add_mesh(q, scalars="c", rgb=True, smooth_shading=False, ambient=.34, diffuse=.74)
        e = pv.wrap(m).extract_feature_edges(35, boundary_edges=False, non_manifold_edges=False, manifold_edges=False)
        if e.n_cells and c != COL["溝プレート"]:
            p.add_mesh(e, color=[int(v * .55) for v in pv.Color(c).int_rgb[:3]], line_width=1.2, opacity=.55)
    p.camera_position = cam
    if parallel:
        p.enable_parallel_projection()
        p.reset_camera()
    p.camera.zoom(zoom)
    p.enable_anti_aliasing("ssaa")
    with tempfile.TemporaryDirectory() as t:
        p.screenshot(f"{t}/a.png")
        im = Image.open(f"{t}/a.png").convert("RGB")
    at = {}
    for k, q in (points or {}).items():
        p.renderer.SetWorldPoint(*q, 1)
        p.renderer.WorldToDisplay()
        x, y, _ = p.renderer.GetDisplayPoint()
        at[k] = (x, size[1] - y)
    p.close()
    return im, at


def text(d, xy, s, size=24, color=INK, bold=False, anchor="lm"):
    d.multiline_text(xy, s, font=font(size, bold), fill=color, anchor=anchor if "\n" not in s else anchor[0] + "a", spacing=8)


def labels(d, at, notes, left, right, width, gap=64):
    """notes: 名前 → (左か右, 説明)。線が交わらないよう、縦の間隔を空けて並べる。"""
    for side, tx in (("L", left), ("R", right)):
        ks = sorted((k for k in notes if notes[k][0] == side), key=lambda k: at[k][1])
        ys = [at[k][1] for k in ks]
        for _ in range(200):
            for i in range(len(ys) - 1):
                over = gap - (ys[i + 1] - ys[i])
                if over > 0:
                    ys[i] -= over / 2
                    ys[i + 1] += over / 2
        for k, ty in zip(ks, ys):
            (x, y), sub, s = at[k], notes[k][1], 1 if side == "R" else -1
            c = TXT.get(k, INK)
            d.line([(x, y), (tx - 34 * s, ty), (tx - 10 * s, ty)], fill=c, width=2, joint="curve")
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=c, outline="white", width=1)
            a = "l" if side == "R" else "r"
            text(d, (tx, ty - (13 if sub else 0)), k, 27, c, True, a + "m")
            if sub:
                text(d, (tx, ty + 15), sub, 18, SUB, False, a + "m")


def arrow(d, a, b, color="#d23b3b", w=9):
    a, b = np.array(a, float), np.array(b, float)
    u = (b - a) / np.linalg.norm(b - a)
    n = np.array([-u[1], u[0]])
    d.line([tuple(a), tuple(b - u * 18)], fill=color, width=w)
    d.polygon([tuple(b), tuple(b - u * 26 + n * 17), tuple(b - u * 26 - n * 17)], fill=color)


def canvas(w, h):
    im = Image.new("RGB", (w, h), "white")
    return im, ImageDraw.Draw(im)


def save(im, name):
    x0, y0, x1, y1 = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()  # 余白を切り詰める
    im = im.crop((max(x0 - 30, 0), max(y0 - 30, 0), min(x1 + 30, im.width), min(y1 + 30, im.height)))
    im.save(IMG / f"{name}.png", optimize=True)
    print(f"docs/images/{name}.png", im.size)


FRONT = [(150, -430, 290), (0, -26, 14), (0, 0, 1)]
ALL = lambda: unit() + part("溝プレート") + part("スタンド") + sensor() + back(part("マイコン台") + pico(True)) + \
    part("ボタン台") + part("ボタンカバー") + sum((button(k) for k in "DFJK"), [])


def hero():
    im, _ = render(ALL(), (1600, 1050), FRONT, 1.38)
    save(im, "hero")


def parts():
    im, d = canvas(2260, 1500)
    ex = {"溝プレート": 168, "皿": 138, "ベアリング上": 113, "皿受け": 92, "ベアリング下": 70, "リング": 50, "ナット": 37, "磁石": 27}
    ms = []
    for n, z in ex.items():
        ms += move({"ベアリング上": bearing(H + 3), "ベアリング下": bearing(H - 7), "磁石": magnet()}.get(n) or part(n), (0, 0, z * 1.25))
    ms += move(sensor(), (0, 0, 24)) + part("スタンド") + move(part("マイコン台") + pico(), (12, 0, 14))
    z = lambda n, h: h + ex[n] * 1.25
    pts = {"溝プレート": (72, -16, z("溝プレート", H + 18)), "皿": (72, -20, z("皿", H + 14)), "皿受け": (79, -20, z("皿受け", H + 2)), "リング": (23, -3, z("リング", H - 3)),
           "ナット": (12.6, -2, z("ナット", H - 10)), "ベアリング上": (-16, 0, z("ベアリング上", H + 6)), "ベアリング下": (-16, 0, z("ベアリング下", H - 4)), "磁石": (-2, 0, z("磁石", H - 11.5)),
           "センサー基板": (-11.6, -4, 31), "スタンド": (-68, -36, 14), "マイコン": (X + 40, -10.5, Z + 14.5), "マイコン台": (X + 60, -12.3, 18)}
    a, at = render(ms, (1000, 1400), [(110, -900, 330), (0, 0, 118), (0, 0, 1)], 1.5, pts)
    im.paste(a, (120, 80))
    at = {k: (x + 120, y + 80) for k, (x, y) in at.items()}
    labels(d, at, {"溝プレート": ("R", "皿の上に貼る滑り止め"), "皿": ("R", "手で回す円盤"), "皿受け": ("R", "回らない円盤"), "リング": ("R", "ベアリング下を囲む輪"), "ナット": ("R", "皿の軸に下から締める"),
                   "マイコン": ("R", "Raspberry Pi Pico 2"), "マイコン台": ("R", "爪でスタンドに付く"),
                   "ベアリング上": ("L", "6804RS"), "ベアリング下": ("L", "6804RS"), "磁石": ("L", "直径4×厚み2 mm"), "センサー基板": ("L", "AS5600"), "スタンド": ("L", "全体を支える")}, 250, 1090, 2260)
    ms = part("ボタン台") + move(part("ボタンカバー"), (0, 0, 48)) + sum((move(button(k), (0, 0, 105)) for k in "DFJK"), [])
    kx, ky = BTN["K"]
    b, at = render(ms, (700, 900), [(80, -800, 430), (0, -96, 72), (0, 0, 1)], 1.72,
                   {"ボタン": (kx + 16, ky, TOP + 106), "ボタンカバー": (kx + 22.9, ky, 66), "ボタン台": (kx + 22, ky - 6, 1.5)})
    im.paste(b, (1290, 560))
    text(d, (1330, 520), "ボタン側", 32, INK, True)
    labels(d, {k: (x + 1290, y + 560) for k, (x, y) in at.items()}, {"ボタン": ("R", "QANBA 30 mm × 4個"), "ボタンカバー": ("R", "ボタンをはめるふた"), "ボタン台": ("R", "スタンドにつなぐ底")}, 0, 2030, 2260)
    text(d, (30, 40), "皿側", 32, INK, True)
    text(d, (1330, 40), "組み立てた状態", 32, INK, True)
    c, _ = render(ALL(), (640, 380), FRONT, 1.36)
    im.paste(c, (1420, 80))
    text(d, (30, 1470), "色付きの名前：3Dプリントする9部品　　黒い名前：買う部品", 20, SUB)
    save(im, "parts")


def section():
    ms = cut(unit() + part("溝プレート") + part("スタンド") + sensor())
    pts = {"溝プレート": (52, 0, H + 18), "皿": (62, 0, H + 14), "皿受け": (72, 0, H + 2), "ナット": (11, 0, H - 9), "リング": (19, 0, H - 4), "スタンド": (74, 0, 1.5),
           "ベアリング上": (-15, 0, H + 8), "ベアリング下": (-15, 0, H - 5), "磁石": (-1.2, 0, H - 11.8), "センサー基板": (-9, 0, 6.8)}
    a, at = render(ms, (1400, 700), [(0, -600, 60), (0, 0, 20), (0, 0, 1)], 2.2, pts, parallel=True, section=True)
    im, d = canvas(2100, 760)
    im.paste(a, (300, 30))
    at = {k: (x + 300, y + 30) for k, (x, y) in at.items()}
    labels(d, at, {"溝プレート": ("R", "厚み1.2 mm"), "皿": ("R", "軸20.1 mm。内輪と一緒に回る"), "皿受け": ("R", "回らない"), "リング": ("R", "皿受けの裏に接着"), "ナット": ("R", "内輪だけを押す"), "スタンド": ("R", ""),
                   "ベアリング上": ("L", "皿受けの穴に入れる"), "ベアリング下": ("L", "皿受けの裏に当てる"), "磁石": ("L", "センサーとの隙間 1 mm"), "センサー基板": ("L", "チップが上")}, 330, 1690, 2100, 70)
    save(im, "section")


def step1():
    ex = {"皿": 96, "ベアリング上": 74, "皿受け": 52, "ベアリング下": 32, "リング": 14, "ナット": 0, "磁石": -9}
    ms = []
    for n, z in ex.items():
        ms += move({"ベアリング上": bearing(H + 3), "ベアリング下": bearing(H - 7), "磁石": magnet()}.get(n) or part(n), (0, 0, z * 1.3))
    z = lambda n, h: h + ex[n] * 1.3
    pts = {"皿": (72, -20, z("皿", H + 14)), "皿受け": (79, -20, z("皿受け", H + 2)), "リング": (23, -3, z("リング", H - 3)), "ナット": (12.6, -2, z("ナット", H - 10)),
           "ベアリング上": (-16, 0, z("ベアリング上", H + 6)), "ベアリング下": (-16, 0, z("ベアリング下", H - 4)), "磁石": (-2, 0, z("磁石", H - 11.5))}
    a, at = render(ms, (900, 900), [(110, -900, 250), (0, 0, 78), (0, 0, 1)], 2.1, pts)
    im, d = canvas(1500, 900)
    im.paste(a, (280, 0))
    at = {k: (x + 280, y) for k, (x, y) in at.items()}
    labels(d, at, {"皿": ("R", "最後に上から差し込む"), "皿受け": ("R", "穴のある面が上"), "リング": ("R", "皿受けの裏に接着"), "ナット": ("R", "下から締める"),
                   "ベアリング上": ("L", "皿受けの穴へ、上から"), "ベアリング下": ("L", "皿受けの裏へ、下から"), "磁石": ("L", "皿の軸先のくぼみに接着")}, 300, 1190, 1500)
    save(im, "step1-platter")


def step2():
    ms = part("スタンド") + move(sensor(), (0, 0, 34))
    a, at = render(ms, (1100, 760), [(150, -330, 260), (0, 0, 10), (0, 0, 1)], 1.35, {"a": (0, 0, 38), "b": (0, 0, 14), "センサー基板": (11.6, 0, 41), "中央柱": (21, 16, H), "スタンド": (63, -36, H - 6)})
    im, d = canvas(1500, 760)
    im.paste(a, (60, 0))
    at = {k: (x + 60, y) for k, (x, y) in at.items()}
    arrow(d, at.pop("a"), at.pop("b"))
    labels(d, at, {"センサー基板": ("R", "黒いチップが上。四隅の穴をピンに通す"), "中央柱": ("R", "ここに皿のリングが入る"), "スタンド": ("R", "")}, 0, 1090, 1500, 70)
    save(im, "step2-sensor")


def step3():
    cam = [(170, -120, 120), (62, 0, 6), (0, 0, 1)]
    tilt = tm.transformations.rotation_matrix(math.radians(12), [0, 1, 0], [X + 51, 0, Z])
    p = [(m.copy().apply_transform(tilt), c) for m, c in pico()]
    a, at = render(part("マイコン台") + p, (760, 620), cam, 1.4, {"u": (X + 52, 0, Z + 3), "i0": (X + 9, 0, Z + 30), "i1": (X + 9, 0, Z + 15)})
    b, bt = render(part("スタンド") + sensor() + move(back(part("マイコン台") + pico()), (0, 0, 30)), (900, 760), [(150, -300, 330), (6, 0, 8), (0, 0, 1)], 1.25,
                   {"a": (31, 54, 42), "b": (31, 54, 16)})
    im, d = canvas(1700, 800)
    im.paste(a, (0, 150))
    im.paste(b, (800, 40))
    text(d, (30, 40), "1. マイコンをはめる", 30, INK, True)
    text(d, (30, 84), "USB側を押さえの下へ斜めに入れ、反対側を押し下げる", 20, SUB)
    text(d, (830, 40), "2. スタンドに引っ掛ける", 30, INK, True)
    text(d, (830, 84), "右奥の外柱2本の間へ、上から。USBは外向き", 20, SUB)
    arrow(d, (at["i0"][0], at["i0"][1] + 150), (at["i1"][0], at["i1"][1] + 150))
    text(d, (at["u"][0] + 40, at["u"][1] + 150), "USB", 24, INK, True)
    arrow(d, (bt["a"][0] + 800, bt["a"][1] - 60), (bt["b"][0] + 800, bt["b"][1] - 40))
    save(im, "step3-mcu")


def step4():
    ms = part("スタンド") + sensor() + back(part("マイコン台") + pico()) + part("ボタン台") + move(part("ボタンカバー"), (0, 0, 42)) + sum((move(button(k), (0, 0, 88)) for k in "DFJK"), [])
    x, y = BTN["K"]
    x2, y2 = BTN["D"]
    a, at = render(ms, (1150, 1000), [(110, -520, 330), (0, -40, 48), (0, 0, 1)], 1.35,
                   {"ボタン": (x + 16, y, TOP + 90), "ボタンカバー": (x + 22.9, y, 62), "ボタン台": (x + 22.5, y - 3, 2), "爪": (82 * math.sin(math.radians(20)), -82 * math.cos(math.radians(20)), 6.3),
                    "a0": (x2, y2, TOP + 66), "a1": (x2, y2, TOP + 46), "b0": (x2 - 12, y2, 42), "b1": (x2 - 12, y2, 12)})
    im, d = canvas(1500, 1000)
    im.paste(a, (0, 0))
    for p, q in (("a0", "a1"), ("b0", "b1")):
        arrow(d, at.pop(p), at.pop(q))
    labels(d, at, {"ボタン": ("R", "カチッと止まるまで押し込む"), "ボタンカバー": ("R", "ボタン台のふちにかぶせる"), "ボタン台": ("R", ""), "爪": ("R", "スタンドの輪に上から引っ掛ける")}, 0, 1120, 1500, 70)
    save(im, "step4-buttons")


def step5():
    ms = part("スタンド") + sensor() + back(part("マイコン台") + pico(True)) + part("ボタン台") + part("ボタンカバー") + sum((button(k) for k in "DFJK"), []) + move(unit(), (0, 0, 62))
    a, at = render(ms, (1150, 900), [(120, -480, 210), (0, -26, 48), (0, 0, 1)], 1.3, {"皿": (71, -22, H + 76), "皿受け": (79, -20, H + 64), "中央柱": (-21, -19, H - 2), "p0": (-52, -20, 78), "p1": (-52, -20, 44)})
    im, d = canvas(1500, 900)
    im.paste(a, (0, 0))
    arrow(d, at.pop("p0"), at.pop("p1"))
    labels(d, at, {"皿": ("R", "組んだまま、まっすぐ下ろす"), "皿受け": ("R", "裏のリングを中央柱に合わせる"), "中央柱": ("R", "4本。この内側にリングが入る")}, 0, 1120, 1500, 70)
    save(im, "step5-join")


def step6():
    a, at = render(unit() + part("スタンド") + part("ボタン台") + part("ボタンカバー") + sum((button(k) for k in "DFJK"), []) + move(part("溝プレート"), (0, 0, 55)), (1150, 900), [(120, -420, 300), (0, -26, 34), (0, 0, 1)], 1.12,
                   {"溝プレート": (70, -16, H + 74), "皿": (70, -24, H + 15), "p0": (-60, -10, H + 66), "p1": (-60, -10, H + 24)})
    im, d = canvas(1500, 900)
    im.paste(a, (0, 0))
    arrow(d, at.pop("p0"), at.pop("p1"))
    labels(d, at, {"溝プレート": ("R", "溝のある面が上"), "皿": ("R", "外周をそろえて貼る")}, 0, 1120, 1500, 70)
    save(im, "step6-grip")


def cards(name, items, cols, foot=None, h=330):
    w = 440
    rows = math.ceil(len(items) / cols)
    im, d = canvas(cols * w + 40, rows * h + 30 + (70 if foot else 0))
    for i, (ms, cam, zoom, title, sub, tag, color) in enumerate(items):
        x, y = 20 + i % cols * w, 15 + i // cols * h
        d.rounded_rectangle([x + 8, y + 8, x + w - 8, y + h - 8], 16, fill="white", outline="#d5dae2", width=2)
        if ms:
            a, _ = render(ms, (w - 60, h - 140), cam, zoom)
            im.paste(a, (x + 30, y + 16))
        text(d, (x + 28, y + h - 92), title, 25, color, True)
        text(d, (x + 28, y + h - (62 if "\n" in sub else 50)), sub, 18, SUB)
        if tag:
            tw = d.textlength(tag, font=font(23, True)) + 28
            d.rounded_rectangle([x + w - 24 - tw, y + h - 112, x + w - 24, y + h - 72], 20, fill="#eef2f7")
            text(d, (x + w - 24 - tw / 2, y + h - 92), tag, 23, INK, True, "mm")
    if foot:
        text(d, (30, rows * h + 55), foot, 22, INK, True)
    save(im, name)


def printed():
    v = lambda t, k=1: [(t[0] + 120 * k, t[1] - 300 * k, t[2] + 250 * k), t, (0, 0, 1)]
    dim = {"皿": "直径150 mm", "溝プレート": "直径148・厚み1.2 mm", "皿受け": "直径164 mm", "リング": "外径46.4 mm（刻印あり）", "ナット": "外径26 mm", "スタンド": "直径160・高さ22.7 mm",
           "ボタン台": "幅166 mm", "ボタンカバー": "幅166・高さ31.5 mm", "マイコン台": "54×25 mm"}
    plate = {"皿": 1, "リング": 1, "ナット": 1, "皿受け": 2, "溝プレート": 3, "スタンド": 4, "ボタンカバー": 5, "ボタン台": 5, "マイコン台": 5}
    items = []
    for n in plate:
        ms = part(n)
        c = ms[0][0].bounds.mean(axis=0)
        k = max(ms[0][0].extents) / 165
        items.append((ms, v(tuple(c), k), 1.45 if k < .5 else 1.62, n, dim[n], f"プレート{plate[n]}", TXT[n]))
    cards("printed-parts", items, 3, h=320)


def bought():
    b = [(m, c) for m, c in button("F")]
    bx, by = BTN["F"]
    brg = move(bearing(0), (-18, 0, 0)) + move(bearing(0), (18, 0, 0))
    pk = [((X + 90, -110, 100), (X + 25, 0, 10), (0, 0, 1))][0]
    items = [
        (pico(), list(pk), 1.7, "マイコン", "Raspberry Pi Pico 2 H\n（ピンヘッダー付き）× 1", "約1,320円", INK),
        (b, [(bx + 50, by - 100, 75), (bx, by, 24), (0, 0, 1)], 1.35, "ボタン", "QANBA Gravity KS\n30 mm はめ込み式 × 4", "約3,240円", INK),
        (move(sensor(), (-4, 0, 0)) + [(cyl(4, 6, 8, 16, 0), "#e03a3a")], [(25, -55, 55), (3, 0, 7), (0, 0, 1)], 1.35, "センサー基板と磁石", "AS5600（23 mm角・白）\n磁石 直径4×2 mm × 各1", "約375円", INK),
        (brg, [(40, -110, 90), (0, 0, 3), (0, 0, 1)], 1.45, "ベアリング", "6804RS（20×32×7 mm）\n× 2", "約1,500円", INK),
        (None, None, 1, "フィラメント", "PLA 約300 g", "約840円", INK),
        (None, None, 1, "線・接着剤など", "細い線、はんだ、熱収縮\nチューブ、接着剤", "約1,000円", INK),
    ]
    cards("bought-parts", items, 3, h=370)
    im = Image.open(IMG / "bought-parts.png")
    d = ImageDraw.Draw(im)
    # フィラメントと線は簡単な絵で描く
    cx, cy = im.width / 2, im.height / 2 + 118
    d.ellipse([cx - 88, cy - 88, cx + 88, cy + 88], fill="#30343c")
    d.ellipse([cx - 76, cy - 76, cx + 76, cy + 76], fill="#4a9fe0")
    for r in range(36, 76, 6):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline="#2f7fbd", width=2)
    d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill="#30343c")
    d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill="white")
    cx += 440
    for i, c in enumerate(("#d23b3b", "#30343c", "#2c78d4", "#c98a00", "#7d4fd1")):
        pts = [(cx - 140 + t, cy - 60 + i * 28 + 16 * math.sin(t / 45 + i * .5)) for t in range(0, 281, 4)]
        d.line(pts, fill=c, width=9, joint="curve")
        for (x, y) in (pts[0], pts[-1]):
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill="#d9b13b")
    save(im, "bought-parts")


FIGS = dict(hero=hero, parts=parts, section=section, step1=step1, step2=step2, step3=step3, step4=step4, step5=step5, step6=step6, printed=printed, bought=bought)
if __name__ == "__main__":
    for n in sys.argv[1:] or FIGS:
        FIGS[n]()
