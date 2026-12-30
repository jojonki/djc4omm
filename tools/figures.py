# /// script
# requires-python = ">=3.11"
# dependencies = ["pyvista","trimesh","manifold3d","numpy","scipy","networkx","shapely","pillow"]
# ///
"""models/v1/stl から、資料用の組み立て図・部品図（docs/images/）を作る。

usage: uv run --python 3.12 tools/figures.py [--en] [図の名前...]
--en を付けると、英語の図を docs/images/en/ に作る。
"""
from pathlib import Path
import math, sys, tempfile
import numpy as np
import pyvista as pv
import trimesh as tm
from PIL import Image, ImageChops, ImageDraw, ImageFont
import en

ROOT = Path(__file__).resolve().parents[1]
STL, IMG = ROOT / "models/v1/stl", ROOT / ("docs/images/en" if en.ON else "docs/images")
IMG.mkdir(exist_ok=True)
H, TOP, R = 22.65, 34.5, 110          # プラッター受けの裏の高さ、ボタンカバーの上面、プラッターの中心からボタンまで
Z, X = 14, 36.25                    # マイコン基板の下面の高さと、内側の端
STEP = 2 * math.asin(21 / R)
BTN = {k: (R * math.sin(a * STEP), -R * math.cos(a * STEP)) for k, a in zip("DFJK", (-1.5, -.5, .5, 1.5))}
COL = dict(プラッター="#4a9fe0", 溝プレート="#e88e3c", プラッター受け="#dcc389", リング="#5cb56e", ナット="#9a78de", スタンド="#a9b3c0",
           ボタン台="#45b89d", ボタンカバー="#d4668e", マイコン台="#f0b429", ケーブルホルダー="#e2574c")
TXT = dict(プラッター="#1f6fb2", 溝プレート="#b8610f", プラッター受け="#8f6d1c", リング="#2f7d43", ナット="#6a45b5", スタンド="#566273",
           ボタン台="#1d7a66", ボタンカバー="#b03a66", マイコン台="#9a6b00", ケーブルホルダー="#b5342a")
INK, SUB = "#20242b", "#59637a"
FILE = dict(プラッター="platter", 溝プレート="grip_plate", プラッター受け="platter_base", リング="ring", ナット="nut", スタンド="stand",
            ボタン台="button_base", ボタンカバー="button_cover", マイコン台="mcu_base", ケーブルホルダー="cable_holder")
HOLD = (-40, -54, 74)                 # ケーブルホルダーを付ける輪の上の角度。最後がUSB
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W{}.ttc"


def font(size, bold=False):
    return ImageFont.truetype(FONT.format(6 if bold else 3), size)


