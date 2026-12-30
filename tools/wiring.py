#!/usr/bin/env python3
"""配線図 docs/images/wiring*.png を生成する。usage: python3 tools/wiring.py [--en]

--en を付けると、英語の図を docs/images/en/ に作る。
つなぐ先は firmware/code.py のピン設定と照合する。
"""
import math, pathlib, re, subprocess, sys, tempfile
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


def save_diagram(s, name, x, y, w, h):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{x} {y} {w} {h}" font-family="Hiragino Sans"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff"/>{s}</svg>'
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "w.html"
        p.write_text(f'<!doctype html><meta charset="utf-8"><body style="margin:0">{svg}')
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1.5", f"--window-size={w},{h}",
                        f"--screenshot={IMG / name}.png", p.as_uri()], check=True, capture_output=True)
    print((IMG / f"{name}.png").relative_to(ROOT))


# A04 のピンから試作基板の座標を求める。上下に裏返しても番号は左から増える。
def breakout(pin):
    assert 1 <= pin <= 40
    return ("A", pin + 10) if pin <= 20 else ("J", 51 - pin)


def pad_xy(col, number, back=False):
    # 2.54 mm を26単位で描く。中央の E と F の間は3ピッチ。
    dy = (5.5,4.5,3.5,2.5,1.5,-1.5,-2.5,-3.5,-4.5,-5.5)["ABCDEFGHIJ".index(col)]
    return 540 + 26*(number-15.5), 370 + (-26 if back else 26)*dy


def pad_name(pin):
    col, number = breakout(pin)
    return f"{col}{number}"


NETS = {pin: (name, COLOR[name]) for name, pin in SENSOR.items()}
NETS.update({pin: (name, PURPLE) for name, pin in BUTTON.items()})
NETS[COMMON] = ("GND", BLACK)
SIGNAL = {pin: f"GP{gp}" for gp,pin in GP.items()}
SIGNAL.update({pin: "GND" for pin in GND_PINS})
SIGNAL[V33] = "3V3"
assert len(NETS) == 10
assert [pad_name(p) for p in NETS] == [
    "A13", "A16", "A17", "A18", "J15", "A19", "A20", "A21", "A22", "A23"]
# ラベルを読みやすい間隔に広げる。左側4本はセンサー、右側5本はボタン。
TAG_X = dict(zip([p for p in NETS if p <= 20], [338,404,470,536,602,693,784,875,983]))


def pcb(back):
    body, gold, green = "#202a36", "#d9bf7b", "#136747"
    s = '<rect x="85" y="103" width="910" height="534" rx="59" fill="#202a36"/>'
    for x in (137,943):
        for y in (188,552):
            s += dot(x,y,11,"white")
    for x in (163,917):
        s += dot(x,370,16.4,"white")
    for x in (111,969):
        for y in (357,383):
            s += dot(x,y,6,gold) + dot(x,y,3,body)
    for i in range(1,31):
        x = pad_xy("A",i)[0]
        for y in (130,156,584,610):
            s += dot(x,y,6,"#8a8b80") + dot(x,y,3,body)
        if back:
            # 同番号の5穴をつなぐ既設パターン。追加の線やはんだではない。
            for col in "AF":
                _, y = pad_xy(col,i,back)
                s += f'<rect x="{x-9}" y="{y-9}" width="18" height="122" rx="9" fill="#3d4650"/>'
    for col in "ABCDEFGHIJ":
        _,y = pad_xy(col,1,back)
        for x in (135,945):
            s += t(x,y+6,col,17,"white","middle",700)
        for i in range(1,31):
            x,_ = pad_xy(col,i)
            s += dot(x,y,6.4,gold) + dot(x,y,3.5,body)
    if back:
        s += t(540,378,"裏面  /  USBは左のまま",23,"white","middle",700)
    else:
        s += f'<rect x="409" y="262" width="522" height="216" rx="12" fill="{green}"/>'
        s += '<rect x="396" y="329" width="70" height="82" rx="5" fill="#d3dbe1"/>'
        s += '<rect x="397" y="338" width="11" height="64" rx="3" fill="#5a6777"/>'
        s += '<rect x="620" y="332" width="76" height="76" rx="6" fill="#152e2b"/>'
        s += '<rect x="871" y="337" width="44" height="66" rx="4" fill="#e0e4d5"/>'
        s += t(275,379,"← USB",27,"white","middle",700)
        s += t(782,379,"Pico 2 H",25,"white","middle",700)
    for pin in range(1,41):
        col, number = breakout(pin)
        x,y = pad_xy("C" if col == "A" else "H",number,back)
        if pin in NETS:
            _,py = pad_xy(col,number,back)
            s += f'<path d="M{x} {y}V{py}" stroke="#92edd0" stroke-width="6"/>'
        s += f'<rect x="{x-12}" y="{y-11}" width="24" height="22" rx="4" fill="#{"aaf5da" if pin in NETS else "dbe7df"}"/>'
        s += t(x,y+5,str(pin),14,INK,"middle",700)
    return s


