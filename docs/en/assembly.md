# Assembly

[日本語](../assembly.md) | English

The soldering is done during steps 2 to 4, so read [Wiring](wiring.md) first.

| Step | What you do |
|---:|---|
| [1](#1-assemble-the-platter) | Assemble the platter |
| [2](#2-mount-the-sensor-board) | Mount the sensor board |
| [3](#3-attach-the-pico-2) | Attach the Pico 2 |
| [4](#4-attach-the-buttons) | Attach the buttons |
| [5](#5-put-the-platter-on) | Put the platter on |
| [6](#6-glue-on-the-grip-plate) | Glue on the grip plate |

## 1. Assemble the platter

![Order of the platter, bearings, platter base, ring, nut and magnet](../images/en/step1-platter.png)

![The real parts of the platter side](../images/photo-platter-parts.jpg)

Top row of the photo: the platter, upside down (left), and the platter base (right). Bottom row, from the left: a bearing, the ring and the nut. The other bearing is lying on the platter.

1. Glue the magnet into the recess at the end of the platter shaft and let it dry.
2. Put the upper bearing into the hole of the platter base from above.
3. Hold the lower bearing against the underside of the platter base and place the ring around it. Glue only the ring to the platter base. Do not get glue on the bearing.
4. Push the platter shaft through both bearings from above.
5. Screw on the nut from below and **stop as soon as the play is gone**. If you overtighten it, the platter becomes hard to turn.

Once assembled, the inside looks like this.

![Cross-section of the assembled unit](../images/en/section.png)

Only the platter, nut, magnet and inner races of the bearings turn. The outer races of the two bearings clamp the 3 mm thick lip around the center hole of the platter base from above and below.

![Seen from below, only the nut and magnet are turning](../images/photo-spin.gif)

## 2. Mount the sensor board

![Placing the sensor board on the pins of the stand](../images/en/step2-sensor.png)

1. Solder five wires, about 12 cm long, to the sensor board.
2. With the **black chip facing up**, fit the four corner holes onto the pins of the stand.
3. Lay the wires in the cross-shaped channel in the floor and lead them out.

![The real sensor board in place](../images/photo-sensor.jpg)

## 3. Attach the Pico 2

![Snapping the Pico 2 into the MCU base and clipping it onto the stand](../images/en/step3-mcu.png)

1. Solder the five sensor wires and five button wires (about 25 cm long) to the Pico 2.
2. Keep the Pico 2 face up. Tilt the USB end under the tabs of the MCU base, then press the other end down.
3. Lead the five sensor wires out through the notch in the side of the MCU base. Fold any slack under the board.
4. Lead the button wires out through the gaps on the left and right of the end opposite the USB port.
5. With the USB port facing the back, clip the MCU base over the two right-hand arms of the stand, from above. The board and the USB plug both stay inside the stand's outer rim.

This photo shows the earlier MCU base. The Pico 2 now sits in a different position and direction.

![The real Pico 2 in the earlier MCU base](../images/photo-mcu.jpg)

## 4. Attach the buttons

![How the buttons, button cover and button base stack up](../images/en/step4-buttons.png)

1. Hook the two clips of the button base over the front of the stand's outer rim, from above.
2. Push the four buttons into the holes of the button cover from above.
3. Route the button wires as shown in [Wire routing](wiring.md#wire-routing) and solder them to the button terminals.
4. Tidy the wires with the cable holders (see below). Put any slack inside the button cover.
5. Fit the button cover over the rim of the button base.

![Clipping the cable holders onto the stand and snapping the wires in](../images/en/cable-holder.png)

Plug the USB cable into the Pico 2 first, then press it into the slot of the cable holder. The slot is made for cables 3.5–4.5 mm thick. If your cable is too stiff to bend, skip the holder and run it straight out of the back.

Test it now. Plug in the USB cable, press the buttons and check that D, F, J and K are typed (see [Firmware](../../firmware/README.en.md)).

Once you have settled on the position of the button base, **glue its clips to the stand**. You will not be able to remove it afterwards, so check the position and the buttons first.

## 5. Put the platter on

![Lowering the assembled platter onto the stand](../images/en/step5-join.png)

![The real unit before joining, with the platter upside down on the right](../images/photo-inside.jpg)

Lower the ring under the platter base straight down between the four center posts. This puts the magnet directly above the sensor.

Spin the platter and check these three things.

- [ ] It turns smoothly, with no rubbing sound
- [ ] The LED on the Pico 2 is lit (the magnet is being read)
- [ ] The mouse cursor moves left and right

If the LED stays off, check the gap between the magnet and the chip, which should be 1 mm. If the gap is too large, put thin paper under the sensor board. If it is too small, put thin paper between the platter base and the outer posts.

## 6. Glue on the grip plate

![Gluing the grip plate onto the platter](../images/en/step6-grip.png)

1. Before gluing, lay the grip plate on the platter and check that the edges line up and that it is not warped.
2. Spread a thin, even layer of glue, line up the edges and set it down.
3. Put a flat weight on it and let it dry.

If you attach it with thin double-sided tape first, you can try the feel and redo it later.