# ---- 部品（組み立てた位置。机が z=0、手前が -Y）----
def part(n):
    m = tm.load(STL / f"{FILE[n]}.stl")
    flip = tm.transformations.rotation_matrix(math.pi, [1, 0, 0])
    if n in ("プラッター", "ボタンカバー"):
        m.apply_transform(flip)
    m.apply_translation([0, 0, {"プラッター": H + 17.4, "溝プレート": H + 17.4, "プラッター受け": H, "リング": H - 6.8, "ナット": H - 11.5,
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
        out += [(box(X + 52.4, X + 68, -5.5, 5.5, t - 2.1, t + 4.9), "#30343c")]
    return out


def button(k):
    x, y = BTN[k]
    return [(cyl(28.9, TOP - 19.7, TOP, x, y), "#6a7280"), (cyl(33.6, TOP, TOP + 2.8, x, y), "#f2efe6"), (cyl(25.5, TOP + 2.8, TOP + 5.6, x, y), "#f08a45")] + \
        [(box(x + s * 4 - .4, x + s * 4 + .4, y - 1.4, y + 1.4, TOP - 28.3, TOP - 19.7), "#d9b13b") for s in (-1, 1)]


def move(ms, d=(0, 0, 0), turn=0):
    r = tm.transformations.rotation_matrix(math.radians(turn), [0, 0, 1])
    return [(m.copy().apply_transform(r).apply_translation(d), c) for m, c in ms]


SIDE = tm.transformations.translation_matrix([49, -61.65, 0]) @ tm.transformations.rotation_matrix(math.pi / 2, [0, 0, 1])


def side(ms, inv=False):
    """マイコンを、マイコン台に載せた位置（スタンドの右）へ動かす。inv はその逆。"""
    return [(m.copy().apply_transform(np.linalg.inv(SIDE) if inv else SIDE), c) for m, c in ms]


def holder(angle):
    (m, c), = part("ケーブルホルダー")
    m.apply_transform([[1, 0, 0, 73.98], [0, 0, -1, 3], [0, 1, 0, 0], [0, 0, 0, 1]])
    return move([(m, c)], turn=angle)


def tubes(pts, d, color):
    return [(tm.util.concatenate([tm.creation.cylinder(d / 2, segment=(a, b), sections=20) for a, b in zip(pts, pts[1:])] +
                                 [tm.creation.icosphere(2, d / 2).apply_translation(q) for q in pts[1:-1]]), color)]


def usb_path():
    """プラグの後ろから、輪に付けたケーブルホルダーを通って外へ出る線。"""
    a = math.radians(HOLD[2])
    p = np.array([78.6 * math.cos(a), 78.6 * math.sin(a), 7.4])
    t = np.array([-math.sin(a), math.cos(a), 0])
    q = [np.array([49, 42, Z + 2.4]), np.array([49, 52, Z + 2.4])]
    c = [q[1], q[1] + [0, 16, 0], p - t * 16, p]
    q += [sum(k * v for k, v in zip(((1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3), c)) for u in np.linspace(.05, 1, 20)]
    return q + [p + t * 12, p + t * 65]


def thin_wires():
    """マイコン台からボタンへの線の束（紫）と、センサーへの線の束（青）。"""
    on = lambda a, z, r=71: [r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z]
    run = [[57, -28, 9], [58, -34, 8], [57.5, -40, 7.4]] + [on(a, 7) for a in (-40, -44, -48, -52, -56)] + [on(a, 9.5) for a in (-62, -68, -74)] + [on(-79, 9), on(-81, 8, 80), on(-82, 7, 92)]
    return tubes([np.array(q, float) for q in run], 3.6, "#7d4fd1") + tubes([np.array(q, float) for q in ([39, -8, 8], [32, -7, 6], [24, -3, 4.5], [11, 0, 4.5])], 2.8, "#2c78d4")


def wired():
    """マイコン、マイコン台、ケーブルホルダー3個、USBケーブル。"""
    return part("マイコン台") + side(pico(True)) + sum((holder(a) for a in HOLD), []) + tubes(usb_path(), 4, "#30343c")


def unit():
    return part("プラッター") + part("プラッター受け") + bearing(H + 3) + bearing(H - 7) + part("リング") + part("ナット") + magnet()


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
    s = en.tr(s)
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
    print((IMG / f"{name}.png").relative_to(ROOT), im.size)


FRONT = [(150, -430, 290), (0, -26, 14), (0, 0, 1)]
ALL = lambda: unit() + part("溝プレート") + part("スタンド") + sensor() + wired() + \
    part("ボタン台") + part("ボタンカバー") + sum((button(k) for k in "DFJK"), [])


def dimension(d, a, b, s, ext=()):
    """寸法線。ext は [(部品側の点, 寸法線側の点), ...] の補助線。"""
    for p, q in ext:
        d.line([p, q], fill="#9aa3b2", width=2)
    a, b = np.array(a, float), np.array(b, float)
    d.line([tuple(a), tuple(b)], fill=INK, width=3)
    u = (b - a) / np.linalg.norm(b - a)
    n = np.array([-u[1], u[0]])
    for p, v in ((a, u), (b, -u)):
        d.polygon([tuple(p), tuple(p + v * 18 + n * 7), tuple(p + v * 18 - n * 7)], fill=INK)
    x, y = (a + b) / 2
    w = d.textlength(en.tr(s), font=font(28, True)) / 2 + 12
    d.rounded_rectangle([x - w, y - 22, x + w, y + 22], 8, fill="white")
    text(d, (x, y), s, 28, INK, True, "mm")


def top():
    """上から見た図。寸法はモデルから測る。"""
    body = tm.util.concatenate([part(n)[0][0] for n in FILE if n != "ケーブルホルダー"])
    (x0, y0, _), (x1, y1, z1) = body.bounds
    dia = lambda n: part(n)[0][0].extents[0]
    pr, br = dia("プラッター") / 2, dia("プラッター受け") / 2
    f, j = BTN["F"], BTN["J"]
    a30 = math.radians(-28)
    world = {"o": (0, 0), "u": (1, 1), "プラッター受け": (br * .975 * math.cos(a30), br * .975 * math.sin(a30)), "溝プレート": (66, 22),
             "ボタン": (BTN["K"][0] + 15, BTN["K"][1] + 2), "ボタンカバー": (62, -112), "USBケーブル": (-26, 93.5)} | {k: BTN[k] for k in "DFJK"}
    a, at = render(ALL(), (1300, 1500), [(0, -10, 600), (0, -10, 0), (0, 1, 0)], 1.35, {k: (*q, 40) for k, q in world.items()}, parallel=True)
    dx, dy = 190, 0
    im, d = canvas(1900, 1760)
    im.paste(a, (dx, dy))
    at = {k: (x + dx, y + dy) for k, (x, y) in at.items()}
    (ox, oy), k = at["o"], at["u"][0] - at["o"][0]
    P = lambda x, y: (ox + x * k, oy - y * k)
    left, low, mid = x0 - 16, y0 - 30, y0 - 12
    dimension(d, P(left, y1), P(left, y0), f"{y1 - y0:.0f} mm", [(P(28, y1), P(left - 3, y1)), (P(-4, y0), P(left - 3, y0))])
    dimension(d, P(x0, low), P(x1, low), f"{x1 - x0:.0f} mm", [(P(x, f[1] + 12), P(x, low - 3)) for x in (x0, x1)])
    dimension(d, P(f[0], mid), P(j[0], mid), f"{j[0] - f[0]:.0f} mm", [(P(x, f[1] - 17.5), P(x, mid - 3)) for x in (f[0], j[0])])
    dimension(d, P(-pr, 0), P(pr, 0), f"プラッター 直径{2 * pr:.0f} mm")
    for n in "DFJK":
        text(d, at[n], n, 40, "white", True, "mm")
    labels(d, at, {"USBケーブル": ("R", "奥から出る"), "溝プレート": ("R", f"プラッターの上に貼る。直径{dia('溝プレート'):.0f} mm"), "プラッター受け": ("R", f"直径{2 * br:.0f} mm"),
                   "ボタン": ("R", "30 mm × 4個"), "ボタンカバー": ("R", "")}, 0, P(x1 + 20, 0)[0], 1900, 70)
    text(d, P(x0, low - 14), f"高さは約{z1:.0f} mm。USBケーブルは寸法に含まない", 22, SUB)
    print(f"幅{x1 - x0:.1f} 奥行き{y1 - y0:.1f} 高さ{z1:.1f}")
    save(im, "top")


def parts():
    im, d = canvas(2300, 1500)
    ex = {"溝プレート": 168, "プラッター": 138, "ベアリング上": 113, "プラッター受け": 92, "ベアリング下": 70, "リング": 50, "ナット": 37, "磁石": 27}
    ms = []
    for n, z in ex.items():
        ms += move({"ベアリング上": bearing(H + 3), "ベアリング下": bearing(H - 7), "磁石": magnet()}.get(n) or part(n), (0, 0, z * 1.25))
    ms += move(sensor(), (0, 0, 24)) + part("スタンド") + move(part("マイコン台") + side(pico()), (46, 0, 14)) + move(holder(-40), (18, -14, 14))
    z = lambda n, h: h + ex[n] * 1.25
    pts = {"溝プレート": (72, -16, z("溝プレート", H + 18)), "プラッター": (72, -20, z("プラッター", H + 14)), "プラッター受け": (79, -20, z("プラッター受け", H + 2)), "リング": (23, -3, z("リング", H - 3)),
           "ナット": (12.6, -2, z("ナット", H - 10)), "ベアリング上": (-16, 0, z("ベアリング上", H + 6)), "ベアリング下": (-16, 0, z("ベアリング下", H - 4)), "磁石": (-2, 0, z("磁石", H - 11.5)),
           "センサー基板": (-11.6, -4, 31), "スタンド": (-68, -36, 14), "マイコン": (105.5, 6, Z + 15), "マイコン台": (107.3, -10, 20), "ケーブルホルダー": (81, -66, 20)}
    a, at = render(ms, (1000, 1400), [(110, -900, 330), (0, 0, 118), (0, 0, 1)], 1.5, pts)
    im.paste(a, (120, 80))
    at = {k: (x + 120, y + 80) for k, (x, y) in at.items()}
    labels(d, at, {"溝プレート": ("R", "プラッターの上に貼る滑り止め"), "プラッター": ("R", "手で回す円盤"), "プラッター受け": ("R", "回らない円盤"), "リング": ("R", "ベアリング下を囲む輪"), "ナット": ("R", "軸の先に下から締める"),
                   "マイコン": ("R", "Raspberry Pi Pico 2"), "マイコン台": ("R", "爪でスタンドに付く"), "ケーブルホルダー": ("R", "線をまとめる。4個"),
                   "ベアリング上": ("L", "6804RS"), "ベアリング下": ("L", "6804RS"), "磁石": ("L", "直径4×厚み2 mm"), "センサー基板": ("L", "AS5600"), "スタンド": ("L", "全体を支える")}, 250, 1090, 2260)
    ms = part("ボタン台") + move(part("ボタンカバー"), (0, 0, 48)) + sum((move(button(k), (0, 0, 105)) for k in "DFJK"), [])
    kx, ky = BTN["K"]
    b, at = render(ms, (700, 900), [(80, -800, 430), (0, -96, 72), (0, 0, 1)], 1.72,
                   {"ボタン": (kx + 16, ky, TOP + 106), "ボタンカバー": (kx + 22.9, ky, 66), "ボタン台": (kx + 22, ky - 6, 1.5)})
    im.paste(b, (1310, 560))
    text(d, (1330, 520), "ボタン側", 32, INK, True)
    labels(d, {k: (x + 1310, y + 560) for k, (x, y) in at.items()}, {"ボタン": ("R", "QANBA 30 mm × 4個"), "ボタンカバー": ("R", "ボタンをはめるふた"), "ボタン台": ("R", "スタンドにつなぐ底")}, 0, 2050, 2290)
    text(d, (30, 40), "プラッター側", 32, INK, True)
    text(d, (1330, 40), "組み立てた状態", 32, INK, True)
    c, _ = render(ALL(), (640, 380), FRONT, 1.36)
    im.paste(c, (1420, 80))
    text(d, (30, 1470), "色付きの名前：3Dプリントする10種類　　黒い名前：買う部品", 20, SUB)
    save(im, "parts")


def section():
    ms = cut(unit() + part("溝プレート") + part("スタンド") + sensor())
    pts = {"溝プレート": (52, 0, H + 18), "プラッター": (62, 0, H + 14), "プラッター受け": (72, 0, H + 2), "ナット": (11, 0, H - 9), "リング": (19, 0, H - 4), "スタンド": (74, 0, 1.5),
           "ベアリング上": (-15, 0, H + 8), "ベアリング下": (-15, 0, H - 5), "磁石": (-1.2, 0, H - 11.8), "センサー基板": (-9, 0, 6.8)}
    a, at = render(ms, (1400, 700), [(0, -600, 60), (0, 0, 20), (0, 0, 1)], 2.2, pts, parallel=True, section=True)
    im, d = canvas(2100, 760)
    im.paste(a, (300, 30))
    at = {k: (x + 300, y + 30) for k, (x, y) in at.items()}
    labels(d, at, {"溝プレート": ("R", "厚み1.2 mm"), "プラッター": ("R", "軸20.1 mm。内輪と一緒に回る"), "プラッター受け": ("R", "回らない"), "リング": ("R", "プラッター受けの裏に接着"), "ナット": ("R", "内輪だけを押す"), "スタンド": ("R", ""),
                   "ベアリング上": ("L", "プラッター受けの穴に入れる"), "ベアリング下": ("L", "プラッター受けの裏に当てる"), "磁石": ("L", "センサーとの隙間 1 mm"), "センサー基板": ("L", "チップが上")}, 330, 1690, 2100, 70)
    save(im, "section")


def step1():
    ex = {"プラッター": 96, "ベアリング上": 74, "プラッター受け": 52, "ベアリング下": 32, "リング": 14, "ナット": 0, "磁石": -9}
    ms = []
    for n, z in ex.items():
        ms += move({"ベアリング上": bearing(H + 3), "ベアリング下": bearing(H - 7), "磁石": magnet()}.get(n) or part(n), (0, 0, z * 1.3))
    z = lambda n, h: h + ex[n] * 1.3
    pts = {"プラッター": (72, -20, z("プラッター", H + 14)), "プラッター受け": (79, -20, z("プラッター受け", H + 2)), "リング": (23, -3, z("リング", H - 3)), "ナット": (12.6, -2, z("ナット", H - 10)),
           "ベアリング上": (-16, 0, z("ベアリング上", H + 6)), "ベアリング下": (-16, 0, z("ベアリング下", H - 4)), "磁石": (-2, 0, z("磁石", H - 11.5))}
    a, at = render(ms, (900, 900), [(110, -900, 250), (0, 0, 78), (0, 0, 1)], 2.1, pts)
    im, d = canvas(1500, 900)
    im.paste(a, (280, 0))
    at = {k: (x + 280, y) for k, (x, y) in at.items()}
    labels(d, at, {"プラッター": ("R", "最後に上から差し込む"), "プラッター受け": ("R", "穴のある面が上"), "リング": ("R", "プラッター受けの裏に接着"), "ナット": ("R", "下から締める"),
                   "ベアリング上": ("L", "プラッター受けの穴へ、上から"), "ベアリング下": ("L", "プラッター受けの裏へ、下から"), "磁石": ("L", "プラッターの軸先のくぼみに接着")}, 300, 1190, 1500)
    save(im, "step1-platter")


def step2():
    ms = part("スタンド") + move(sensor(), (0, 0, 34))
    a, at = render(ms, (1100, 760), [(150, -330, 260), (0, 0, 10), (0, 0, 1)], 1.35, {"a": (0, 0, 38), "b": (0, 0, 14), "センサー基板": (11.6, 0, 41), "中央柱": (21, 16, H), "スタンド": (63, -36, H - 6)})
    im, d = canvas(1500, 760)
    im.paste(a, (60, 0))
    at = {k: (x + 60, y) for k, (x, y) in at.items()}
    arrow(d, at.pop("a"), at.pop("b"))
    labels(d, at, {"センサー基板": ("R", "黒いチップが上。四隅の穴をピンに通す"), "中央柱": ("R", "ここにプラッターのリングが入る"), "スタンド": ("R", "")}, 0, 1090, 1500, 70)
    save(im, "step2-sensor")


def step3():
    cam = [(170, -120, 120), (62, 0, 6), (0, 0, 1)]
    tilt = tm.transformations.rotation_matrix(math.radians(12), [0, 1, 0], [X + 51, 0, Z])
    p = [(m.copy().apply_transform(tilt), c) for m, c in pico()]
    a, at = render(side(part("マイコン台"), True) + p, (760, 620), cam, 1.4, {"u": (X + 52, 0, Z + 3), "i0": (X + 9, 0, Z + 30), "i1": (X + 9, 0, Z + 15)})
    b, bt = render(part("スタンド") + sensor() + move(part("マイコン台") + side(pico()), (0, 0, 30)), (900, 760), [(150, -300, 330), (6, 0, 8), (0, 0, 1)], 1.25,
                   {"a": (49, 0, 74), "b": (49, 0, 50), "USB": (49, 27, 46)})
    im, d = canvas(1700, 800)
    im.paste(a, (0, 150))
    im.paste(b, (800, 40))
    text(d, (30, 40), "1. マイコンをはめる", 30, INK, True)
    text(d, (30, 84), "USB側を押さえの下へ斜めに入れ、反対側を押し下げる", 20, SUB)
    text(d, (830, 40), "2. スタンドに引っ掛ける", 30, INK, True)
    text(d, (830, 84), "右の腕2本をまたぐように、上から。USBは奥向き", 20, SUB)
    arrow(d, (at["i0"][0], at["i0"][1] + 150), (at["i1"][0], at["i1"][1] + 150))
    text(d, (at["u"][0] + 40, at["u"][1] + 150), "USB", 24, INK, True)
    arrow(d, (bt["a"][0] + 800, bt["a"][1] + 40), (bt["b"][0] + 800, bt["b"][1] + 40))
    text(d, (bt["USB"][0] + 818, bt["USB"][1] + 10), "USB", 24, INK, True)
    save(im, "step3-mcu")


def step4():
    ms = part("スタンド") + sensor() + part("マイコン台") + side(pico()) + holder(HOLD[0]) + holder(HOLD[1]) + part("ボタン台") + move(part("ボタンカバー"), (0, 0, 42)) + sum((move(button(k), (0, 0, 88)) for k in "DFJK"), [])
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


def cable_holder():
    """ケーブルホルダーの使い方。左は付ける位置、右は正面から見た断面。"""
    b, bt = render(part("スタンド") + sensor() + part("ボタン台") + wired() + thin_wires(), (1000, 900), [(40, -250, 400), (6, -30, 0), (0, 0, 1)], 1.0,
                   {i: (74 * math.cos(math.radians(q)), 74 * math.sin(math.radians(q)), 9) for i, q in enumerate(HOLD)})
    m, c = part("ケーブルホルダー")[0]
    m.apply_transform([[1, 0, 0, 0], [0, 0, -1, 3], [0, 1, 0, 0], [0, 0, 0, 1]])
    up = tm.transformations.rotation_matrix(math.pi / 2, [1, 0, 0])
    rod = lambda dia, x, z, k: (cyl(dia, -4, 4).apply_transform(up).apply_translation([x, 0, z]), k)
    ms = [(m, c), (box(-6, 6, -5, 5, 0, 3), COL["スタンド"]), rod(4, 4.55, 7.1, "#30343c"), rod(1.3, .8, 13.6, "#7d4fd1")]
    ms += [rod(1.3, x, z, "#7d4fd1") for x, z in ((-6.1, 5.8), (-4.7, 5.8), (-3.3, 5.8), (-1.9, 5.8), (-.5, 5.8), (-5.4, 7.1), (-4, 7.1), (-2.6, 7.1))]
    a, at = render(ms, (700, 640), [(0, -60, 7), (0, 0, 7), (0, 0, 1)], 1.15,
                   {"線": (-6.1, -4, 5.8), "ふた": (-3.5, -3, 10.6), "押": (.8, -4, 13.6), "USBケーブル": (4.55, -4, 7.1), "スタンド": (5, -5, 1.5)}, parallel=True)
    im, d = canvas(2100, 1000)
    im.paste(b, (0, 100))
    im.paste(a, (1200, 210))
    text(d, (30, 40), "1. スタンドの輪に付ける", 30, INK, True)
    text(d, (30, 84), "爪で上から挟む。ボタンの線に2個、USBケーブルに1個。残り1個は予備", 20, SUB)
    text(d, (1090, 40), "2. 線をはめる", 30, INK, True)
    text(d, (1090, 84), "細い線は1本ずつ、しなるふたの先を押し下げて入れる", 20, SUB)
    text(d, (1090, 114), "USBケーブルは溝へ、カチッと入るまで押し込む", 20, SUB)
    P = lambda k: (at[k][0] + 1200, at[k][1] + 210)
    for k, tx, an in (("ふた", 1190, "rm"), ("線", 1190, "rm"), ("USBケーブル", 1890, "lm"), ("スタンド", 1890, "lm")):
        x, y = P(k)
        d.line([(x, y), (tx + (10 if tx < 1500 else -10), y)], fill=INK, width=2)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=INK, outline="white")
        text(d, (tx, y), {"線": "細い線"}.get(k, k), 24, INK, True, an)
    x, y = P("押")
    arrow(d, (x, y - 110), (x, y - 24))
    for i, (x, y) in bt.items():
        y += 100
        d.ellipse([x - 44, y - 44, x + 44, y + 44], outline=TXT["ケーブルホルダー"], width=5)
    save(im, "cable-holder")


def step5():
    ms = part("スタンド") + sensor() + wired() + part("ボタン台") + part("ボタンカバー") + sum((button(k) for k in "DFJK"), []) + move(unit(), (0, 0, 62))
    a, at = render(ms, (1150, 900), [(120, -480, 210), (0, -26, 48), (0, 0, 1)], 1.3, {"プラッター": (71, -22, H + 76), "プラッター受け": (79, -20, H + 64), "中央柱": (-21, -19, H - 2), "p0": (-52, -20, 78), "p1": (-52, -20, 44)})
    im, d = canvas(1500, 900)
    im.paste(a, (0, 0))
    arrow(d, at.pop("p0"), at.pop("p1"))
    labels(d, at, {"プラッター": ("R", "組んだまま、まっすぐ下ろす"), "プラッター受け": ("R", "裏のリングを中央柱に合わせる"), "中央柱": ("R", "4本。この内側にリングが入る")}, 0, 1120, 1500, 70)
    save(im, "step5-join")


def step6():
    a, at = render(unit() + part("スタンド") + part("ボタン台") + part("ボタンカバー") + sum((button(k) for k in "DFJK"), []) + move(part("溝プレート"), (0, 0, 55)), (1150, 900), [(120, -420, 300), (0, -26, 34), (0, 0, 1)], 1.12,
                   {"溝プレート": (70, -16, H + 74), "プラッター": (70, -24, H + 15), "p0": (-60, -10, H + 66), "p1": (-60, -10, H + 24)})
    im, d = canvas(1500, 900)
    im.paste(a, (0, 0))
    arrow(d, at.pop("p0"), at.pop("p1"))
    labels(d, at, {"溝プレート": ("R", "溝のある面が上"), "プラッター": ("R", "外周をそろえて貼る")}, 0, 1120, 1500, 70)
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
            tw = d.textlength(en.tr(tag), font=font(23, True)) + 28
            d.rounded_rectangle([x + w - 24 - tw, y + h - 112, x + w - 24, y + h - 72], 20, fill="#eef2f7")
            text(d, (x + w - 24 - tw / 2, y + h - 92), tag, 23, INK, True, "mm")
    if foot:
        text(d, (30, rows * h + 55), foot, 22, INK, True)
    save(im, name)


def printed():
    v = lambda t, k=1: [(t[0] + 120 * k, t[1] - 300 * k, t[2] + 250 * k), t, (0, 0, 1)]
    dim = {"プラッター": "直径150 mm", "溝プレート": "直径148・厚み1.2 mm", "プラッター受け": "直径164 mm", "リング": "外径46.4 mm（刻印あり）", "ナット": "外径26 mm", "スタンド": "直径160・高さ22.7 mm",
           "ボタン台": "幅166 mm", "ボタンカバー": "幅166・高さ31.5 mm", "マイコン台": "79×27 mm", "ケーブルホルダー": "16×13 mm × 4個"}
    plate = {"プラッター": 1, "リング": 1, "ナット": 1, "プラッター受け": 2, "溝プレート": 3, "スタンド": 4, "ボタンカバー": 5, "ボタン台": 5, "マイコン台": 6, "ケーブルホルダー": 6}
    items = []
    for n in plate:
        ms = part(n)
        c = ms[0][0].bounds.mean(axis=0)
        k = max(ms[0][0].extents) / 165
        items.append((ms, v(tuple(c), k), 1.15 if n == "ケーブルホルダー" else 1.45 if k < .5 else 1.55, n, dim[n], f"プレート{plate[n]}", TXT[n]))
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


FIGS = dict(top=top, parts=parts, section=section, step1=step1, step2=step2, step3=step3, step4=step4, holder=cable_holder, step5=step5, step6=step6, printed=printed, bought=bought)


def v2_route(dc, top):
    """A04の検査に使った経路。ボタンはカバーを閉めたときの位置。"""
    blue, purple, orange = "#1859aa", "#6234aa", "#b35014"
    pts = {k: (x,y,7) for k,(x,y) in dc.KEYS.items()}
    pts.update(tie=(-40,36,8.6), exit=(-40,55,8.6), sensor=(0,0,9),
               slot=(18,2,7), bend=(39,4,10), plug=(-28,dc.Y,14))
    im,at = render(top,(1440,1320),[(0,-14,350),(0,-14,0),(0,1,0)],1.28,
                   points=pts,parallel=True)
    d = ImageDraw.Draw(im)
    for k in dc.KEYS:
        x,y = at[k]
        d.ellipse((x-44,y-44,x+44,y+44),fill="white",outline=purple,width=5)
        text(d,(x,y),k,43,purple,True,"mm")
    text(d,at["plug"],"USB",28,"white",True,"mm")
    x,y = at["tie"]
    d.rounded_rectangle((x-25,y-9,x+25,y+9),4,fill="#ffae50",outline=INK,width=2)
    d.line([(x-25,y),(x-105,y),(x-145,y-40),(44,y-40)],fill=orange,width=4)
    text(d,(44,y-72),"結束バンド",30,orange,True)
    text(d,(44,y-6),"横穴に通す",24,INK)
    x,y = at["exit"]
    d.line([(x-17,y),(x-114,y-45),(44,y-45)],fill=INK,width=4)
    text(d,(44,y-78),"USB出口",30,INK,True)
    x,y = at["sensor"]
    text(d,(x,y-138),"AS5600",30,INK,True,"mm")
    for k,dx,dy,caption in [("slot",230,-412,"基板の外で束ねる"),("bend",89,-273,"右の柱の間を通す")]:
        x,y = at[k]
        d.line([(x,y),(x+dx,y+dy),(x+dx+35,y+dy)],fill=blue,width=4)
        d.ellipse((x-8,y-8,x+8,y+8),fill=blue,outline="white",width=2)
        text(d,(x+dx+45,y+dy),caption,25,blue,True)
    out,draw = canvas(1440,1590)
    out.paste(im,(0,70))
    text(draw,(42,43),"スタンド上の配線　上から見た図",37,INK,True)
    text(draw,(1398,43),"djc4omm v2    A04",27,SUB,True,"rm")
    for j,(color,caption) in enumerate([
            (INK,"USBはDの奥を回し、台の上に載せて左奥へ出す。"),
            (blue,"センサーの5本は裏で横に並べ、右で束ねて基板の上へ。"),
            (purple,"D・Kは左右から、F・Jは手前から。基板上で各穴へ分ける。")]):
        y = 1420+j*55
        draw.line([(46,y),(100,y)],fill=color,width=12)
        text(draw,(123,y),caption,30,INK)
    save(out,"v2-route")


def v2_inside():
    import v2 as dc
    p, e = dc.printed(), dc.electronics()
    x, y, z = dc.PX, dc.Y, dc.PCB
    pads = [cyl(1.65,z+1,z+1.06,dc.row_x(i),y+dy) for i in range(1,31) for dy in (*dc.PADS,*dc.RAILS)]
    pads += [cyl(1.65,z+1,z+1.06,dx,y+dy) for dx in (-41.91,41.91) for dy in (-1.27,1.27)]
    pins = [box(dc.row_x(i)-.32,dc.row_x(i)+.32,b-.32,b+.32,dc.PCB-dc.TAIL,dc.PICO-2.54)
            for b in (y-8.89,y+8.89) for i in range(11,31)]
    groups = [
        [(p['mcu_base'], COL['マイコン台'])],
        [(e['PCB'], '#394454'), (tm.util.concatenate(pads), '#f5c252')],
        [(e['Pico'], '#27845c'), (e['USB'], '#bdc4cc'), (e['DEBUG'], '#dedede'),
         (box(x-3.5,x+3.5,y-3.5,y+3.5,dc.PICO+1,dc.PICO+2), INK),
         (tm.util.concatenate(pins), '#adb6bc')]
        + [(m, INK) for k,m in e.items() if k.startswith('header')]
    ]
    im,d = canvas(1740,900)
    top = [(p['stand'], COL['スタンド'])] + sensor() + sum(groups, [])
    top += [(m,SUB) for k,m in e.items() if k.startswith('M2')]
    top += [(e['plug'],INK)] + tubes(dc.usb_path(),4,INK)
    top += tubes(dc.SENSOR_PATH,4,"#2c78d4")
    for i in range(5):  # 基板の裏は1本ずつ横に並べる
        top += tubes(np.array([(6.6,(i-2)*2,4.3),(12,(i-2)*1.5,4.5),(15,(i-2)*.5,5.8)]),1.3,"#2c78d4")
    for k in dc.KEYS:
        top += tubes(dc.button_path(k),4,"#7d4fd1")
    v2_route(dc, top)
    left,_ = render(top,(850,785),[(0,-14,350),(0,-14,0),(0,1,0)],1.28,parallel=True)
    im.paste(left,(0,72))
    for i,(label,col) in enumerate([('ボタンの配線','#7d4fd1'),('センサーの配線','#2c78d4'),('USBケーブル',INK)]):
        u = 100+i*236
        d.line([(u,866),(u+32,866)],fill=col,width=9)
        text(d,(u+46,866),label,21,INK)
    stack = sum([move(g,(0,0,i*31)) for i,g in enumerate(groups)], [])
    pts = {'マイコン台':(42,y-10,4), '試作基板':(43,y-10,40), 'Pico 2 H':(36,y-7,75)}
    right,at = render(stack,(755,785),[(70,y-190,170),(0,y,45),(0,0,1)],1.08,points=pts,parallel=True)
    notes = {'マイコン台':('R','M2 × 4'), '試作基板':('R','88.9 × 52.1 × 1 mm'),
             'Pico 2 H':('R','40ピンを直付け')}
    im.paste(right,(795,72))
    labels(d, {k:(u+795,v+72) for k,(u,v) in at.items()}, notes, 0, 1470, 1740)
    text(d,(425,42),'カバーを外した状態',30,INK,True,'mm')
    text(d,(1170,42),'基板の重ね方',30,INK,True,'mm')
    save(im, 'v2-inside')



def v2_section():
    """3か所の断面を同一縮尺で並べる。スタンドと回転部は印刷用STLを切る。"""
    import v2 as dc
    from shapely.geometry import Polygon
    p,h = dc.printed(),dc.hardware()
    im,d = canvas(1740,810)
    w,desk,scale = 528,570,11
    hi = '#b24027'
    for i,(title,surface,z,clear,extra) in enumerate([
            ('回転軸','上面',dc.HEIGHT,'カバーとの隙間','センサー下は 6 mm のまま'),
            ('ボタン端子','押す面',dc.TOP+5.6,'端子から底板まで','配線を含めて残る隙間'),
            ('Pico 2 H','基板裏',dc.PICO,'ピン先から床まで','ピンは切らない')]):
        u = 32+i*572
        x,y = [(-5,0),(dc.KEYS['J'][0]-24,dc.KEYS['J'][1]),(0,dc.Y-8.89)][i]
        local,g = canvas(w,desk+1)
        def xy(a,b):
            return (round(scale*(a-x)),round(desk-scale*b))

        def trace(mesh,color):
            cut = mesh.section(plane_origin=(0,y,0),plane_normal=(0,1,0))
            if cut is None:
                return
            loops = sorted([Polygon(c[:,[0,2]]) for c in cut.discrete],key=lambda a:-a.area)
            for j,loop in enumerate(loops):
                nested = sum(a.contains(loop.representative_point()) for a in loops[:j])
                g.polygon([xy(*q) for q in loop.exterior.coords],fill='white' if nested%2 else color,outline=INK)

        def gap(a,b,c):
            ax,top = xy(a,c)
            _,base = xy(a,b)
            g.line([(ax,top),(ax,base)],fill=hi,width=4)
            for yy in (top,base):
                g.line([(ax-8,yy),(ax+8,yy)],fill=hi,width=3)
            return c-b

        if i==0:
            for name in ('スタンド','プラッター受け','リング','ナット','プラッター','溝プレート','ボタンカバー'):
                trace(p[FILE[name]].copy().apply_transform(dc.rot(math.radians(-48),[0,0,1])),COL[name])
            for m,col in bearing(dc.H+3)+bearing(dc.H-7)+magnet()+sensor():
                trace(m.copy().apply_transform(dc.rot(math.radians(-48),[0,0,1])),col)
            fix = tm.util.concatenate([m for k,m in h.items() if k.startswith('M3 fix')])
            trace(fix.apply_transform(dc.rot(math.radians(-48),[0,0,1])),'#8b98a8')
            delta = gap(36,dc.TOP,dc.DISC-4)
        elif i==1:
            for name in ('スタンド','ボタンカバー'):
                trace(p[FILE[name]],COL[name])
            # パネル下で張り出す爪は実際の輪郭より大きめの検査範囲を示す。
            trace(h['J solder'],'#efe5ff')
            trace(h['J'],'#e1e6ed')
            cx = dc.KEYS['J'][0]
            for s in (-1,1):
                g.rectangle([xy(cx+s*4-.4,dc.TOP-19.7),xy(cx+s*4+.4,dc.TAB)],'#d6a13e',INK)
            text(g,xy(cx,25),'Gravity KS',27,INK,True,'mm')
            text(g,xy(cx,21),'Ø30',23,SUB,False,'mm')
            delta = gap(cx+4,dc.POCKET,dc.TAB)
        else:
            for name in ('スタンド','マイコン台','ボタンカバー','プラッター','溝プレート'):
                trace(p[FILE[name]],COL[name])
            for k,col in [('PCB','#374559'),('Pico','#27845c'),('header -1',INK),('solder -1','#d9b13b')]:
                trace(h[k],col)
            for a in range(0,38,2):
                g.line([xy(a,20.64),xy(a+1,20.64)],fill=SUB,width=3)
            text(g,xy(16,23.2),'A02    20.64',22,SUB,False,'mm')
            text(g,xy(16,16),f'A04    {dc.PICO:.2f}',25,'#196041',True,'mm')
            arrow(g,xy(31,20.3),xy(31,13.65),'#196041',5)
            delta = gap(dc.row_x(30),dc.FLOOR,dc.PCB-dc.TAIL)
        im.paste(local,(u,0))
        text(d,(u,42),title,32,INK,True)
        text(d,(u+w,44),f'{en.tr(surface)}  {z:.2f} mm',23,SUB,False,'rm')
        d.line([(u,80),(u+w,80)],fill='#dfe4ea',width=2)
        d.line([(u,desk),(u+w,desk)],fill=INK,width=3)
        text(d,(u,desk+57),clear,27,INK,True)
        text(d,(u+w,desk+57),f'{delta:.2f} mm',32,hi,True,'rm')
        note = en.tr(extra) + (f'   {dc.TAB-dc.WIRE_DROP-dc.POCKET:.2f} mm' if i==1 else '')
        text(d,(u,desk+109),note,23,SUB)
    save(im,'v2-section')


def v2_fix():
    """A04で変えた固定。裏から見たねじの位置と、センサー基板の爪の断面。"""
    import v2 as dc
    from shapely.geometry import Polygon
    p,h = dc.printed(),dc.hardware()
    red = '#d9482b'
    im,d = canvas(1740,860)
    turn = dc.rot(math.pi,[0,1,0])
    under = [(p['stand'],COL['スタンド'])]
    under += [(m,red if 'fix' in k else SUB) for k,m in h.items() if k.startswith('M3')]
    # 座ぐりの奥のねじ頭を、裏の面まで伸ばした印で示す
    under += [(dc.tube(5.2,6.4,-.6,.2).apply_translation([x,y,0]),red) for x,y in dc.FIX]
    under = [(m.copy().apply_transform(turn),c) for m,c in under]
    left,at = render(under,(830,760),[(0,-14,350),(0,-14,0),(0,1,0)],1.28,parallel=True,
                     points={str(i):(-x,y,1) for i,(x,y) in enumerate(dc.FIX)})
    im.paste(left,(0,80))
    text(d,(415,42),'裏から見たスタンド',30,INK,True,'mm')
    text(d,(415,830),'赤の4か所を M3 × 16 で留める',27,red,True,'mm')

    def section(origin,normal,axis,scale,size,centre,layers,u):
        local,g = canvas(*size)
        def xy(a,b):
            return (round(size[0]/2+scale*(a-centre[0])),round(size[1]/2-scale*(b-centre[1])))
        for mesh,color in layers:
            cut = mesh.section(plane_origin=origin,plane_normal=normal)
            if cut is None:
                continue
            loops = sorted([Polygon(np.c_[(c-origin)@axis,c[:,2]]) for c in cut.discrete if len(c)>3],key=lambda a:-a.area)
            for j,loop in enumerate(loops):
                nested = sum(a.contains(loop.representative_point()) for a in loops[:j])
                g.polygon([xy(*q) for q in loop.exterior.coords],fill='white' if nested%2 else color,outline=INK)
        im.paste(local,(u,80))
        return lambda a,b: (xy(a,b)[0]+u,xy(a,b)[1]+80)

    a = math.radians(48.5)
    radial = np.array([math.cos(a),math.sin(a),0])
    screw = tm.util.concatenate([m for k,m in h.items() if k.startswith('M3 fix')])
    at = section(np.zeros(3),[-radial[1],radial[0],0],radial,17,(410,620),(26,17),
                 [(p['stand'],COL['スタンド']),(p['platter_base'],COL['プラッター受け']),(screw,'#8b98a8')],870)
    text(d,(1075,42),'ねじの断面',30,INK,True,'mm')
    text(d,at(25,33.4),'プラッター受け',24,INK,True,'mm')
    text(d,(1075,745),'スタンドの下から締める',24,INK,False,'mm')
    text(d,(1075,783),'M3 × 16',24,SUB,False,'mm')
    diag = np.array([-1,1,0])/2**.5
    at = section(np.array([7.9,7.9,0]),[1,1,0],diag,48,(400,620),(0,5),
                 [(p['stand'],COL['スタンド']),(h['AS5600'],'#dfe6f0')],1320)
    text(d,(1520,42),'センサー基板の爪',30,INK,True,'mm')
    text(d,at(-2.9,6.8),'基板',24,INK,True,'mm')
    for s in (-1,1):
        arrow(d,at(s*3.3,8.9),at(s*2.1,8.9),red,5)
    text(d,(1520,745),'穴を通るときだけ内側にしなる',24,INK,False,'mm')
    text(d,(1520,783),'穴 3.5〜3.6 mm',24,SUB,False,'mm')
    save(im,'v2-fix')

RED, BLUE, STEEL, WIRE, VIOLET, GLUE = '#d9482b', '#1859aa', '#5b6675', '#2c78d4', '#7d4fd1', '#ff9f1c'
back = lambda q: (-q[0], q[1], -q[2])     # 左右を軸に裏返した点


def over(ms):
    """部品を裏返す。左右が入れ替わる。"""
    r = tm.transformations.rotation_matrix(math.pi, [0, 1, 0])
    return [(m.copy().apply_transform(r), c) for m, c in ms]


def panels(name, items, cols=2, size=(850, 600)):
    """番号付きのコマ割り。items は (題, 説明, 部品, カメラ, 拡大, 印) か (題, 説明, 描く関数)。
    印は ("arrow", 始点, 終点)、("line", 始点, 終点, 色)、("tag", 点, 文, 色, 右へ, 下へ)、("mark", 点, 文, 色)。"""
    w, h = size
    rows = math.ceil(len(items) / cols)
    im, d = canvas(cols * (w + 20) + 20, rows * (h + 170) + 20)
    for i, (title, sub, *what) in enumerate(items):
        x, y = 20 + i % cols * (w + 20), 10 + i // cols * (h + 170)
        if len(what) == 1:
            what[0](im, d, x + 10, y + 84, w - 20, h)
        else:
            ms, cam, zoom, marks = what
            pts = {f"{j}{k}": q for j, m in enumerate(marks) for k, q in enumerate(m[1:3]) if isinstance(q, tuple)}
            a, at = render(ms, (w - 20, h), cam, zoom, pts, parallel=cam[2][2] == 0)
            im.paste(a, (x + 10, y + 84))
            at = {k: (u + x + 10, v + y + 84) for k, (u, v) in at.items()}
            for j, m in enumerate(marks):
                p = at[f"{j}0"]
                if m[0] == "arrow":
                    arrow(d, p, at[f"{j}1"])
                elif m[0] == "line":
                    d.line([p, at[f"{j}1"]], fill=m[3], width=3)
                elif m[0] == "mark":
                    d.ellipse((p[0] - 34, p[1] - 34, p[0] + 34, p[1] + 34), fill="white", outline=m[3], width=4)
                    text(d, p, m[2], 40, m[3], True, "mm")
                else:
                    _, _, s, c, dx, dy = m
                    q = (p[0] + dx, p[1] + dy)
                    d.line([p, q], fill=c, width=3)
                    d.ellipse((p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6), fill=c, outline="white", width=2)
                    n = d.textlength(en.tr(s), font=font(24, True)) + 20
                    x0 = q[0] if dx >= 0 else q[0] - n
                    x0 = min(max(x0, x + 12), x + w - 12 - n)
                    d.rounded_rectangle((x0, q[1] - 20, x0 + n, q[1] + 20), 8, fill="white", outline=c, width=2)
                    text(d, (x0 + 10, q[1]), s, 24, c, True)
        d.rounded_rectangle((x, y, x + w, y + h + 150), 18, outline="#d5dae2", width=3)
        d.ellipse((x + 22, y + 20, x + 72, y + 70), fill=INK)
        text(d, (x + 47, y + 45), str(i + 1), 30, "white", True, "mm")
        text(d, (x + 90, y + 45), title, 30, INK, True)
        text(d, (x + 28, y + h + 116), sub, 23, SUB)
    save(im, name)


def v2_steps():
    """djc4omm v2の組み立て（docs/v2-assembly.md）。全体の構成図と、手順1〜7のコマ割り。形は印刷用STLと検査用の寸法から取る。"""
    import v2 as dc
    from shapely.geometry import Polygon
    p, e, h = dc.printed(), dc.electronics(), dc.hardware()
    P = lambda n: [(p[FILE[n]], COL[n])]
    H, TOP, Y = dc.H, dc.TOP, dc.Y
    mag = [(cyl(4, H - 12.5, H - 10.5), "#e03a3a")]
    up_b, low_b = bearing(H + 3), bearing(H - 7)
    M2 = [(tm.util.concatenate([cyl(4, dc.PCB + 1, dc.PCB + 2.6, x, y), cyl(1.9, dc.PCB - 4, dc.PCB + 1, x, y)]), STEEL) for x, y in dc.POSTS]
    fix = [(h[f"M3 fix {i}"], RED) for i in range(4)]
    case = [(tm.util.concatenate([cyl(5.5, .6, 2.6, x, y), cyl(2.6, 2.6, 14.6, x, y)]), BLUE) for x, y in dc.CASE]
    ring = lambda pts, c: [(dc.tube(4.6, 6.2, -.8, .2).apply_translation([x, y, 0]), c) for x, y in pts]
    key = lambda x, y: [(cyl(28.9, TOP - 19.7, TOP, x, y), "#6a7280"), (cyl(33.6, TOP, TOP + 2.8, x, y), "#f2efe6"), (cyl(25.5, TOP + 2.8, TOP + 5.6, x, y), "#f08a45")] + \
        [(box(x + s * 4 - .4, x + s * 4 + .4, y - 1.4, y + 1.4, dc.TAB, TOP - 19.7), "#d9b13b") for s in (-1, 1)]
    keys = sum((key(*q) for q in dc.KEYS.values()), [])
    pads = [cyl(1.65, dc.PCB + 1, dc.PCB + 1.06, dc.row_x(i), Y + dy) for i in range(1, 31) for dy in (*dc.PADS, *dc.RAILS)]
    pins = [box(dc.row_x(i) - .32, dc.row_x(i) + .32, b - .32, b + .32, dc.PCB - dc.TAIL, dc.PICO - 2.54) for b in (Y - 8.89, Y + 8.89) for i in range(11, 31)]
    board = [(e["PCB"], "#394454"), (tm.util.concatenate(pads), "#f5c252"), (e["Pico"], "#27845c"), (e["USB"], "#bdc4cc"), (e["DEBUG"], "#dedede"),
             (tm.util.concatenate(pins), "#adb6bc")] + [(m, INK) for k, m in e.items() if k.startswith("header")]
    fan = sum((tubes(np.array([(6.6, (i - 2) * 2, 4.3), (12, (i - 2) * 1.5, 4.5), (15, (i - 2) * .5, 5.8)]), 1.3, WIRE) for i in range(5)), [])
    leads = tubes(dc.SENSOR_PATH, 4, WIRE)
    usb = [(e["plug"], INK)] + tubes(dc.usb_path(), 4, INK)
    tie = [(box(-44.8, -35.2, 35, 37.5, a, a + 1.2), "#ffae50") for a in (3.4, 10.6)] + [(box(x, x + 1.2, 35, 37.5, 3.4, 11.8), "#ffae50") for x in (-44.8, -36.4)]
    runs = sum((tubes(dc.button_path(k), 4, VIOLET) for k in dc.KEYS), [])
    unit = P("プラッター受け") + up_b + low_b + P("リング") + P("ナット") + P("プラッター") + mag
    cover = P("ボタンカバー") + keys
    based = P("スタンド") + P("マイコン台")
    inner = based + board + M2 + sensor() + fan + leads
    T = lambda n: TXT[n]
    top = [(0, -14, 350), (0, -14, 0), (0, 1, 0)]
    obl = lambda z=20, x=90, y=-440, c=300: [(x, y, c), (0, -14, z), (0, 0, 1)]

    # 全体の構成
    ex = [("溝プレート", P("溝プレート"), 262, (57, -14, dc.HEIGHT), "7"), ("プラッター", P("プラッター"), 226, (58, -14, dc.DISC - 2), "1"),
          ("ベアリング上", up_b, 208, (-16, 0, H + 6), "1"), ("プラッター受け", P("プラッター受け"), 188, (29.6, -3, H + 4), "1"),
          ("ベアリング下", low_b, 174, (-16, 0, H - 4), "1"), ("リング", P("リング"), 158, (23, -2, H - 3), "1"), ("ナット", P("ナット"), 146, (12.6, -2, H - 9), "1"),
          ("磁石", mag, 136, (-2, 0, H - 11.5), "1"), ("ボタン", keys, 92, (-83, -55, TOP + 1.5), "4"), ("ボタンカバー", P("ボタンカバー"), 52, (90, -50, 20), "5"),
          ("M2のねじ 4本", M2, 26, (-41, -57, 11), "2"), ("試作基板", board, 8, (-44, Y - 12, 9), "2"), ("センサー基板", sensor(), 8, (-11.6, 2, 7), "3"),
          ("マイコン台", P("マイコン台"), -14, (44, Y - 14, 4), "2"), ("スタンド", P("スタンド"), -56, (84, -46, 3), "2"),
          ("M3 × 12  6本", case, -108, (-60, -71.5, 2), "5"), ("M3 × 16  4本", fix, -118, (29, -5.5, 13), "6")]
    ms = sum((move(m, (0, 0, z)) for _, m, z, _, _ in ex), [])
    a, at = render(ms, (1100, 1750), [(120, -1500, 520), (0, -14, 92), (0, 0, 1)], 1.62, {n: (q[0], q[1], q[2] + z) for n, _, z, q, _ in ex})
    im, d = canvas(1980, 1830)
    im.paste(a, (440, 40))
    at = {k: (x + 440, y + 40) for k, (x, y) in at.items()}
    bought = {"ベアリング上", "ベアリング下", "磁石", "ボタン", "試作基板", "センサー基板", "M2のねじ 4本", "M3 × 12  6本", "M3 × 16  4本"}
    labels(d, at, {n: ("L" if n in bought else "R", f"手順{s}") for n, _, _, _, s in ex}, 400, 1580, 1980, 78)
    text(d, (400, 40), "買う部品", 32, INK, True, "rm")
    text(d, (1580, 40), "印刷する部品", 32, INK, True)
    save(im, "v2-overview")

    # 1 プラッター。プラッター受けの上面には、ふちより1.3高い輪がある
    B = p["platter_base"]
    good = B.copy().apply_translation([-37, 0, -H])
    bad = B.copy().apply_translation([0, 0, -H]).apply_transform(dc.rot(math.pi, [0, 1, 0])).apply_translation([37, 0, 9.8])
    rim = tm.creation.annulus(16.4, 21.4, .3, sections=128).apply_translation([-37, 0, 9.95])
    c1 = lambda z, y=-300, c=170: [(60, y, c), (0, 0, z), (0, 0, 1)]
    panels("v2-step1", [
        ("磁石を軸の先に接着", "プラッターを裏返して置く。くぼみに接着し、乾かす", over(P("プラッター")) + move(over(mag), (0, 0, 22)), c1(-20), 1.35,
         [("arrow", (12, 0, 12), (12, 0, -8)), ("tag", (2, 0, 10), "磁石", RED, 110, -30)]),
        ("プラッター受けの向き", "出っ張った輪（赤）がある面が上。平らな面は下", [(good, COL["プラッター受け"]), (rim, RED), (bad, COL["プラッター受け"])],
         [(0, -190, 150), (0, 0, 2), (0, 0, 1)], 1.15,
         [("mark", (-37, 0, 34), "正", "#1f8a4c"), ("mark", (37, 0, 34), "誤", RED), ("tag", (-37, -19, 10), "この輪が上", RED, -20, 170), ("tag", (37, -26, 9.8), "上下が逆", INK, 10, 160)]),
        ("ベアリング上を入れる", "出っ張った輪の穴へ、上から奥まで", P("プラッター受け") + move(up_b, (0, 0, 26)), c1(H + 14, -190, 130), 1.2,
         [("arrow", (-24, 0, H + 44), (-24, 0, H + 18)), ("tag", (16, 0, H + 32), "ベアリング上", INK, 90, -30), ("tag", (29, -6, H + 4), "プラッター受け", T("プラッター受け"), 60, 90)]),
        ("裏返して、下側を付ける", "ベアリング下を当て、リングで囲む。接着はリングだけ", over(P("プラッター受け") + up_b + move(low_b, (0, 0, -18)) + move(P("リング"), (0, 0, -40)) + ring_marks(dc)),
         c1(4 - H + 12, -230, 150), 1.18,
         [("arrow", (-31, 0, 28), (-31, 0, -8)), ("tag", (23, 0, 21), "リング", T("リング"), 80, -20), ("tag", (16, 0, -1), "ベアリング下", INK, 100, 10),
          ("tag", (26, -5.5, -H), "下穴に接着剤を入れない", RED, 30, 130)]),
        ("プラッターを差し込む", "表に戻し、軸を2個のベアリングに通す", P("プラッター受け") + up_b + low_b + P("リング") + move(P("プラッター") + mag, (0, 0, 40)), c1(H + 20, -400, 110), 1.42,
         [("arrow", (-46, 0, H + 40), (-46, 0, H + 14)), ("tag", (58, -10, dc.DISC + 38), "プラッター", T("プラッター"), 30, 70)]),
        ("ナットを締める", "裏から。ガタが消えたら止める。端を揺すって確かめる", over(P("プラッター受け") + up_b + low_b + P("リング") + P("プラッター") + mag + move(P("ナット"), (0, 0, -24))), c1(-14, -360, 210), 1.42,
         [("arrow", (-19, 0, 12), (-19, 0, -8)), ("tag", (12.6, 0, 11), "ナット", T("ナット"), 90, -20)]),
    ], 2)

    # 2 マイコン台と基板
    tabs = [(box(s * 35.15 - 1.05, s * 35.15 + 1.05, Y + t * 16.15 - 1.05, Y + t * 16.15 + 1.05, .6, 3.7), RED) for s in (-1, 1) for t in (-1, 1)]
    glue = [(box(-36, 36, Y + s * 21.7 - .9, Y + s * 21.7 + .9, 2.6, 3.3), GLUE) for s in (-1, 1)] + [(box(s * 40.4 - .9, s * 40.4 + .9, Y - 13, Y + 13, 2.6, 3.3), GLUE) for s in (-1, 1)]
    near = [(70, -300, 230), (0, -28, 10), (0, 0, 1)]
    panels("v2-step2", [
        ("マイコン台の向き", "切り欠きを右に。赤い突起4か所を台の内側へ", P("スタンド") + tabs + move(P("マイコン台"), (0, 0, 34)), near, 1.2,
         [("arrow", (-62, Y, 40), (-62, Y, 14)), ("tag", (37, Y + 9, 38), "切り欠き 2か所", T("マイコン台"), 40, -90), ("tag", (35, Y - 16, 3), "突起", RED, 50, 90)]),
        ("基板を仮置きする", "USBは左。4本の柱に平らに載り、ぐらつかないこと", based + board, near, 1.2,
         [("tag", (-6, Y, 14), "USB", INK, -120, -120), ("tag", (dc.POSTS[2][0], dc.POSTS[2][1], 9), "柱に載る", T("マイコン台"), 60, 90)]),
        ("マイコン台を接着する", "基板をいったん外し、橙の所に接着剤を付けて乾かす", P("スタンド") + tabs + glue + move(P("マイコン台"), (0, 0, 34)), near, 1.2,
         [("arrow", (-62, Y, 40), (-62, Y, 14)), ("tag", (10, Y - 21.7, 3), "接着剤", "#b86a00", 70, 100)]),
        ("基板をねじで留める", "上からM2 × 5を4本。M2 × 6でも代用できる", based + board + move(M2, (0, 0, 24)), near, 1.2,
         [("line", (x, y, 28), (x, y, 11), STEEL) for x, y in dc.POSTS] + [("tag", (dc.POSTS[3][0], dc.POSTS[3][1], 35), "M2のねじ 4本", STEEL, 60, -60)]),
    ])

    # 3 センサー基板
    def clip(im, d, x, y, w, hh):
        local, g = canvas(w, hh)
        for j, (u0, lift) in enumerate(((w * .27, 4.2), (w * .75, 0))):
            xy = lambda a, b: (round(u0 + 40 * a), round(hh - 60 - 36 * b))
            diag = np.array([-1, 1, 0]) / 2 ** .5
            for mesh, color in ((p["stand"], COL["スタンド"]), (h["AS5600"].copy().apply_translation([0, 0, lift]), "#dfe6f0")):
                c = mesh.section(plane_origin=[7.9, 7.9, 0], plane_normal=[1, 1, 0])
                loops = sorted((Polygon(np.c_[(q - [7.9, 7.9, 0]) @ diag, q[:, 2]]) for q in c.discrete if len(q) > 3), key=lambda a: -a.area)
                for l in loops:
                    l = l.intersection(Polygon([(-4.4, 0), (4.4, 0), (4.4, 14), (-4.4, 14)]))
                    for l in getattr(l, "geoms", [l]):
                        if not l.is_empty:
                            g.polygon([xy(*q) for q in l.exterior.coords], fill=color, outline=INK)
            text(g, (u0, 30), ("押す前", "はまった状態")[j], 26, INK, True, "mm")
            if j == 0:
                for s in (-1, 1):
                    arrow(g, xy(s * 3.2, 14), xy(s * 3.2, 11.9))
        im.paste(local, (x, y))
    close = [(40, -95, 85), (2, 0, 10), (0, 0, 1)]
    panels("v2-step3", [
        ("線を裏で横に並べる", "裏から見た図。重ねない。はんだと線の先は2.5 mm以内", over(sensor() + fan), [(20, -62, 62), (-3, 0, -6), (0, 0, 1)], 1.3,
         [("tag", back((12, 0, 4)), "線 5本", BLUE, -60, 130)]),
        ("チップを上にして合わせる", "四隅の穴を、4本の爪の真上へ", P("スタンド") + move(sensor() + fan, (0, 0, 16)), close, 1.05,
         [("arrow", (-15, 0, 27), (-15, 0, 14)), ("tag", (0, 0, 25), "黒いチップ", INK, -210, -60), ("tag", (7.9, -7.9, 9), "爪 4本", RED, 60, 120)]),
        ("ふちを押してはめる", "対角に少しずつ。4本とも爪が穴の上で開くまで", clip),
        ("線を右の柱の間へ", "基板の外で束ね、試作基板の上へ回す", inner, [(8, -8, 200), (8, -8, 0), (0, 1, 0)], 2.0,
         [("tag", (39, 4, 10), "センサーの線", BLUE, 40, -60)]),
    ])

    # 4 ボタン
    K = dc.KEYS
    under = over(cover)
    wires = []
    names = list(K)
    for n in names:
        x, y = K[n]
        wires += tubes(np.array([(x - 4, y, 4), (x - 4, y + 9, 5), (x * .72, y + 20, 7), (x * .35, -30, 8)]), 2.2, VIOLET)
    for a, b in zip(names, names[1:]):
        (x, y), (u, v) = K[a], K[b]
        lift = 10 if {a, b} == {"F", "J"} else 0
        wires += tubes(np.array([(x + 4, y, 4), (x + 5, y + 5 + lift, 3), (u + 3, v + 5 + lift, 3), (u + 4, v, 4)]), 2.2, INK)
    x, y = K["K"]
    wires += tubes(np.array([(x + 4, y, 4), (x + 3, y + 14, 5), (x * .74, y + 28, 7), (x * .35, -24, 8)]), 2.2, INK)
    kx, ky = K["K"]
    side = tubes(np.array([(kx - 4, ky, 4.6), (kx - 9, ky, 4.6), (kx - 14, ky, 6), (kx - 21, ky, 13)]), 1.6, VIOLET) + tubes(np.array([(kx + 4, ky, 4.6), (kx + 9, ky, 4.6), (kx + 13, ky, 6), (kx + 18, ky, 13)]), 1.6, INK)

    def terminal(im, d, x, y, w, hh):
        local, g = canvas(w, hh)
        xy = lambda a, b: (round(w / 2 + 15 * a), round(hh - 40 - 15 * b))
        c = p["stand"].section(plane_origin=[0, ky, 0], plane_normal=[0, 1, 0])
        for q in c.discrete:
            l = Polygon(q[:, [0, 2]]).intersection(Polygon([(kx - 25, 0), (kx + 25, 0), (kx + 25, 6), (kx - 25, 6)]))
            for l in getattr(l, "geoms", [l]):
                if not l.is_empty and hasattr(l, "exterior"):
                    g.polygon([xy(a - kx, b) for a, b in l.exterior.coords], fill=COL["スタンド"], outline=INK)
        g.rectangle([xy(-14.45, TOP), xy(14.45, TOP - 19.7)], fill="#8a93a0", outline=INK)
        text(g, xy(0, 23), "ボタン", 28, "white", True, "mm")
        for s, col in ((-1, VIOLET), (1, INK)):
            g.rectangle([xy(s * 4 - .5, TOP - 19.7), xy(s * 4 + .5, dc.TAB)], fill="#d9b13b", outline=INK)
            g.line([xy(s * 4.5, 5), xy(s * 9, 5), xy(s * 13, 6.5), xy(s * 17, 10), xy(s * 18, 16)], fill=col, width=14, joint="curve")
        g.line([xy(0, dc.POCKET), xy(0, dc.TAB - dc.WIRE_DROP)], fill=RED, width=4)
        text(g, xy(0, 6.4), "1.6 mm", 24, RED, True, "mm")
        text(g, (30, hh - 20), "スタンド", 22, TXT["スタンド"], True)
        im.paste(local, (x, y))
    panels("v2-step4", [
        ("ボタンを押し込む", "カバーの上から、カチッと止まるまで。4個とも", P("ボタンカバー") + move(keys, (0, 0, 40)), obl(38), 1.3,
         [("arrow", (K["D"][0] - 20, K["D"][1], 74), (K["D"][0] - 20, K["D"][1], 40)), ("tag", (K["K"][0] + 14, K["K"][1], TOP + 44), "ボタン", "#b35014", 20, -80)]),
        ("裏返すと左右が逆", "左からK・J・F・D。先にカバーの裏へ書いておく", under, obl(-24, 0, -330, 330), 1.35,
         [("mark", back((x, y, 6)), n, RED) for n, (x, y) in K.items()]),
        ("線をはんだ付けする", "紫は1本ずつ基板へ。黒は4個をつなぎ、Kから1本だけ戻す", under + over(wires), obl(-24, 0, -330, 330), 1.35,
         [("tag", back((K["F"][0] * .35, -30, 8)), "A19〜A22へ", TXT["ナット"], 60, -110), ("tag", back((K["K"][0] * .35, -24, 8)), "A23へ", INK, -70, -110)]),
        ("線は端子の横へ出す", "閉めた状態の断面。下に出すとスタンドに当たる", terminal),
    ])

    # 5 カバーを閉める
    panels("v2-step5", [
        ("USBを挿して留める", "Dの奥から左奥へ。スタンドの小さな台に結束バンド", inner + usb + tie, [(-12, -4, 350), (-12, -4, 0), (0, 1, 0)], 1.35,
         [("tag", (-40, 36, 12), "結束バンド", "#b35014", 60, -70), ("tag", (-44, Y, 15), "USBケーブル", INK, -40, 110)]),
        ("線を通す", "青は右の柱の間、紫は左右と手前。中央のナットから離す", inner + usb + tie + runs, top, 1.35,
         [("tag", (39, 4, 10), "センサーの線", BLUE, 50, -90), ("tag", (52, -49, 10), "ボタンの線", TXT["ナット"], 30, 130)]),
        ("カバーを下ろす", "線を挟まないように、まっすぐ。USBは左奥の切り欠きへ", inner + usb + tie + runs + move(cover, (0, 0, 58)), obl(34, 90, -440, 230), 1.18,
         [("arrow", (-98, -40, 82), (-98, -40, 40)), ("tag", (84, -62, 78), "ボタンカバー", T("ボタンカバー"), 10, 130)]),
        ("裏からM3 × 12を6本", "裏返して、外側の浅い穴へ。対角に少しずつ締める", over(based + cover + ring(dc.CASE, BLUE) + move(case, (0, 0, -40))), obl(0, 90, -400, 330), 1.2,
         [("line", back((x, y, -26)), back((x, y, 0)), BLUE) for x, y in dc.CASE] + [("tag", back((-60, -71.5, -40)), "M3 × 12  6本", BLUE, 20, -60)]),
    ])

    # 6 プラッターを固定する
    ang = math.radians(48.5)
    radial, normal = np.array([math.cos(ang), math.sin(ang), 0]), [-math.sin(ang), math.cos(ang), 0]

    def seat(im, d, x, y, w, hh):
        cx = 26.6
        local, g = canvas(w, hh)
        xy = lambda a, b: (round(360 + 15 * (a - cx)), round(110 + 15 * b))
        screw = tm.util.concatenate([m for m, _ in fix])
        for mesh, color in ((p["stand"], COL["スタンド"]), (p["platter_base"], COL["プラッター受け"]), (screw, RED)):
            c = mesh.section(plane_origin=np.zeros(3), plane_normal=normal)
            loops = sorted((Polygon(np.c_[q @ radial, q[:, 2]]) for q in c.discrete if len(q) > 3), key=lambda a: -a.area)
            loops = [l for l in loops if l.bounds[2] > 12]
            for j, loop in enumerate(loops):
                nested = sum(a.contains(loop.representative_point()) for a in loops[:j])
                g.polygon([xy(*q) for q in loop.exterior.coords], fill="white" if nested % 2 else color, outline=INK)
        g.rectangle([(xy(cx - 1.6, 0)[0], 0), xy(cx + 1.6, 11.4)], fill="#7c8794", outline=INK)
        for (a, b), s, col in [((cx + 1.6, -3), "プラスドライバー", INK), ((cx + 2.5, 12.7), "ねじの頭はここで止まる", RED),
                               ((cx + 4.6, 18.5), "スタンドの柱", T("スタンド")), ((cx + 2.6, 27.5), "プラッター受けの下穴", T("プラッター受け"))]:
            u, v = xy(a, b)
            g.line([(u, v), (525, v)], fill=col, width=2)
            g.ellipse((u - 5, v - 5, u + 5, v + 5), fill=col, outline="white")
            text(g, (535, v), s, 23, col, True)
        im.paste(local, (x, y))
    tops = [(dc.tube(3.6, 8, H - .1, H + .5).apply_translation([x, y, 0]), RED) for x, y in dc.FIX]
    panels("v2-step6", [
        ("組んだプラッターを下ろす", "リングが4本の柱の内側に入るまで、まっすぐ", P("スタンド") + cover + tops + move(unit, (0, 0, 62)), obl(38), 1.25,
         [("arrow", (-76, 0, 96), (-76, 0, 52)), ("tag", (17, 20, H + 1), "柱の穴 4か所", RED, 230, -20)]),
        ("裏返して、下穴を合わせる", "奥に下穴が見えなければ、細い棒を差して少し回す", over(P("スタンド") + cover + unit + ring(dc.FIX, RED)), [(0, -14, 260), (0, -4, 0), (0, 1, 0)], 1.9,
         [("tag", back((dc.FIX[1][0], dc.FIX[1][1], 0)), "後ろは間隔が狭い", INK, -40, -120), ("tag", back((dc.FIX[0][0], dc.FIX[0][1], 0)), "手前は広い", INK, -40, 130)]),
        ("M3 × 16を4本入れる", "中央寄りの深い穴。まず4本とも軽く入れる", over(P("スタンド") + cover + unit + ring(dc.FIX, RED) + move(fix, (0, 0, -62))), obl(6, 90, -400, 330), 1.3,
         [("line", back((x, y, -29)), back((x, y, -1)), RED) for x, y in dc.FIX] + [("tag", back((-26, -5.5, -48)), "M3 × 16  4本", RED, 90, -30)]),
        ("対角に少しずつ締める", "裏返した断面。頭が当たったら止める。締めすぎない", seat),
    ])

    # 7 溝プレート
    whole = P("スタンド") + cover + unit
    panels("v2-step7", [
        ("載せて確かめる", "溝のある面が上。外周が合い、反りがないこと", whole + move(P("溝プレート"), (0, 0, 40)), obl(32), 1.3,
         [("arrow", (-74, 0, 80), (-74, 0, 46)), ("tag", (56, -14, dc.HEIGHT + 39), "溝プレート", T("溝プレート"), 40, -60)]),
        ("薄く接着し、重しで乾かす", "接着剤は薄く均一に。はみ出しは拭き取る", whole + P("溝プレート") + [(box(-42, 42, -34, 34, dc.HEIGHT, dc.HEIGHT + 22), "#8fa3b8")], obl(24), 1.3,
         [("tag", (42, -10, dc.HEIGHT + 12), "平らな重し", STEEL, 90, -60)]),
    ])

    # M3の位置
    a, _ = render(over(P("スタンド") + ring(dc.FIX, RED) + ring(dc.CASE, BLUE) + fix + case), (830, 760), top, 1.28, parallel=True)
    im, d = canvas(1500, 850)
    im.paste(a, (0, 70))
    text(d, (415, 40), "裏から見たスタンド", 30, INK, True, "mm")
    for y0, c, n, where, use in [(250, RED, "M3 × 16  4本", "中央寄りの深い穴", "プラッター受けを留める。最後に締める"), (480, BLUE, "M3 × 12  6本", "外側の浅い穴", "ボタンカバーを留める。先に締める")]:
        d.ellipse((880, y0 - 22, 924, y0 + 22), outline=c, width=8)
        text(d, (950, y0), n, 34, c, True)
        text(d, (950, y0 + 48), where, 25, INK)
        text(d, (950, y0 + 86), use, 22, SUB)
    save(im, "v2-screws")


def ring_marks(dc):
    """プラッター受けの裏の下穴を示す印。"""
    return [(dc.tube(1.6, 2.7, dc.H - .3, dc.H + .1).apply_translation([x, y, 0]), RED) for x, y in dc.FIX]


if __name__ == "__main__":
    for n in sys.argv[1:] or FIGS:
        if n == 'v2':
            v2_inside()
            v2_section()
            v2_fix()
            v2_steps()
        elif n == 'v2-steps':
            v2_steps()
        else:
            FIGS[n]()