def row_numbers():
    # 線の下でも番号を読めるようにする。
    s = ""
    for i in range(1,31):
        x = pad_xy("A",i)[0]
        for y in (188,552):
            s += f'<rect x="{x-12}" y="{y-11}" width="24" height="22" rx="3" fill="#202a36"/>'
            s += t(x,y+6,str(i),15,"white","middle",700)
    return s


def contact(x,y,color):
    return dot(x,y,10,color,'stroke="white" stroke-width="2.6"') + dot(x,y,3,"white")


def tag(x,y,pin):
    color = NETS[pin][1]
    if color == YELLOW:
        color = "#925f00"
    return (f'<rect x="{x-30}" y="{y-17}" width="60" height="34" rx="7" fill="white" stroke="{color}" stroke-width="2.5"/>'
            + t(x,y+7,pad_name(pin),20,color,"middle",700))


def v2_connections():
    """表の10穴から各端子までの結線。線の長さ・引き回しは別図。"""
    s = t(36,42,"配線する面　USBを左、A列を手前に",27,w=700)
    s += t(1040,41,"djc4omm v2    A04     ·     ElectroCookie 30",19,SUB,"end",700)
    s += pcb(False)
    # AS5600 はチップ面。v1 の実物と同じ、左3穴・右4穴の基板。
    s += '<rect x="77" y="775" width="225" height="203" rx="18" fill="#f4f7fb" stroke="#8996a9" stroke-width="2"/>'
    s += t(188,753,"AS5600",24,a="middle",w=700)
    s += '<rect x="170" y="855" width="42" height="42" rx="3" fill="#303b48"/>'
    sp = {"VCC":(101,834),"OUT":(101,879),"GND":(101,924),
          "DIR":(278,812),"SCL":(278,855),"SDA":(278,898),"GPO":(278,941)}
    for k,(x,y) in sp.items():
        left = x < 180
        s += t(x+(15 if left else -15),y+7,k,19,INK if k in SENSOR else "#838d9b","start" if left else "end",700)
        if k not in SENSOR:
            s += dot(x,y,7,"white",'stroke="#9da7b5" stroke-width="3"')
    for key,pin in BUTTON.items():
        x = TAG_X[pin]
        s += dot(x,872,42,"#fff1df",'stroke="#db8c3e" stroke-width="3"')
        s += t(x,884,key,32,"#873e0a","middle",700)
    # SCL と SDA の交差は白い縁で分ける。GND は各ボタンの端子で渡す。
    for pin in [V33,SENSOR["DIR"],SENSOR["SCL"],SENSOR["SDA"],SENSOR["GND"],*BUTTON.values(),COMMON]:
        key,color = NETS[pin]
        x,y = pad_xy(*breakout(pin))
        line = [(x,y)]
        if pin == V33:
            line += [(x,76),(42,76),(42,834),sp[key]]
            tx,ty = 320,76
        else:
            tx,ty = TAG_X[pin],696
            line += [(x,573),(tx,666),(tx,721)]
            if pin == COMMON:
                line += [(tx,976),(TAG_X[BUTTON["D"]],976)]
            elif pin in BUTTON.values():
                line += [(tx,821)]
            elif key == "GND":
                line += [(tx,1002),(64,1002),(64,924),sp[key]]
            else:
                line += [(tx,sp[key][1]),sp[key]]
        net = wire(line,color,6) + contact(x,y,color) + tag(tx,ty,pin)
        if pin != V33:
            net += f'<rect x="{tx-29}" y="740" width="58" height="29" fill="white"/>'
            net += t(tx,761,SIGNAL[pin],18,"#925f00" if color==YELLOW else color,"middle",700)
        else:
            net += '<rect x="200" y="59" width="93" height="33" fill="white"/>'
            net += t(247,83,SIGNAL[pin],20,RED,"middle",700)
        if pin == COMMON:
            cols = [TAG_X[p] for p in BUTTON.values()]
            for bx in cols:
                net += wire([(bx,923),(bx,976)],BLACK,6) + dot(bx,976,6,BLACK) + contact(bx,923,BLACK)
            net += t(785,1011,"共通の黒線を K から A23 へ",19,INK,"middle",700)
        else:
            net += contact(*line[-1],color)
        s += f'<g data-pad="{pad_name(pin)}">{net}</g>'
    s += row_numbers()
    s += t(40,1057,"OUT・GPO は空ける。線の交差はつながない。ボタンの端子はどちらを黒にしてもよい。",19,SUB)
    return s


