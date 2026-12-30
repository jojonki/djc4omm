"""図の文字の英訳。figures.py と wiring.py に --en を付けると使われる。

訳がない日本語が図に出るときは、KeyError で止まる。
"""
import re, sys

ON = "--en" in sys.argv
if ON:
    sys.argv.remove("--en")

EN = {
    # v2
    "カバーを外した状態": "Under the cover",
    "基板の重ね方": "Board stack",
    "ピンを直付け": "Solder directly",
    "40ピンを直付け": "Solder all 40 pins",
    "ボタンの配線": "Button wires",
    "センサーの配線": "Sensor wires",
    "回転軸": "Platter shaft",
    "ボタン端子": "Button terminals",
    "カバーとの隙間": "Gap above the cover",
    "端子から底板まで": "Terminal to floor",
    "ピン先から床まで": "Pin tip to floor",
    "上面": "Top",
    "押す面": "Face",
    "基板裏": "Underside",
    "配線を含めて残る隙間": "Gap below wiring",
    "センサー下は 6 mm のまま": "Still 6 mm below sensor",
    "ピンは切らない": "Leave the pins uncut",
    "裏から見たスタンド": "Stand from below",
    "赤の4か所を M3 × 16 で留める": "Fit M3 × 16 at the four red marks",
    "ねじの断面": "Section through a screw",
    "スタンドの下から締める": "Tighten from under the stand",
    "センサー基板の爪": "Sensor board clip",
    "穴を通るときだけ内側にしなる": "Flexes inward to pass the hole",
    "穴 3.5〜3.6 mm": "Holes 3.5–3.6 mm",
    "試作基板": "Prototype PCB",
    # v2 の組み立て
    "買う部品": "Parts to buy", "印刷する部品": "Printed parts",
    "M2のねじ 4本": "M2 screws × 4", "M3 × 12  6本": "M3 × 12, six", "M3 × 16  4本": "M3 × 16, four",
    "磁石を軸の先に接着": "Glue the magnet to the shaft", "プラッターを裏返して置く。くぼみに接着し、乾かす": "Platter upside down. Glue it into the recess and let it dry.",
    "プラッター受けの向き": "Which way up: platter base", "出っ張った輪（赤）がある面が上。平らな面は下": "The side with the raised ring (red) faces up, flat side down.",
    "正": "OK", "誤": "NO", "この輪が上": "This ring faces up", "上下が逆": "Upside down",
    "ベアリング上を入れる": "Insert the upper bearing", "出っ張った輪の穴へ、上から奥まで": "Into the raised ring, all the way down",
    "裏返して、下側を付ける": "Turn over, fit the lower side", "ベアリング下を当て、リングで囲む。接着はリングだけ": "Lower bearing, then the ring around it. Glue only the ring.",
    "下穴に接着剤を入れない": "Keep glue out of the holes",
    "プラッターを差し込む": "Insert the platter", "表に戻し、軸を2個のベアリングに通す": "Right side up, shaft through both bearings",
    "ナットを締める": "Tighten the nut", "裏から。ガタが消えたら止める。端を揺すって確かめる": "From below. Stop when the play is gone. Rock the edge to check.",
    "マイコン台の向き": "Which way round: MCU base", "切り欠きを右に。赤い突起4か所を台の内側へ": "Notches on the right, red tabs inside the frame",
    "切り欠き 2か所": "Two notches", "突起": "Tab",
    "基板を仮置きする": "Test-fit the PCB", "USBは左。4本の柱に平らに載り、ぐらつかないこと": "USB on the left. It must sit flat on all four posts.", "柱に載る": "Sits on the posts",
    "マイコン台を接着する": "Glue the MCU base", "基板をいったん外し、橙の所に接着剤を付けて乾かす": "Take the PCB off. Glue along the orange lines, let it dry.", "接着剤": "Glue",
    "基板をねじで留める": "Screw down the PCB", "上からM2 × 5を4本。M2 × 6でも代用できる": "Four M2 × 5 from above. M2 × 6 also works.",
    "線を裏で横に並べる": "Lay the wires flat underneath", "裏から見た図。重ねない。はんだと線の先は2.5 mm以内": "Seen from below. No crossing. Solder and ends within 2.5 mm.", "線 5本": "Five wires",
    "チップを上にして合わせる": "Line up, chip side up", "四隅の穴を、4本の爪の真上へ": "Corner holes right above the four clips", "黒いチップ": "Black chip", "爪 4本": "Four clips",
    "ふちを押してはめる": "Press the edges down", "対角に少しずつ。4本とも爪が穴の上で開くまで": "Alternate diagonally until all four clips open above the board", "押す前": "Before", "はまった状態": "Snapped in",
    "線を右の柱の間へ": "Wires between the right posts", "基板の外で束ね、試作基板の上へ回す": "Bundle past the board, then over the prototype PCB", "センサーの線": "Sensor wires",
    "ボタンを押し込む": "Push in the buttons", "カバーの上から、カチッと止まるまで。4個とも": "From above until they click, all four",
    "裏返すと左右が逆": "Flipped: left and right swap", "左からK・J・F・D。先にカバーの裏へ書いておく": "From the left: K, J, F, D. Write them inside the cover first.",
    "線をはんだ付けする": "Solder the wires", "紫は1本ずつ基板へ。黒は4個をつなぎ、Kから1本だけ戻す": "Purple: one each to the PCB. Black: links all four, one back from K.",
    "A19〜A22へ": "To A19–A22", "A23へ": "To A23",
    "線は端子の横へ出す": "Lead wires out sideways", "閉めた状態の断面。下に出すとスタンドに当たる": "Section when closed. Wires pointing down hit the stand.",
    "USBを挿して留める": "Plug in and tie down USB", "Dの奥から左奥へ。スタンドの小さな台に結束バンド": "Behind D to the rear left. Tie it to the small pad.",
    "線を通す": "Route the wires", "青は右の柱の間、紫は左右と手前。中央のナットから離す": "Blue between right posts, purple from sides and front.", "ボタンの線": "Button wires",
    "カバーを下ろす": "Lower the cover", "線を挟まないように、まっすぐ。USBは左奥の切り欠きへ": "Straight down, clear of the wires. USB through the rear left notch.",
    "裏からM3 × 12を6本": "Six M3 × 12 from below", "裏返して、外側の浅い穴へ。対角に少しずつ締める": "Turn over. Shallow outer holes, tighten diagonally in steps.",
    "組んだプラッターを下ろす": "Lower the assembled platter", "リングが4本の柱の内側に入るまで、まっすぐ": "Straight down, until the ring is inside the four posts", "柱の穴 4か所": "Four post holes",
    "裏返して、下穴を合わせる": "Turn over, line up the pilots", "奥に下穴が見えなければ、細い棒を差して少し回す": "Pilot holes not visible? Insert a thin rod and turn slightly.",
    "後ろは間隔が狭い": "Rear pair: closer", "手前は広い": "Front pair: wider",
    "M3 × 16を4本入れる": "Start four M3 × 16", "中央寄りの深い穴。まず4本とも軽く入れる": "Deep holes near the center. Start all four loosely.",
    "対角に少しずつ締める": "Tighten diagonally, bit by bit", "裏返した断面。頭が当たったら止める。締めすぎない": "Section, upside down. Stop when the head seats.",
    "プラスドライバー": "Phillips driver", "ねじの頭はここで止まる": "Head stops here", "スタンドの柱": "Stand post", "プラッター受けの下穴": "Platter base pilot",
    "載せて確かめる": "Test the fit", "溝のある面が上。外周が合い、反りがないこと": "Grooved side up. Edges line up, no warping.",
    "薄く接着し、重しで乾かす": "Glue thinly, dry under a weight", "接着剤は薄く均一に。はみ出しは拭き取る": "Thin, even glue. Wipe off any excess.", "平らな重し": "Flat weight",
    "中央寄りの深い穴": "Deep holes near the center", "外側の浅い穴": "Shallow holes near the edge",
    "プラッター受けを留める。最後に締める": "Hold the platter base. Fit these last.", "ボタンカバーを留める。先に締める": "Hold the button cover. Fit these first.",
    "基板の表。USBは左": "Top view, USB to the left",
    "使用する穴": "Breakout pads",
    "配線する面　USBを左、A列を手前に": "Top view    USB left, A at the front",
    "共通の黒線を K から A23 へ": "Common ground from K to A23",
    "ボタン GND": "Keys GND",
    "結束バンド": "Cable tie",
    "横穴に通す": "Use the side slot",
    "USB出口": "USB exit",
    "基板の外で束ねる": "Bundle past the board",
    "右の柱の間を通す": "Pass between posts",
    "スタンド上の配線　上から見た図": "Wire routing on the stand, top view",
    "USBはDの奥を回し、台の上に載せて左奥へ出す。": "Run USB behind D, over the tie mount and out at the rear left.",
    "センサーの5本は裏で横に並べ、右で束ねて基板の上へ。": "Lay the five sensor wires flat, then bundle them on the right.",
    "D・Kは左右から、F・Jは手前から。基板上で各穴へ分ける。": "D and K enter from the sides, F and J from the front. Split above the PCB.",
    "OUT・GPO は空ける。線の交差はつながない。ボタンの端子はどちらを黒にしてもよい。": "Leave OUT and GPO free. Crossings are separate wires. Either button tab can be ground.",
    "裏面  /  USBは左のまま": "Underside  /  USB still on the left",
    "裏面の拡大　11〜23番": "Underside, rows 11–23",
    "色付きの丸は線、四角はPicoのピン、金色の穴は空ける": "Dots mark wires, boxes mark Pico pins. Leave gold holes empty.",
    "← USB     /     A14・A15 は空ける": "← USB     /     Leave A14 and A15 empty",
    "USBを左にして上下に裏返す。A列が上、J列が下。四角の数字はPicoの物理ピン番号。": "Flip top to bottom, USB still left. A is at the top, J at the bottom. Boxes show Pico pin numbers.",
    "丸は線の10か所、四角はピンの40か所。薄緑は基板内の接続。はんだで穴同士をつながない。": "Solder 10 wires (dots) and 40 pins (boxes). Mint lines are PCB traces. Keep solder joints separate.",
    "1〜10はプラグ用に空ける。電源レールとジャンパーは使わない": "Keep 1–10 clear for the plug. Leave power rails and jumpers unused.",
    "左端のピン": "Left pins",
    "基板の表で A〜E、F〜J が行ごとに導通することを確認": "Check that A–E and F–J each form a separate strip per row",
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
PATTERNS = [(r"手順(\d)", r"Step \1"), (r"プラッター 直径([\d.]+) mm", r"Platter Ø\1 mm"), (r"プラッターの上に貼る。直径([\d.]+) mm", r"glued onto the platter, Ø\1 mm"), (r"直径([\d.]+) mm", r"Ø\1 mm"),
            (r"高さは約(\d+) mm。USBケーブルは寸法に含まない", r"About \1 mm high. The USB cable is not included in the dimensions."),
            (r"プレート(\d)", r"Plate \1"), (r"約([\d,]+)円", r"¥\1"), (r"センサー (\w+)", r"Sensor \1"), (r"ボタン (\w)", r"Button \1")]


def tr(s):
    if not ON or not re.search(r"[ぁ-ヿ㐀-鿿（）：]", s):
        return s
    for p, r in PATTERNS:
        if re.fullmatch(p, s):
            return re.sub(p, r, s)
    return EN[s]
