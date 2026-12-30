# djc4omm

日本語 | [English](README.en.md)

DJ体験型リズムゲーム [One More Mix](https://onemoremix.com/) の、**非公式**の自作コントローラーです。プラッター1枚と4ボタンを、USB 1本でPCにつなぎます。

> [!IMPORTANT]
> **これは非公式の個人制作物です。** One More Mix の開発元・販売元が提供または公認しているものではありません。

| | v1 | v2 |
|---|---|---|
| 状態 | **完成。** 実機で動作確認済み | **試作中。** 組み立てての動作確認はこれから |
| プラッター | 直径150 mm | 直径120 mm |
| 幅 × 奥行き × 高さ | 約166 × 215 × 41 mm | 約182 × 168 × 39 mm |
| ボタンの並び | プラッターの手前に4個 | 手前の左右に2個ずつ |
| 印刷 | 約300 g、約8時間52分 | 約227 g、約7時間1分 |
| 作り方 | [このページの下](#作り方) | [v2の説明](docs/v2.md)、[組み立て](docs/v2-assembly.md) |

プログラムとピンの割り当ては共通。

## v2（試作中）

![v2の完成予想図](docs/images/v2-hero.jpg)

円板を小さく、本体を薄くし、マイコンと配線をボタンカバーの中に収めた版。[組み立ての手順](docs/v2-assembly.md)は、すべて図で追える。

## v1

![djc4omm v1 の実物](docs/images/photo-hero.jpg)

![上から見た図と寸法](docs/images/top.png)

プラッターを外すと、中は次のようになっている。右はプラッターを裏返したところ。写真のマイコンは以前の位置で、いまの設計では[スタンドの内側に収まる](docs/assembly.md#3-マイコンを付ける)。

![スタンド、マイコン、センサー基板、ボタンと、裏返したプラッター](docs/images/photo-inside.jpg)

| | |
|---|---|
| プラッター | 直径150 mm。回すとマウスが左右に動く |
| ボタン | 30 mm × 4個。キーボードの D・F・J・K |
| 接続 | USB 1本。専用ドライバーは不要 |
| 大きさ | 幅約166 × 奥行き約215 × 高さ約41 mm（ボタンの出っ張りとケーブルを除く） |
| 費用 | 1台分で約8,300円（[内訳](docs/parts.md)） |
| 印刷 | 10種類13個、約8時間52分、約300 g。サポートなし |
| 状態 | 実機で動作確認済み（2026-12-25）。マイコン台の新しい形とケーブルホルダーは2026-12-27に追加し、印刷しての確認はこれから |

### 作り方

1. [パーツと費用](docs/parts.md)：買うものと印刷するもの
2. [配線](docs/wiring.md)：つなぎ方とはんだ付け
3. [プログラム](firmware/README.md)：マイコンへの書き込みと調整
4. [組み立て](docs/assembly.md)：6つの手順

各部の寸法と、その寸法に決めた理由は[設計メモ](docs/design.md)にまとめてある。

### パーツ名

![部品の分解図と名前](docs/images/parts.png)

## ファイル

```
models/v1/
  djc4omm-v1.3mf   印刷用。Bambu Studio でそのまま開ける（6プレート）
  stl/             部品ごとの STL
  cad/             元の形（OpenSCAD）
models/v2/
  djc4omm-v2.3mf   印刷用（2プレート）
  stl/             部品ごとの STL。リングとナットは v1 と同じ物を使う
  cad/             元の形（OpenSCAD、マイコン台は SolidCraft）
firmware/          マイコンに入れるプログラム（v1・v2 共通）
docs/              説明と図
tools/             STL・3MF・図を作り直すスクリプト
```

### 作り直し方

v1の寸法を変えるときは `models/v1/cad/` のファイルを編集し、次のコマンドを上から順に実行する。macOS、Bambu Studio、Node.js、uv を使う。

```sh
(cd tools && npm install && node export-stl.mjs)     # CAD → STL
uv run --python 3.12 tools/build.py --bambu          # 部品どうしの干渉などを検査し、3MF を作る
uv run --python 3.12 tools/figures.py                # 組み立て図と部品図
python3 tools/wiring.py                              # 配線図（プログラムのピン設定と照合する）
```

図のスクリプト2つは、`--en` を付けると英語の図を `docs/images/en/` に作る。英訳は `tools/en.py` にある。v2のコマンドは[v2の説明](docs/v2.md#作り直し方)に書いた。

## ライセンス

プログラム、CAD、印刷データ、文書、図は [MIT License](LICENSE) で公開している。`firmware/lib/adafruit_hid` は Adafruit の著作物で、[同梱のライセンス](firmware/lib/adafruit_hid/LICENSE)（MIT）に従う。