def v2_solder():
    """USBを左に保ち、長辺を軸に裏返した図。"""
    s = pcb(True)
    for pin,(name,color) in NETS.items():
        x,y = pad_xy(*breakout(pin),back=True)
        if pin == V33:
            tx,ty = x,688
            path = [(x,y),(x,ty)]
            s += t(x+53,696,"VCC    ·    3V3    ·    Pico 36",20,RED,w=700)
        else:
            tx,ty = 242+list(TAG_X).index(pin)*84,66
            path = [(x,y),(x,167),(tx,98),(tx,ty)]
            label = {COMMON: "ボタン GND", SENSOR["GND"]: "AS GND"}.get(pin,name)
            s += t(tx,31,label,18 if name=="GND" else 21,INK,"middle",700)
        s += f'<g data-pad="{pad_name(pin)}">' + wire(path,color,4) + contact(x,y,color) + tag(tx,ty,pin) + '</g>'
    s += row_numbers()
    s += t(42,694,"Pico 2 H    /    C11–30    ·    H11–30",21,w=700)
    s += t(42,751,"USBを左にして上下に裏返す。A列が上、J列が下。四角の数字はPicoの物理ピン番号。",19,w=700)
    s += t(42,790,"丸は線の10か所、四角はピンの40か所。薄緑は基板内の接続。はんだで穴同士をつながない。",19,SUB)
    return s


def v2_solder_detail():
    """裏面の11〜23番。はんだを付ける穴だけを強調し、引き出し線は省く。"""
    s = t(42,48,"裏面の拡大　11〜23番",27,w=700)
    s += t(1038,47,"色付きの丸は線、四角はPicoのピン、金色の穴は空ける",18,SUB,"end")
    s += '<rect x="40" y="114" width="1000" height="470" rx="18" fill="#202a36"/>'
    places = {breakout(pin): pin for pin in NETS}
    for col in "ABCDEFGHIJ":
        # 表と同じくUSBは左。裏ではAが上になる。E–F間は3ピッチ。
        y = 172 + (pad_xy(col,11,True)[1]-pad_xy("A",11,True)[1])*32/26
        s += t(77,y+7,col,21,"white","middle",700)
        for i in range(11,24):
            x = 132+68*(i-11)
            if col in "AJ":
                s += t(x,y+(-27 if col=="A" else 42),str(i),21,"white","middle",700)
            if col in "CH":
                pin = i-10 if col=="C" else 51-i
                assert breakout(pin) == ("A" if col=="C" else "J",i)
                s += f'<rect x="{x-20}" y="{y-14}" width="40" height="28" rx="5" fill="#aaf5da"/>'
                s += t(x,y+7,str(pin),19,INK,"middle",700)
            elif (col,i) in places:
                pin = places[col,i]
                name,color = NETS[pin]
                s += contact(x,y,color)
                if col=="A":
                    s += t(x,96,name,21,"#925f00" if color==YELLOW else color,"middle",700)
                else:
                    s += t(x,616,"J15   ·   VCC   ·   3V3",21,color,"middle",700)
            else:
                s += dot(x,y,7,"none",'stroke="#d9bf7b" stroke-width="3"')
    s += t(540,356,"← USB     /     A14・A15 は空ける",21,"white","middle",700)
    return s


