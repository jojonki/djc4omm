#!/usr/bin/env python3
"""配線図 docs/images/wiring*.png を生成する。usage: python3 tools/wiring.py [--en]

--en を付けると、英語の図を docs/images/en/ に作る。
つなぐ先は firmware/code.py のピン設定と照合する。
"""
import math, pathlib, re, subprocess, tempfile
import en
ROOT = pathlib.Path(__file__).resolve().parents[1]
IMG = ROOT / ("docs/images/en" if en.ON else "docs/images")
IMG.mkdir(exist_ok=True)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
INK, SUB = "#20242b", "#59637a"
RED, BLACK, BLUE, YELLOW, PURPLE = "#d23b3b", "#30343c", "#2c78d4", "#c98a00", "#7d4fd1"
# Pico 2 の物理ピン。GP0〜15 と GND、3V3
GP = {4: 6, 5: 7, 6: 9, 7: 10, 8: 11, 9: 12}
GND_PINS, V33 = {3, 8, 13, 18, 23, 28, 33, 38}, 36
SENSOR = {"DIR": 3, "SDA": 6, "SCL": 7, "GND": 8, "VCC": 36}
BUTTON = {"D": 9, "F": 10, "J": 11, "K": 12}
COMMON = 13
code = (ROOT / "firmware/code.py").read_text()
keys = re.findall(r"Keycode\.(\w)\b", re.search(r"^KEYS = .*", code, re.M)[0])
pins = [int(n) for n in re.findall(r"GP(\d+)", re.search(r"^KEY_PINS = .*", code, re.M)[0])]
sda, scl = (int(n) for n in re.findall(r"GP(\d+)", re.search(r"^SDA, SCL = .*", code, re.M)[0]))
assert BUTTON == {k: GP[p] for k, p in zip(keys, pins)}, (keys, pins)
assert SENSOR["SDA"] == GP[sda] and SENSOR["SCL"] == GP[scl] and SENSOR["VCC"] == V33
assert {SENSOR["DIR"], SENSOR["GND"], COMMON} <= GND_PINS
print("プログラムのピン設定と一致")
COLOR = {"VCC": RED, "GND": BLACK, "DIR": BLACK, "SDA": BLUE, "SCL": YELLOW}


def t(x, y, s, z=20, c=INK, a="start", w=400):
    return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{z}" fill="{c}" text-anchor="{a}" font-weight="{w}">{en.tr(s)}</text>'


def wire(pts, c, w=5):
    d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    a = 'fill="none" stroke-linejoin="round" stroke-linecap="round"'
    return f'<path d="{d}" stroke="#fff" stroke-width="{w + 5}" {a}/><path d="{d}" stroke="{c}" stroke-width="{w}" {a}/>'


def dot(x, y, r, c, e=""):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}" {e}/>'


# ---- 2. つなぎ方 ----
s = t(960, 50, "つなぎ方（部品はどれも表から見た向き）", 28, w=700)
PX0, PX1, Y0 = 1650, 1860, 200
pin = lambda n: (PX0, Y0 + 40 * (n - 1)) if n <= 20 else (PX1, Y0 + 40 * (40 - n))
s += f'<rect x="{PX0 - 22}" y="{Y0 - 32}" width="{PX1 - PX0 + 44}" height="824" rx="12" fill="#1d7a4c"/><rect x="1715" y="{Y0 - 52}" width="80" height="62" fill="#c9d2d8"/>'
s += t(1755, Y0 - 16, "USB", 18, a="middle", w=700) + t(1755, 790, "マイコン", 26, "#fff", "middle", 700) + t(1755, 818, "Pico 2", 18, "#fff", "middle")
SX0, SX1, SY = 1090, 1340, 190
s += f'<rect x="{SX0 - 20}" y="{SY - 30}" width="{SX1 - SX0 + 40}" height="250" rx="12" fill="#f7f9fc" stroke="{INK}" stroke-width="2"/>' + t(1215, SY + 200, "センサー基板", 24, a="middle", w=700)
sp = {"DIR": (SX1, SY + 10), "SCL": (SX1, SY + 60), "SDA": (SX1, SY + 110), "GPO": (SX1, SY + 160), "VCC": (SX0, SY + 35), "OUT": (SX0, SY + 85), "GND": (SX0, SY + 135)}
P = {k: pin(v) for k, v in SENSOR.items()}
s += wire([sp["DIR"], (1580, sp["DIR"][1]), (1580, P["DIR"][1]), P["DIR"]], BLACK)
s += wire([sp["SDA"], (1430, sp["SDA"][1]), (1430, P["SDA"][1]), P["SDA"]], BLUE)
s += wire([sp["SCL"], (1500, sp["SCL"][1]), (1500, P["SCL"][1]), P["SCL"]], YELLOW)
s += wire([sp["GND"], (1040, sp["GND"][1]), (1040, P["GND"][1]), P["GND"]], BLACK)
s += wire([sp["VCC"], (1040, sp["VCC"][1]), (1040, 105), (1925, 105), (1925, P["VCC"][1]), P["VCC"]], RED)
bx = {k: 1110 + 150 * i for i, k in enumerate("DFJK")}
BY = 960
for k, n in BUTTON.items():
    s += wire([pin(n), (bx[k], pin(n)[1]), (bx[k], BY - 40)], PURPLE)
