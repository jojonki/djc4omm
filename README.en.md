# djc4omm

[日本語](README.md) | English

An **unofficial**, homemade controller for the DJ rhythm game [One More Mix](https://onemoremix.com/). It has one platter and four buttons, and connects to a PC with a single USB cable.

> [!IMPORTANT]
> **This is an unofficial personal project.** It is not provided or endorsed by the developer or publisher of One More Mix.

| | v1 | v2 |
|---|---|---|
| Status | **Finished.** Built and confirmed working | **Prototype.** Not yet tested fully assembled |
| Platter | 150 mm in diameter | 120 mm in diameter |
| Width × depth × height | About 166 × 215 × 41 mm | About 182 × 168 × 39 mm |
| Button layout | Four in front of the platter | Two on each side at the front |
| Printing | About 300 g, 8 h 52 min | About 227 g, 7 h 1 min |
| How to build | [Further down this page](#how-to-build-it) | [About v2](docs/en/v2.md), [assembly](docs/en/v2-assembly.md) |

Both use the same firmware and pin assignments.

## v2 (prototype)

![Render of v2](docs/images/v2-hero.jpg)

A smaller platter and a thinner body, with the Pico 2 and wiring inside the button cover. Every step of the [assembly guide](docs/en/v2-assembly.md) is illustrated.

## v1

![The finished djc4omm v1](docs/images/photo-hero.jpg)

![Top view with dimensions](docs/images/en/top.png)

This is what it looks like inside with the platter removed. On the right is the platter, upside down. The photo shows the earlier Pico 2 position; it now [fits inside the stand](docs/en/assembly.md#3-attach-the-pico-2).

![Stand, Pico 2, sensor board and buttons, with the platter upside down](docs/images/photo-inside.jpg)

| | |
|---|---|
| Platter | 150 mm in diameter. Spinning it moves the mouse left and right |
| Buttons | 30 mm × 4. They act as the D, F, J and K keys |
| Connection | One USB cable. No special driver needed |
| Size | About 166 (W) × 215 (D) × 41 (H) mm, not counting the cable |
| Cost | About ¥8,300 per unit in Japan ([breakdown](docs/en/parts.md)) |
| Printing | 13 pieces of 10 kinds, about 8 h 52 min, about 300 g. No supports |
| Status | Built and confirmed working (2026-12-25). The new MCU base and the cable holders were added on 2026-12-27 and have not been printed yet |

### How to build it

1. [Parts and cost](docs/en/parts.md): what to buy and what to print
2. [Wiring](docs/en/wiring.md): connections and soldering
3. [Firmware](firmware/README.en.md): flashing and tuning the Pico 2
4. [Assembly](docs/en/assembly.md): six steps

The dimensions, and the reasons behind them, are in the [design notes](docs/en/design.md).

### Part names

![Exploded view with part names](docs/images/en/parts.png)

## Files

```
models/v1/
  djc4omm-v1.3mf   Print file. Opens directly in Bambu Studio (6 plates)
  stl/             STL for each part
  cad/             Source models (OpenSCAD)
models/v2/
  djc4omm-v2.3mf   Print file (2 plates)
  stl/             STL for each part. The ring and nut are shared with v1
  cad/             Source models (OpenSCAD, and SolidCraft for the MCU base)
firmware/          Program for the Pico 2 (shared by v1 and v2)
docs/              Guides and figures (English in docs/en/)
tools/             Scripts that rebuild the STLs, 3MF and figures
```

### Rebuilding

To change a v1 dimension, edit the files in `models/v1/cad/`, then run these commands in order. They use macOS, Bambu Studio, Node.js and uv. The wiring figures also need Google Chrome.

```sh
(cd tools && npm install && node export-stl.mjs)     # CAD → STL
uv run --python 3.12 tools/build.py --bambu          # Check for interference and more, then build the 3MF
uv run --python 3.12 tools/figures.py --en           # Assembly and part figures
python3 tools/wiring.py --en                         # Wiring figures (checked against the pins in the firmware)
```

Without `--en`, the last two commands draw the Japanese figures. Commands for v2 are on the [v2 page](docs/en/v2.md#rebuilding). Comments in the source files are in Japanese.

## License

The code, CAD, print files, documents and figures are released under the [MIT License](LICENSE). `firmware/lib/adafruit_hid` is by Adafruit and is covered by [its own license](firmware/lib/adafruit_hid/LICENSE) (also MIT).
