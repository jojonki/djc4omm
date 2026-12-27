# Firmware

[日本語](README.md) | English

This makes a Raspberry Pi Pico 2 act as a USB mouse and keyboard. Confirmed working with CircuitPython 11.0.1.

| Action | Input sent to the PC |
|---|---|
| Spin the platter | Mouse moves left or right |
| Buttons (from the left) | D, F, J and K keys |

## Flashing

1. Download [CircuitPython 11.0.1 for the Pico 2](https://downloads.circuitpython.org/bin/raspberry_pi_pico2/en_US/adafruit-circuitpython-raspberry_pi_pico2-en_US-11.0.1.uf2). The file for the original Pico will not work.
2. Hold down the BOOTSEL button on the Pico 2 while plugging in the USB cable. When the `RP2350` drive appears, copy the downloaded file to it.
3. When the drive changes to `CIRCUITPY`, copy the `lib` folder and `code.py` to it. The program starts by itself.

You can also do step 3 with these commands (macOS).

```sh
cp -R firmware/lib /Volumes/CIRCUITPY/
cp firmware/code.py /Volumes/CIRCUITPY/code.py
```

## Tuning

Edit the values at the top of `code.py` and save the file.

| Setting | Default | Meaning |
|---|---|---|
| `KEYS` | D, F, J, K | Keys for the buttons, from left to right |
| `MOUSE_PER_TURN` | 2400 | Mouse movement per turn of the platter. Larger is more sensitive. Use a negative value if left and right are reversed |
| `DEADBAND` | 2 | Increase this if the cursor moves when you are not touching the platter |

The mouse acceleration setting on your PC also affects how the cursor moves.

## Troubleshooting

| Symptom | What to check |
|---|---|
| The LED is off | The magnet is not being read. Check the sensor wires and the gap between the magnet and the chip (1 mm) |
| None of the buttons work | Pin 13 (the shared black wire) |
| One button does not work | The wire for that button (pins 9–12) |
| Nothing reaches the PC | Whether the USB cable is charge-only |

A serial monitor such as Thonny shows the angle, the number of turns and the magnet status (`magnet OK` / `weak` / `strong` / `not found`).

`lib/adafruit_hid` contains only the files needed from [Adafruit CircuitPython HID 6.1.10](https://github.com/adafruit/Adafruit_CircuitPython_HID) (MIT License).
