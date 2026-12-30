# djc4omm v2 assembly

[日本語](../v2-assembly.md) | English

Steps for A04 (2026-12-30). See [the v2 page](v2.md#printing) for print settings and [30-row board wiring](v2.md#wiring-the-30-row-board) for the pads.

| Step | What you do | Screws |
|---:|---|---|
| [1](#1-assemble-the-platter) | Assemble the platter | None |
| [2](#2-fit-the-mcu-base-and-pcb) | Fit the MCU base and PCB | Four M2 × 5 (M2 × 6 also works) |
| [3](#3-snap-in-the-sensor-board) | Snap in the sensor board | None |
| [4](#4-fit-the-buttons) | Fit the buttons | None |
| [5](#5-close-the-button-cover) | Close the button cover | Six M3 × 12 |
| [6](#6-fasten-the-platter) | Fasten the platter | Four M3 × 16 |
| [7](#7-glue-on-the-grip-plate) | Glue on the grip plate | None |

## How it goes together

![Exploded view. Parts to buy on the left, printed parts on the right, each with its step number](../images/en/v2-overview.png)

The upper half, from the grip plate to the magnet, is the rotating assembly. The lower half, from the buttons to the stand, is the body. Build them separately and join them in step 6.

**Easy to get the wrong way round**

| Part | Correct orientation | Step |
|---|---|---:|
| Platter base | **Side with the raised ring up.** Upside down, the platter tips and rubs on the button cover (this happened on a real build) | 1 |
| MCU base | Two notches on the right | 2 |
| Prototype PCB | USB on the left | 2 |
| Sensor board | Black chip up | 3 |
| Button cover from below | Reads K, J, F, D from the left | 4 |
| M3 screws | Four 16 mm near the center, six 12 mm near the edge | 5, 6 |

## What you need

You need the eight printed parts (stand, button cover, MCU base, platter, platter base, ring, nut and grip plate) and the [hardware shared with v1](parts.md#what-to-buy), plus:

| Item | Qty | Requirements |
|---|---:|---|
| ElectroCookie 30-row board | 1 | 88.9 × 52.1 × 1 mm |
| M2 × 5 tapping screw | 4 | Low head, for plastic. **M2 × 6 also worked** on a real build |
| M3 × 12 tapping screw | 6 | Low head, for plastic. Head under 7 mm across and up to 2.6 mm high |
| M3 × 16 tapping screw | 4 | Pan head, for plastic. Head up to 6.5 mm across |
| Cable tie | 1 | 2.5 mm wide |

**30 mm buttons differ in height.** v2 takes buttons measuring no more than 28.3 mm from the underside of the rim to the terminal tips. The design is based on the QANBA Gravity KS.

Sort the two M3 lengths before you start.

![Screw positions from below: four M3 × 16 near the center, six M3 × 12 near the edge](../images/en/v2-screws.png)

All screws cut directly into the PLA. Tighten diagonally in small steps and stop when the head seats. Overtightening strips the threads.

## Before you start

Finish soldering the PCB first. You can't reach the underside once it is on the base.

![Connections from the top: follow each color from the sensor and buttons to the PCB](../images/en/v2-connections.png)

1. Solder the Pico 2 H, five sensor wires and five button wires to the [30-row board](v2.md#fitting-the-uncut-board). **Leave the Pico 2 H pins uncut.** Trim them only if they extend more than 6.5 mm below the black spacer.
2. Solder the other ends of the five sensor wires to the sensor board. Keep the joints and wire ends within **2.5 mm** of its underside.
3. Compare with the underside view below and [check continuity with a multimeter](wiring.md#before-plugging-in-the-usb-cable).

![Wiring from below, flipped top to bottom with USB still on the left, showing where to solder the wires and pins](../images/en/v2-solder.png)

## 1. Assemble the platter

![Six panels: magnet, platter base orientation, upper bearing, lower bearing and ring, platter, nut](../images/en/v2-step1.png)

1. Lay the platter upside down, glue the magnet into the recess at the end of the shaft and let it dry.
2. Check the platter base. **The side with the ring raised 1.3 mm above the flange faces up**, the flat side down.
3. Push the upper bearing all the way into the raised ring.
4. Turn it over, hold the lower bearing against the flat side and surround it with the ring. Glue only the ring. Keep glue off the bearings and out of the four M3 pilot holes.
5. Turn it right side up and push the platter shaft through both bearings.
6. Tighten the nut from below and **stop as soon as the play is gone**. Overtightening makes the platter stiff to turn.

Hold the platter base and rock the edge of the disc up and down. Go on once there is no play and it spins freely.

## 2. Fit the MCU base and PCB

![Four panels: MCU base orientation, test fit, gluing, M2 screws](../images/en/v2-step2.png)

1. Turn the MCU base so its **two notches are on the right**, and fit it around the four tabs at the front of the stand.
2. Rest the PCB on it with USB on the left. Check that it sits flat on all four posts and that no pin touches the floor. The two pins at the right end pass through the notches.
3. Remove the PCB, glue the MCU base to the stand and let it dry.
4. Put the PCB back and fasten it from above with the four M2 screws.

The pilot holes are 4.4 mm deep. After the 1 mm board, an M2 × 5 reaches about 4 mm in and an M2 × 6 about 5 mm. **By calculation the M2 × 6 tip bites about 0.6 mm into the bottom of the hole**, so finish slowly and stop when the head touches the board. If it gets stiff early, don't force it. Use an M2 × 5.

## 3. Snap in the sensor board

![Four panels: wires laid flat, lining up chip side up, pressing in, wires between the right posts](../images/en/v2-step3.png)

1. Lay the five wires side by side underneath, without crossing, and lead them out to the right. There is 3.4 mm between the board and the floor.
2. With the **black chip up**, line up the corner holes with the clips.
3. Press the edges a little at a time, alternating diagonally, until all four clips open above the board. To remove the board, pinch the clip tips inward while lifting.
4. Bundle the wires past the edge of the board and pass them between the right posts to the top of the prototype PCB.

## 4. Fit the buttons

![Four panels: pushing in the buttons, order when flipped, soldering, leading the wires sideways](../images/en/v2-step4.png)

1. Push the four buttons into the button cover from above until they click.
2. Turn the cover over. Left and right swap, so mark D, F, J and K first.
3. Connect one purple wire each from A19, A20, A21 and A22 to D, F, J and K, in that order. Link the remaining terminals with black wire and run a single wire from K back to A23. Either terminal can be black.
4. Lead the wires out sideways and lift them early. Only 1.6 mm remains below, including solder and wire.

Plug in USB and check that D, F, J and K register ([firmware](../../firmware/README.en.md)). Then unplug it from the computer.

## 5. Close the button cover

![Four panels: tying down USB, routing the wires, lowering the cover, six M3 × 12 from below](../images/en/v2-step5.png)

1. Plug in the Micro USB cable, run it behind button D to the rear left and tie it to the small pad on the stand. **You can't plug or unplug it once the cover is closed.**
2. Route the wires as shown. Gather any slack loosely above the PCB, clear of the nut in the center.
3. Lower the cover without trapping any wires. The USB cable goes through the notch at the rear left.
4. Turn everything over and drive the M3 × 12 screws into the **six shallow holes near the edge**.

## 6. Fasten the platter

![Four panels: lowering the platter, lining up the pilot holes, starting four M3 × 16, tightening diagonally](../images/en/v2-step6.png)

**Until these screws are in, a light push on the edge tips the platter and makes it rub on the button cover.**

1. Lower the assembled platter straight into the center opening. The ring drops inside the four center posts.
2. Unplug USB and turn everything over on a soft cloth. Look into the deep holes for the pilot holes in the platter base. If they are off, insert a thin rod about 2 mm across and turn the platter base a little at a time until the rod drops in. Only one orientation fits.
3. Start all four M3 × 16 screws loosely in the **four deep holes near the center**. If there are no deep holes, it is an A03 stand and you need the new one.
4. Tighten diagonally in small steps and stop when the heads seat. Use a slim driver that reaches at least 14 mm into a 7 mm hole.

Turn it upright, plug in USB and check:

- [ ] Pressing the edge of the platter does not make it tip
- [ ] It spins freely without rubbing
- [ ] The LED on the Pico 2 is on (it can read the magnet)
- [ ] Turning the platter moves the mouse pointer left and right

If it still tips, remove the M3 × 16 screws, lift the platter out and check in this order:

1. Is the platter base upside down? See panel 2 of [step 1](#1-assemble-the-platter).
2. Is the upper bearing fully seated, and is the ring glued flat?
3. Is the nut loose? By calculation, backing off about 1/6 of a turn is enough for the disc to rub.

## 7. Glue on the grip plate

![Two panels: test fit, then glue and dry under a weight](../images/en/v2-step7.png)

1. Test the fit first. Check that the edges line up and that the plate is flat.
2. Spread a thin, even layer of glue, align the edges and let it dry under a flat weight.

## Confirmed on real parts

| Item | Result |
|---|---|
| PCB screws | M2 × 6 works as a substitute (2026-12-30) |
| Buttons | ANTLOD 30 mm clear buttons (QB-CBT type, not the silent version) were too tall to fit. The product image lists 35 × 30 × 45 mm. The QANBA Gravity KS is about 33.9 mm tall overall on its drawing (2026-12-30) |
| Platter base orientation | Built upside down, a light turn at the edge tipped it and made it rub. The raised ring goes up (2026-12-30) |
| Sensor board clips, M3 × 16 fastening, new stand | Not yet |
