"""図の文字の英訳。figures.py と wiring.py に --en を付けると使われる。

訳がない日本語が図に出るときは、KeyError で止まる。
"""
import re, sys

ON = "--en" in sys.argv
if ON:
    sys.argv.remove("--en")

EN = {
    # パーツ名（STL のファイル名と合わせる）
    "プラッター": "Platter", "溝プレート": "Grip plate", "プラッター受け": "Platter base", "リング": "Ring", "ナット": "Nut", "スタンド": "Stand",
    "ボタン台": "Button base", "ボタンカバー": "Button cover", "マイコン台": "MCU base", "ベアリング上": "Upper bearing", "ベアリング下": "Lower bearing",
    "磁石": "Magnet", "センサー基板": "Sensor board", "ボタン": "Buttons", "マイコン": "MCU", "中央柱": "Center posts", "爪": "Clips", "USBケーブル": "USB cable", "ケーブルホルダー": "Cable holder",
    # 上から見た図
    "奥から出る": "exits at the back", "30 mm × 4個": "30 mm × 4",
    # 分解図
    "プラッターの上に貼る滑り止め": "non-slip, glued on top", "手で回す円盤": "the disc you spin", "回らない円盤": "does not rotate", "ベアリング下を囲む輪": "around lower bearing",
    "軸の先に下から締める": "screws on from below", "爪でスタンドに付く": "clips onto the stand", "直径4×厚み2 mm": "Ø4 × 2 mm", "線をまとめる。4個": "keeps wires tidy, × 4", "全体を支える": "holds everything",
    "QANBA 30 mm × 4個": "QANBA 30 mm × 4", "ボタンをはめるふた": "holds the buttons", "スタンドにつなぐ底": "clips onto the stand", "ボタン側": "Button side", "プラッター側": "Platter side",
    "組み立てた状態": "Assembled", "色付きの名前：3Dプリントする10種類　　黒い名前：買う部品": "Colored names: the 10 kinds of printed parts    Black names: parts to buy",
    # 断面図
    "厚み1.2 mm": "1.2 mm thick", "軸20.1 mm。内輪と一緒に回る": "20.1 mm shaft, turns with the inner races", "回らない": "does not rotate", "プラッター受けの裏に接着": "glued under the platter base",
    "内輪だけを押す": "presses only the inner race", "プラッター受けの穴に入れる": "sits in the platter base hole", "プラッター受けの裏に当てる": "sits under the platter base",
    "センサーとの隙間 1 mm": "1 mm gap to the sensor", "チップが上": "chip side up",
    # 組み立て
    "最後に上から差し込む": "goes in last, from above", "穴のある面が上": "recessed side up", "下から締める": "screws on from below", "プラッター受けの穴へ、上から": "into the hole, from above",
    "プラッター受けの裏へ、下から": "against the underside", "プラッターの軸先のくぼみに接着": "glued into the end of the shaft",
    "黒いチップが上。四隅の穴をピンに通す": "black chip up, corner holes on the pins", "ここにプラッターのリングが入る": "the ring drops in here",
    "1. マイコンをはめる": "1. Snap in the Pico 2", "USB側を押さえの下へ斜めに入れ、反対側を押し下げる": "Tilt the USB end under the tabs, then press the other end down",
    "2. スタンドに引っ掛ける": "2. Clip onto the stand", "右の腕2本をまたぐように、上から。USBは奥向き": "From above, over the two right-hand arms. USB faces the back",
    "カチッと止まるまで押し込む": "push in until they click", "ボタン台のふちにかぶせる": "fits over the rim of the button base", "スタンドの輪に上から引っ掛ける": "hook over the stand from above",
    "組んだまま、まっすぐ下ろす": "lower the whole unit straight down", "裏のリングを中央柱に合わせる": "line up its ring with the center posts", "4本。この内側にリングが入る": "4 posts; the ring fits inside",
    "溝のある面が上": "grooved side up", "外周をそろえて貼る": "align the edges and glue",
    # ケーブルホルダー
    "1. スタンドの輪に付ける": "1. Clip onto the stand", "爪で上から挟む。ボタンの線に2個、USBケーブルに1個。残り1個は予備": "Push on from above: 2 for the button wires, 1 for the USB cable, 1 spare",
    "2. 線をはめる": "2. Snap the wires in", "細い線は1本ずつ、しなるふたの先を押し下げて入れる": "Thin wires: one at a time, past the springy lid", "USBケーブルは溝へ、カチッと入るまで押し込む": "USB cable: press it into the slot until it clicks",
    "ふた": "Lid", "細い線": "Thin wires",
    # 印刷する部品
    "16×13 mm × 4個": "16 × 13 mm, × 4",
    "外径46.4 mm（刻印あり）": "Ø46.4 mm (engraved)", "外径26 mm": "Ø26 mm", "直径148・厚み1.2 mm": "Ø148 × 1.2 mm", "直径160・高さ22.7 mm": "Ø160 × 22.7 mm high",
    "幅166 mm": "166 mm wide", "幅166・高さ31.5 mm": "166 mm wide, 31.5 mm high",
    # 買う部品
    "Raspberry Pi Pico 2 H\n（ピンヘッダー付き）× 1": "Raspberry Pi Pico 2 H\n(with pin headers) × 1", "QANBA Gravity KS\n30 mm はめ込み式 × 4": "QANBA Gravity KS\n30 mm snap-in × 4",
    "センサー基板と磁石": "Sensor + magnet", "AS5600（23 mm角・白）\n磁石 直径4×2 mm × 各1": "AS5600 (23 mm square, white) × 1\nMagnet Ø4 × 2 mm × 1", "ベアリング": "Bearings",
    "6804RS（20×32×7 mm）\n× 2": "6804RS (20 × 32 × 7 mm)\n× 2", "フィラメント": "Filament", "PLA 約300 g": "PLA, about 300 g", "線・接着剤など": "Wire, glue, etc.",
    "細い線、はんだ、熱収縮\nチューブ、接着剤": "Thin wire, solder,\nheat-shrink tubing, glue",
    # 配線図
    "つなぎ方（部品はどれも表から見た向き）": "Connections (all parts seen from the front)", "左から D F J K": "left to right",
    "黒は4個を1本でつなぐ。ボタンの端子2本は、どちらが紫・黒でもよい": "One black wire links all 4 buttons. Either button terminal can be purple or black.",
    "ボタン共通": "Buttons GND", "はんだ付けする面": "Soldering side", "マイコンを裏返した向き。左右が逆になる": "Pico 2 flipped over: left and right swap", "裏": "Back",
    "線の通り道": "Wire routing", "プラッターとプラッター受けを外して、上から見た図": "Top view with the platter and platter base removed", "センサー": "Sensor", "基板": "board",
    "センサーへ5本": "5 to the sensor", "長さ 約12 cm。余りは基板の下へ": "about 12 cm; slack goes under the board", "ボタンへ5本": "5 to the buttons", "長さ 約25 cm。余りはカバーの中へ": "about 25 cm; slack goes in the cover", "赤い3か所": "the 3 red spots",
    "・ボタンへの線は、スタンドの輪に沿ってケーブルホルダー2個で留める。": "• Run the button wires along the ring, held by two cable holders.",
    "・ナットはプラッターと一緒に回るので、線を近づけない。": "• The nut spins with the platter. Keep wires away from it.",
    "・ボタン台へは、正面の切り欠き（爪2つの間）から入れる。": "• Enter the button base through the front notch, between the clips.",
}
PATTERNS = [(r"プラッター 直径([\d.]+) mm", r"Platter Ø\1 mm"), (r"プラッターの上に貼る。直径([\d.]+) mm", r"glued onto the platter, Ø\1 mm"), (r"直径([\d.]+) mm", r"Ø\1 mm"),
            (r"高さは約(\d+) mm。USBケーブルは寸法に含まない", r"About \1 mm high. The USB cable is not included in the dimensions."),
            (r"プレート(\d)", r"Plate \1"), (r"約([\d,]+)円", r"¥\1"), (r"センサー (\w+)", r"Sensor \1"), (r"ボタン (\w)", r"Button \1")]


def tr(s):
    if not ON or not re.search(r"[ぁ-ヿ㐀-鿿（）：]", s):
        return s
    for p, r in PATTERNS:
        if re.fullmatch(p, s):
            return re.sub(p, r, s)
    return EN[s]
