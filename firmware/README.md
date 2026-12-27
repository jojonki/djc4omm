# プログラム

日本語 | [English](README.en.md)

Raspberry Pi Pico 2 を、USBのマウス＋キーボードとして動かす。CircuitPython 11.0.1 で動作確認済み。

| 操作 | PCへの入力 |
|---|---|
| プラッターを回す | マウスの左右移動 |
| ボタン（左から） | D、F、J、K キー |

## 書き込む

1. [Pico 2 用の CircuitPython 11.0.1](https://downloads.circuitpython.org/bin/raspberry_pi_pico2/en_US/adafruit-circuitpython-raspberry_pi_pico2-en_US-11.0.1.uf2) をダウンロードする。初代 Pico 用のファイルでは動かない。
2. マイコンの BOOTSEL ボタンを押したままUSBをつなぐ。`RP2350` ドライブが出たら、ダウンロードしたファイルを入れる。
3. ドライブが `CIRCUITPY` に変わったら、`lib` フォルダーと `code.py` を入れる。プログラムは自動で動き出す。

手順3は次のコマンドでもできる（macOS）。

```sh
cp -R firmware/lib /Volumes/CIRCUITPY/
cp firmware/code.py /Volumes/CIRCUITPY/code.py
```

## 調整する

`code.py` の先頭にある値を書き換えて保存する。

| 設定 | 初期値 | 意味 |
|---|---|---|
| `KEYS` | D, F, J, K | ボタンのキー。左から順 |
| `MOUSE_PER_TURN` | 2400 | プラッター1回転のマウス移動量。大きいほど敏感。左右が逆ならマイナスにする |
| `DEADBAND` | 2 | 触っていないのに動くなら増やす |

カーソルの動きはPC側のマウス加速の設定にも影響される。

## 動かないとき

| 症状 | 見るところ |
|---|---|
| LEDが消えている | 磁石を読めていない。センサーの線、磁石とチップの隙間（1 mm） |
| ボタンが全部反応しない | 13番（共通の黒い線） |
| ボタンが1個だけ反応しない | そのボタンの線（9〜12番） |
| PCに何も出ない | USBケーブルが充電専用でないか |

シリアルモニター（Thonny など）を開くと、角度、回転数、磁石の状態（`magnet OK` / `weak` / `strong` / `not found`）が出る。

`lib/adafruit_hid` には [Adafruit CircuitPython HID 6.1.10](https://github.com/adafruit/Adafruit_CircuitPython_HID)（MIT License）から必要なファイルだけを入れてある。
