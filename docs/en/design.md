# Design notes

[日本語](../design.md) | English

This page records the v1 dimensions and why they were chosen, as a reference for the next version. All dimensions are in mm.

## Fits

Except for the rows marked "not printed yet", these values were confirmed as a good fit on real prints. Printer: Bambu Lab P1S. Material: PLA.

| Location | Value used | What was tried |
|---|---|---|
| Platter shaft ↔ bearing inner race (20) | 20.1 | 20.0 is slightly loose, 20.2 does not go in |
| Platter base hole ↔ bearing outer race (32) | 32.2 | Tried 32.0 to 32.3; 32.2 fits exactly |
| Ring outer diameter ↔ inside of the center posts (46.5) | 46.4 | 46.0 is loose |
| Clips ↔ outer rim of the stand | 0.05 gap per side | 0.12 is slightly loose |
| MCU base clips ↔ arms of the stand (12 wide) | 0.05 gap per side | Same as the button base clips. Not printed yet |
| Cable holder clips ↔ arms and outer rim of the stand | 0.05 gap outside, 0.08 inside | Not printed yet |
| Cable holder slot ↔ USB cable | 4.6 wide, 3.0 opening | For cables 3.5–4.5 thick. Not printed yet |
| Button base rim ↔ button cover | 0.07 gap per side | 0.15 is slightly loose |
| Button hole (3 thick panel) | 30.2 | Fits exactly |

## Heights above the desk

| Location | Height |
|---|---:|
| Underside of the sensor board | 6 |
| Top of the sensor chip | 9.15 |
| Underside of the magnet (1.0 above the chip) | 10.15 |
| Top of the cable holder | 13.05 |
| Underside of the Pico 2 board | 14 |
| Underside of the platter base | 22.65 |
| Top of the button cover | 34.5 |
| Pressing surface of the buttons | 40.1 |
| Top of the grip plate | 41.25 (without glue) |

## Why it is built this way

- There are two bearings. With one, the edge of the platter moved by a little over 1 mm. Adding felt reduced the play but made the platter turn less smoothly. Clamping the lip of the platter base between two bearings solved it.
- Rotation is read by a magnetic sensor. Nothing touches the platter shaft, so the sensor adds no drag. The gap between the magnet and the chip is 1 mm.
- The grip plate is separate from the platter. Fingers slipped on the flat PLA platter. A one-piece platter with grooves, printed groove side down, failed when part of its edge curled up. So the grooves were moved to a thin plate with an unbroken outer ring, printed base side down.
- The grooves are short and radial, arranged in 8 bands, because fingers slide around the circumference. The spacing of 4.5 was chosen by touching samples with 3.5, 4.5 and 6.0. Wherever you put a finger, 40–50% of the area under it is groove.
- The buttons sit 42 apart on an arc with a radius of 110 from the center of the platter. The spacing was chosen from full-size paper templates with 42, 50 and 58.
- The platter base is 164 in diameter, larger than the 150 platter. There is no strong reason for the difference. To make it smaller, change the platter base, stand and button base together.
- The Pico 2 sits between the two right-hand arms of the stand, with the USB port facing the back (changed on 2026-12-27). It used to point outward at the back right, with the USB end sticking out past the rim. Now the board stays within 65 of the center and the USB plug (if about 28 long) within 77, so neither passes the outer rim at 80.
- The MCU base clips over the two arms, not the rim. The arms point in different directions, so it cannot slide forward, back or sideways. The board was raised from 12.8 to 14 to keep the pin tips clear of the bridges over the arms.
- The cable holder fits both the arms and the rim of the stand. It is only 6 long, and the inner clip has 0.03 more gap, to allow for the curve of the rim. It is printed lying on its side so that the springy parts are less likely to break.

## Firmware

- The angle is read with 12 bits (4096 steps per turn). The change since the last reading is converted to mouse movement, and any fraction is carried over to the next reading.
- Jitter while the platter is still is removed by a dead band of 2 steps (about 0.2 degrees).
- With CircuitPython's default settings, reports are sent to the PC every 8 ms. If the delay becomes noticeable, consider moving to a C/C++ version.