cy = pin(COMMON)[1]
s += wire([pin(COMMON), (1616, cy), (1616, 1075), (bx["D"], 1075)], BLACK)
for k, x in bx.items():
    s += wire([(x, BY + 40), (x, 1075)], BLACK) + dot(x, 1075, 7, BLACK)
    s += dot(x, BY, 47, "#f08a45", f'stroke="#fff" stroke-width="4"') + t(x, BY + 12, k, 34, "#fff", "middle", 700)
s += t(bx["D"] - 70, BY - 62, "ボタン", 22, a="end", w=700) + t(bx["D"] - 70, BY - 36, "左から D F J K", 16, SUB, "end")
s += t(1040, 1115, "黒は4個を1本でつなぐ。ボタンの端子2本は、どちらが紫・黒でもよい", 18, SUB)
used = {**{v: (k, COLOR[k]) for k, v in SENSOR.items()}, **{v: (k, PURPLE) for k, v in BUTTON.items()}, COMMON: ("ボタン共通", BLACK)}
for n in range(1, 41):
    x, y = pin(n)
    s += dot(x, y, 10 if n in used else 6, "#ffd75e" if n in used else "#9fc7b1")
    if n in used:
        s += t(x + (18 if n <= 20 else -18), y + 6, str(n), 18, "#fff", "start" if n <= 20 else "end", 700)
for k, (x, y) in sp.items():
    s += dot(x, y, 9, "#ffd75e" if k in SENSOR else "#c9d0da", f'stroke="{INK}"') + t(x + (-16 if x == SX1 else 16), y + 6, k, 18, INK if k in SENSOR else "#9aa3b0", "end" if x == SX1 else "start", 700)
# ---- 3. 裏から見た図 ----
s += t(2010, 50, "はんだ付けする面", 28, w=700) + t(2010, 82, "マイコンを裏返した向き。左右が逆になる", 17, SUB)
UX0, UX1, UY, D = 2115, 2235, 175, 36
s += f'<rect x="{UX0 - 20}" y="{UY - 28}" width="{UX1 - UX0 + 40}" height="{19 * D + 56}" rx="10" fill="#14613b"/><rect x="2145" y="{UY - 44}" width="60" height="30" fill="#c9d2d8"/>' + t(2175, UY - 22, "USB", 16, a="middle", w=700)
s += t(2175, UY + 560, "裏", 40, "#fff", "middle", 700)
for n in range(1, 41):
    x, y = (UX1, UY + D * (n - 1)) if n <= 20 else (UX0, UY + D * (40 - n))
    s += dot(x, y, 9 if n in used else 5, used[n][1] if n in used else "#7fae94", 'stroke="#fff" stroke-width="2"' if n in used else "")
    if n in used:
        name, c = used[n]
        name = {"GND": "センサー GND", "DIR": "センサー DIR", "SDA": "センサー SDA", "SCL": "センサー SCL", "VCC": "VCC"}.get(name, name if n == COMMON else f"ボタン {name}")
        name = en.tr(name)
        s += t(x + 32, y + 7, f"{n}　{name}", 19, c, "start", 700) if n <= 20 else t(x - 32, y + 7, f"{name}　{n}", 19, c, "end", 700)
# ---- 1. 線の通り道 ----
K, CX, CY = 4.3, 440, 480
X, Y = lambda x: CX + K * x, lambda y: CY - K * y
pol = lambda r, a: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
xy = lambda pts: [(X(x), Y(y)) for x, y in pts]
s += t(40, 50, "線の通り道", 28, w=700) + t(40, 82, "プラッターとプラッター受けを外して、上から見た図", 17, SUB)
step = 2 * math.degrees(math.asin(21 / 110))
arc = lambda r, a0, a1: [pol(r, a0 + (a1 - a0) * i / 24) for i in range(25)]
band = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in xy(arc(110, -90 - 1.5 * step, -90 + 1.5 * step)))
s += f'<path d="{band}" fill="none" stroke="#45b89d" stroke-width="{46 * K}" stroke-linecap="round"/><path d="{band}" fill="none" stroke="#eef6f3" stroke-width="{41 * K}" stroke-linecap="round"/>'
s += dot(CX, CY, 74 * K, "none", f'stroke="#b7bfca" stroke-width="{12 * K}"') + dot(CX, CY, 34 * K, "#b7bfca")
for i in range(6):
    s += f'<path d="M{" L".join(f"{x:.1f} {y:.1f}" for x, y in xy([pol(30, 30 + 60 * i), pol(70, 30 + 60 * i)]))}" stroke="#b7bfca" stroke-width="{12 * K}"/>'
