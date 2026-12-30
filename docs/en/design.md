# Design notes

[日本語](../design.md) | English

This page records the dimensions and why they were chosen, as a reference for the next version. The first part covers v1. Everything from [v2 prototype A01](#v2-prototype-a01) on covers v2. All dimensions are in mm.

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

## v2 prototype A01

First v2 prototype, then called D / 120, dated 2026-12-29, for the earlier 17-row board. See [A04](#v2-prototype-a04) for the current 30-row board. These dimensions have been checked in CAD and the slicer. Physical fit is untested. The v1 print files are unchanged.

| Feature | A01 dimensions to try and why |
|---|---|
| Platter | Ø120. Reducing the disc thickness from 6 to 4.4 clears the button cover by 1.15. The shaft (20.1), bearing seat (32.2), ring (46.4), center posts (46.5 inside) and magnet gap (1) match v1. |
| Buttons | Retain the 30.2 holes and 3 panel. Centers are on radius 84 at 26° and 54° on each side of the front centerline. Same-hand pitch is 40.64, close to 42 on v1. The rim is equally far from every button center. |
| Button cover | Wall 3.2, reduced to 2.05 at the flutes. The 59.6 platter base passes through a 61.2 opening. Six M3 screws from below, 2.6 pilots and 3.5 clearance holes. |
| MCU base | Same footprint as the PCB, 38.1 × 50.8. Posts Ø4.6 on 31.8 × 44.5 centers with 1.7 pilots, 5 deep for M2. Changing post height from 5 to 6 increased overall height from 6.6 to 7.6 in CAD. Restored to 5. |
| PCB | Center 42.5 right and 5.5 forward of the axis. Underside 9.2 above desk. Shift Pico 1.27 toward the back to seat pins 3–18 and 38–23 in two 16-way sockets. Rear opening 15 × 12. |

## v2 prototype A02

Corrected board drawing, 2026-12-29. A02 used sockets. The MCU base, stand and button cover replace the A01 parts for the 17-row board. Physical fit, soldering and cable flexibility remain untested.

| Feature | A02 dimensions to try and why |
|---|---|
| PCB | 30 rows, 88.9 × 52.1 × 1. Four Ø2.2 M2 holes on 78.7 × 35.5 centers and two Ø3.2 M3 holes 73.7 apart. The board sits across the case 39.25 forward of the axis, retaining the footprint and button positions. |
| MCU base | Opening 73 × 35. Ø4.6 posts with 1.7 pilots, 4.4 deep for M2. Compared heights of 5 and 4.4 in CAD. Chose 4.4 for a lower stack. Overall height 6, PCB underside 8.6. Socket tails extending 3.5 have 0.9 clearance above the frame floor. |
| Stand and button cover | Rotated the front pair of center posts outwards to clear the rear edge of the board by about 1.8. Front M3 bosses moved to 60 either side, 71.5 forward to clear the board and button clips. |
| Pico 2 H | USB faces left. C11–30 and H11–30 seat all 40 pins. Shifting the Pico center 12.7 to the right leaves space on the left for the plug. |
| USB | Rear left opening 6 × 6, cable diameter 4, assumed bend radius 10. Cable tie tunnel 3.5 × 1.8. Plug in before closing the case. |

## v2 prototype A03

2026-12-29, [low-profile prototype with a direct-soldered Pico](v2.md). Height drops from 41.25 to 39.05. Width 182.4, depth 167.7, button positions and the shaft, hole and ring fits tested on v1 stay the same. These figures are from CAD and the slicer. Printed on 12-30: pressing the platter edge tipped the rotating assembly, and the sensor board was loose on its pins. [A04](#v2-prototype-a04) fixes both.

| Feature | A03 dimensions to try and why |
|---|---|
| Pico 2 H | Omit the 8.5 sockets and retain the 2.54 factory spacers. Pico underside 20.64 → 12.14. The frame is 4.4 below the prototype PCB. Trim tails to 2 including solder to clear the frame beneath C30 and H30 by 2.4. |
| Platter | Space between upper bearing and disc 3 → 1.2, disc thickness 4.4 → 4. Retain two bearings, 1 below the magnet and 6 below the sensor PCB. Shaft tip and nut stay in place. Cover clearance 1.15 → 1.45. |
| Button cover | Top 34.5 → 32.4, button faces 40.1 → 38. Holes 30.2, panel thickness 3. Removed the 11 flutes on each side. Slicer estimate for this part alone drops from 3 h 11 min to 2 h 46 min. |
| Stand | Four Ø18 recesses reduce floor thickness from 2.6 to 1 under the terminals. Allow 28.3 below the bezel plus 1.5 for solder and wires, leaving 1.6. Lowering the cover by another 1 would leave only 0.6. |
| Wiring | USB bend radius 10 → 15, clearance below plug 1.44. The first sensor route hit the floor at the slot exit and the platter base near the center. Lift the wires inside the slot and pass between the right posts. Checked with Ø4 bundles for the sensor and buttons, then enlarged each to Ø6 in turn up to the branch points. |
| Comparison at the earlier settings | Slicing eight parts separately on a P1S with 20% infill, four walls and five top and bottom layers gave 246.5 g and 7 h 50 min, down from 253.2 g and 8 h 18 min for A02. Supports off. Check platter rim flex under pressure, wire clearance and floor warping on the first print. |
| 3MF layout | The 256 square bed has 65,032 mm² available after excluding 18 × 28 at front left. With just 0.5 around each projected outline, the eight parts take 66,412 mm². Rotate the stand 135° and the button cover −45°, pairing them with the platter and grip plate respectively. Minimum spacing is 7.97 on plate 1 and 8.46 on plate 2. |
| 3MF settings | For the prototype, use 15% gyroid infill, three walls, 0.2 layers, five top layers and four bottom layers. No brim or supports. The two plates total 221.7 g and about 6 h 46 min. Bed contact faces and fit dimensions are unchanged. |

## v2 prototype A04

2026-12-30, [revision](v2.md) based on the printed A03. Outer size, height 39.05, the shaft, hole and ring fits and all clearances match A03. Unless marked as a real part, these figures come from CAD, calculations and the slicer. [Assembly](v2-assembly.md)

![Left: screw positions from below. Center: section through a screw. Right: sensor board clip.](../images/en/v2-fix.png)

| Feature | A03 | A04 |
|---|---|---|
| Rotating assembly | Rests on the posts. By calculation, about 25 g on the front edge lifts the back | Four M3 × 16 screws from below into the platter base |
| Platter base | 4 mm flange | 8.5 mm flange, about 7 mm of screw engagement |
| Stand | 3.1 mm pins for the sensor board, loose in its 3.5–3.6 mm holes | Four split clips. Thicker posts, and a thicker floor from the center to the back |
| Pico 2 H pins | Trimmed to 2 mm below the board | Left uncut. Two notches added to the MCU base frame |
| Floor under the sensor | Rectangular opening for the wires | Closed. 3.4 mm from the board to the floor. Lay the wires side by side and lead them out to the right |
| Button cover | "D/120" engraved at the front right | No engraving |

**To upgrade from A03, reprint three parts: the stand, platter base and MCU base.** The platter, grip plate, ring and nut are unchanged and can be reused if they come off. The button cover only loses its engraving, so the A03 one still works if you don't mind the lettering. The ring is glued under the platter base, so reprint it if it will not come free. The A03 MCU base still works if you trim the pins.

| Feature | A04 dimensions to try and why |
|---|---|
| Why A03 tipped | The rotating assembly only rested on the posts. The front support is 11.4 from the axis and the finger presses at 58. By calculation about 0.25 N (25 g) lifts the back. v1 takes about 50 N in the same case. |
| Fixing the rotating assembly | Four M3 × 16 tapping screws from below, 26.6 from the axis at −12°, 48.5°, 130.5° and 192°, with 0° to the right. Ø10.6 bosses added to the posts, 3.5 clearance holes, Ø7 counterbores, head seat at 14. |
| Platter base | Flange 4 → 8.5. Pilot holes 2.6, about 7.35 of engagement. The 3 thick lip between the bearings and the ring glue face are unchanged. |
| Floor stiffening | Floor raised to 6 from the center to the back, radius 17–38, 38°–190°. With 20 N held on the edge for an hour, calculated peak deflection falls from 0.30 to 0.13 and the safety factor rises from 2.06 to 3.15. With the floor opening closed, an inner radius of 20 gave only 1.98 because stress gathered at the corner. The front right stays open for the sensor wires. |
| Sensor board | Holes estimated at 3.5–3.6 on the real board, modeled at 3.55. A03 used Ø3.1 pins. The new split pins have a 3.4 shank, 3.85 barb, 1.4 slot and a barb starting at 7.55, for a 1.6 thick board. The roots sit 1.4 into the floor for extra length. Calculated stress while passing the hole is about 14–19 MPa (0.6% strain). Adjust `sensor_hole` and `clip_over` if the fit is loose or stiff. The v1 pins are unchanged. |
| Pico 2 H | Pins left uncut. Assuming a typical 6.0 below the spacer, 1.0 remains above the floor. Only the tips of C30 and H30 overlapped the MCU base frame, by about 0.6, so the inner edge gains two 2.1 × 4 notches. The outline, posts and PCB height are unchanged. |
| PCB screws | Designed for M2 × 5, with Ø1.7 pilot holes 4.4 deep. M2 × 6 worked as a substitute (2026-12-30, real part). By calculation the tip bites about 0.6 into the bottom of the hole. |
| Floor under the sensor | The 34 × 11.4 through opening is gone, closed by the 2.6 thick floor. 3.4 from the board to the floor. A 2.6 high space is reserved for solder and wires laid side by side. They are bundled from 14 to the right of the axis, past the board. |
| Button cover | Removed the "D/120" engraving at the front right. Otherwise unchanged. |
| Remaining concern | The disc is calculated to bend 1.0–1.3 with 20 N on the edge, depending on how much the glued grip plate stiffens it. Cover clearance is 1.45. |
| 3MF | Same layout and settings as A03. The two plates total 227.2 g and about 7 h 1 min. No supports. |
