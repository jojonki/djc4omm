# djc4omm v1  CircuitPython / Raspberry Pi Pico 2 + AS5600
# プラッターの回転 → マウスの左右移動、ボタン4個 → キーボード
import time

import board
import busio
import digitalio
import keypad
import supervisor
import usb_hid
from adafruit_hid.keyboard import Keyboard
from adafruit_hid.keycode import Keycode
from adafruit_hid.mouse import Mouse

# ---- 設定 ----
KEYS = (Keycode.D, Keycode.F, Keycode.J, Keycode.K)  # ボタンのキー。左から順
MOUSE_PER_TURN = 2400  # プラッター1回転で動く量。左右が逆ならマイナスにする
DEADBAND = 2  # 静止中のふらつきを無視する幅（1 = 約0.09度）。勝手に動くなら増やす

# ---- 配線 ----
KEY_PINS = (board.GP6, board.GP7, board.GP8, board.GP9)
SDA, SCL = board.GP4, board.GP5
COUNTS_PER_TURN = 4096
ADDRESS = 0x36

led = digitalio.DigitalInOut(board.LED)
led.switch_to_output(False)
switches = keypad.Keys(KEY_PINS, value_when_pressed=False, pull=True, interval=0.005)
keyboard = Keyboard(usb_hid.devices)
mouse = Mouse(usb_hid.devices)

i2c = None
status = bytearray(1)
raw = bytearray(2)


def read_angle():
    """(角度 0〜4095, 状態の説明)。読めない時の角度は None。"""
    global i2c
    try:
        if i2c is None:
            i2c = busio.I2C(SCL, SDA, frequency=400_000)
            i2c.try_lock()
        i2c.writeto_then_readfrom(ADDRESS, b"\x0b", status)  # STATUS
        i2c.writeto_then_readfrom(ADDRESS, b"\x0c", raw)  # RAW ANGLE
    except (OSError, RuntimeError):
        # 閉じておくと、次回は配線の有無をすぐ判定でき、スイッチの反応を妨げない
        if i2c:
            i2c.deinit()
            i2c = None
        return None, "sensor not found: check wiring"
    if not status[0] & 0x20:
        return None, "magnet not found"
    if status[0] & 0x10:
        note = "magnet weak: move closer"
    elif status[0] & 0x08:
        note = "magnet strong: move away"
    else:
        note = "magnet OK"
    return (raw[0] & 0x0F) << 8 | raw[1], note


keys_sent = True
last = None  # 直前の角度。None なら次に読めた角度を新しい基準にする
total = 0
rest = 0  # まだ送っていない移動量（1/COUNTS_PER_TURN 単位）
retry_at = 0
printed = None
print_at = 0

while True:
    # スイッチ（センサーが未接続でも動く）
    event = switches.events.get()
    if event or not keys_sent:
        try:
            if not event:
                keyboard.press()  # 前回送れなかった状態を送り直す
            elif event.pressed:
                keyboard.press(KEYS[event.key_number])
            else:
                keyboard.release(KEYS[event.key_number])
            keys_sent = True
        except OSError:  # PCが受け取れない状態
            keys_sent = False
        if event:
            print("SW%d %s" % (event.key_number + 1, "ON" if event.pressed else "OFF"))

    # プラッター
    now = time.monotonic()
    if now >= retry_at:
        angle, note = read_angle()
        led.value = angle is not None  # 点灯 = 磁石の角度を読めている
        if angle is None:
            last = None
            retry_at = now + 0.1
        elif last is None:
            last = angle
        else:
            # 4095 → 0 をまたいでも、近い方向の差として計算する
            step = (angle - last + 2048) % 4096 - 2048
            if step > DEADBAND:
                step -= DEADBAND
            elif step < -DEADBAND:
                step += DEADBAND
            else:
                step = 0
            last = (last + step) % 4096
            total += step
            rest += step * MOUSE_PER_TURN

    # マウス。端数は次回に回すので、ゆっくり回しても移動量が失われない
    x = min(abs(rest) // COUNTS_PER_TURN, 127)
    if x:
        if rest < 0:
            x = -x
        rest -= x * COUNTS_PER_TURN
        try:
            mouse.move(x=x)
        except OSError:
            rest = 0

    # シリアルモニターを開いている時だけ、確認用の値を表示
    if now >= print_at and supervisor.runtime.serial_connected:
        print_at = now + 0.2
        if (total, note) != printed:
            printed = (total, note)
            print("angle", angle, " total %d  (%.2f turns) " % (total, total / COUNTS_PER_TURN), note)