for i in range(6):
    s += dot(*xy([pol(73, 30 + 60 * i)])[0], 6.5 * K, "#7c8796")
for i in range(4):
    a, b = arc(23.25, 34 + 90 * i, 56 + 90 * i), arc(29.25, 56 + 90 * i, 34 + 90 * i)
    s += f'<path d="M{" L".join(f"{x:.1f} {y:.1f}" for x, y in xy(a + b))}Z" fill="#7c8796"/>'
poly = lambda pts, c: f'<path d="M{" L".join(f"{x:.1f} {y:.1f}" for x, y in xy(pts))}Z" fill="{c}"/>'
turn = lambda a, pts: [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in pts]
rect = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
for a in (-math.pi / 6, math.pi / 6):
    s += poly(turn(a, rect(45, 64, -8.45, 8.45)), "#f0b429")
s += poly(rect(36.7, 61.3, -26.9, 26.9), "#f0b429") + poly(rect(38.5, 59.5, -25.4, 25.6), "#1d7a4c") + poly(rect(45, 53, 20, 26.9), "#c9d2d8")
hold = lambda a: poly(turn(math.radians(a), rect(66, 82, -3, 3)), "#e2574c")
HOLD = (-40, -54, 74)      # ケーブルホルダーの角度。tools/build.py と同じ
s += "".join(hold(a) for a in HOLD)
usb = [(49, 27), (49, 52)]
p3, h3 = pol(78.6, 74), (-math.sin(math.radians(74)), math.cos(math.radians(74)))
c = [usb[1], (49, 68), (p3[0] - 16 * h3[0], p3[1] - 16 * h3[1]), p3]
usb += [tuple(sum(k * q[i] for k, q in zip(((1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3), c)) for i in (0, 1)) for u in [n / 16 for n in range(1, 17)]]
usb += [(p3[0] + 34 * h3[0], p3[1] + 34 * h3[1])]
s += wire(xy(usb), INK, 15) + poly(rect(43.5, 54.5, 27.5, 45), INK)
s += f'<rect x="{X(-11.6)}" y="{Y(11.6)}" width="{23.2 * K}" height="{23.2 * K}" rx="6" fill="#fff" stroke="{INK}" stroke-width="2"/>'
btn = {k: pol(110, -90 + (i - 1.5) * step) for i, k in enumerate("DFJK")}
s += "".join(dot(X(x), Y(y), 15 * K, "#f08a45") + t(X(x), Y(y) + 12, k, 34, "#fff", "middle", 700) for k, (x, y) in btn.items())
s += wire(xy([(38, -8), (30, -7), (22, -3), (11, 0)]), BLUE, 9)
run = [(57, -26), (58, -35)] + arc(71, -38, -76) + [pol(80, -81), pol(93, -84)]
s += wire(xy(run), PURPLE, 9)
s += wire(xy(arc(93, -90 - 1.42 * step, -90 + 1.42 * step)), PURPLE, 6)
length = sum(math.dist(p, q) for p, q in zip(run, run[1:]))
far = length + math.radians(1.42 * step + 5) * 93 + 17
assert far < 230, far
print("一番遠いボタンまで", round(far), "mm")
s += t(CX, CY + 8, "センサー", 20, a="middle", w=700) + t(CX, CY + 32, "基板", 20, a="middle", w=700)
s += t(X(-47), Y(46), "センサーへ5本", 21, BLUE, "start", 700) + t(X(-47), Y(46) + 25, "長さ 約12 cm。余りは基板の下へ", 18, SUB)
s += t(X(-52), Y(-44), "ボタンへ5本", 21, PURPLE, "start", 700) + t(X(-52), Y(-44) + 25, "長さ 約25 cm。余りはカバーの中へ", 18, SUB)
s += t(X(71), Y(80), "ケーブルホルダー", 21, "#b5342a", "middle", 700) + t(X(71), Y(80) + 25, "赤い3か所", 18, SUB, "middle")
notes = ["・ボタンへの線は、スタンドの輪に沿ってケーブルホルダー2個で留める。", "・ナットはプラッターと一緒に回るので、線を近づけない。", "・ボタン台へは、正面の切り欠き（爪2つの間）から入れる。"]
s += "".join(t(60, 1090 + 32 * i, n, 20) for i, n in enumerate(notes))
for name, x, y, w, h in (("wiring", 910, 5, 1050, 1130), ("wiring-solder", 1970, 5, 510, 900), ("wiring-route", 20, 5, 830, 1165)):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{x} {y} {w} {h}" font-family="Hiragino Sans"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff"/>{s}</svg>'
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "w.html"
        p.write_text(f'<!doctype html><meta charset="utf-8"><body style="margin:0">{svg}')
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1.5", f"--window-size={w},{h}",
                        f"--screenshot={IMG / name}.png", p.as_uri()], check=True, capture_output=True)
    print((IMG / f"{name}.png").relative_to(ROOT))