def v2_board():
    # 左がUSB。A–Eは手前、F–Jは奥。座標は添付の30行基板に合わせる。
    s = t(40,47,"基板の表。USBは左",24,w=700) + t(856,47,"使用する穴",24,w=700)
    s += '<rect x="39" y="78" width="770" height="451" rx="52" fill="#252c35"/>'
    cols = {c:304-22*i for c,i in zip("ABCDEFGHIJ",(-5.5,-4.5,-3.5,-2.5,-1.5,1.5,2.5,3.5,4.5,5.5))}
    row = lambda i: 424+(i-15.5)*22
    for x in (83,765):
        for y in (150,458):
            s += dot(x,y,9.5,"#fff")
    for x in (105,743):
        s += dot(x,304,14,"#fff")
    for x in (61,787):
        for y in (293,315):
            s += dot(x,y,5.5,"#c8b780")
    for c,y in cols.items():
        s += t(82,y+5,c,14,"#fff","middle",700)
        if c in "CH":
            s += f'<rect x="{row(11)-10}" y="{y-10}" width="438" height="20" rx="5" fill="#96dfc9"/>'
        for i in range(1,31):
            if c in "CH" and i>=11:
                s += t(row(i),y+4,str(51-i if c=="H" else i-10),12,INK,"middle",700)
            else:
                s += dot(row(i),y,5.7,"#c8b780")
    for i in range(1,31):
        x = row(i)
        for y in (101,123,485,507):
            s += dot(x,y,5.4,"#a09b87")
        for y in (157,461):
            s += t(x,y,str(i),12,"white","middle",700 if i in (11,30) else 400)
    s += t(273,312,"← USB",22,"#fff","middle",700)
    s += t(536,312,"Pico 2 H",23,"#fff","middle",700)
    for x, label in [(856,"PCB"),(964,"Pico 2 H"),(1080,"I/O")]:
        s += t(x,95,label,17,SUB,w=700)
    entries = [(f"AS5600   {k}",pin,COLOR[k]) for k,pin in SENSOR.items()]
    entries += [(f"Key   {k}",pin,PURPLE) for k,pin in BUTTON.items()] + [("D F J K   GND",COMMON,BLACK)]
    for j,(label,pin,color) in enumerate(entries):
        c,i = breakout(pin)
        s += dot(row(i),cols[c],8.3,color,'stroke="white" stroke-width="2.5"')
        y = 134+j*41+(14 if j>=5 else 0)
        s += dot(865,y-7,7,color) + t(881,y,c+str(i),20,w=700)
        s += t(968,y,str(pin),20) + t(1080,y,label,20,w=700)
    s += t(40,576,"ピンを直付け",20,w=700) + t(252,576,"C11–30  /  H11–30   ·   2.54 mm",19)
    s += t(856,576,"左端のピン",18,w=700) + t(973,576,"C11 = 1   /   H11 = 40",18)
    s += t(40,620,"1〜10はプラグ用に空ける。電源レールとジャンパーは使わない",19,SUB)
    s += t(40,654,"基板の表で A〜E、F〜J が行ごとに導通することを確認",19,SUB)
    save_diagram(s,"v2-wiring",0,0,1280,690)


if "v2" in sys.argv:
    v2_board()
    save_diagram(v2_connections(),"v2-connections",0,0,1080,1086)
    detail = '<g transform="translate(0 820)">' + v2_solder_detail() + '</g>'
    save_diagram(v2_solder()+detail,"v2-solder",0,0,1080,1460)
    sys.exit(0)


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
    save_diagram(s, name, x, y, w, h)
