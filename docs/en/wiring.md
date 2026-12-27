# Wiring

[日本語](../wiring.md) | English

Ten pins of the Pico 2 are used. Each wire is soldered to the side of its header pin.

## Connections

<img src="../images/en/wiring.png" alt="Wiring diagram of the sensor board, four buttons and Pico 2" width="820">

| Pico 2 pin | Connects to | Color in the diagram |
|---:|---|---|
| 3 (GND) | Sensor DIR | Black |
| 6 (GP4) | Sensor SDA | Blue |
| 7 (GP5) | Sensor SCL | Yellow |
| 8 (GND) | Sensor GND | Black |
| 36 (3V3) | Sensor VCC | Red |
| 9 (GP6) | Button D | Purple |
| 10 (GP7) | Button F | Purple |
| 11 (GP8) | Button J | Purple |
| 12 (GP9) | Button K | Purple |
| 13 (GND) | Common wire for all 4 buttons | Black |

- Pin numbers are counted from the USB end.
- OUT and GPO on the sensor are not used.
- On the button side, chain the black wire D→F→J→K, then run a single wire back to pin 13.
- The two terminals of a button are interchangeable.

## Soldering

When you flip the Pico 2 over, the pin rows **swap left and right**. Use this figure while soldering.

<img src="../images/en/wiring-solder.png" alt="Solder points seen from the back of the Pico 2" width="440">

1. Unplug the USB cable and take the Pico 2 out of the MCU base. If you solder it in place, the heat will melt the PLA.
2. Slip a short piece of heat-shrink tubing onto each wire first.
3. Put a little solder on both the pin and the end of the wire.
4. Hold the wire against the side of the pin and heat for 1–2 seconds until the solder flows together.
5. Once it has cooled, slide the tubing over the joint and shrink it.

On the sensor board, run the wires out sideways. Pins pointing straight down would hit the desk.

## Wire routing

<img src="../images/en/wiring-route.png" alt="Wire routing, seen from above the stand" width="560">

This is the real unit, with the button cover removed and turned over. It shows the earlier Pico 2 position, without cable holders.

![The real wiring, with the button cover upside down next to the stand](../images/photo-wiring.jpg)

The wire colors in the photo differ from the diagram. The ground wires are also not joined: each button has its own wire back to the Pico 2. All GND pins are connected inside the board, so either way works.

## Before plugging in the USB cable

Check these three things with a multimeter.

- [ ] Pins 36 and 8 are not connected (no short on the power supply)
- [ ] No neighboring pins are connected (pins 3, 8 and 13 are all GND, so they should be connected to each other)
- [ ] Each of pins 9–12 connects to pin 13 only while its button is pressed
