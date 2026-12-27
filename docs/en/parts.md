# Parts and cost

[日本語](../parts.md) | English

One unit costs **about ¥8,300**. This is an estimate that counts only the material used. It does not include shipping, tools, a 3D printer or a USB cable. All prices and shops are Japanese.

## What to buy

![Parts to buy and the cost per unit](../images/en/bought-parts.png)

**Ad disclosure:** The product names linked in the "Specification" column are Amazon.co.jp affiliate links. As an Amazon Associate, jojonki earns from qualifying purchases.

| Part | Specification | Qty | Per unit | Sold as |
|---|---|---:|---:|---|
| MCU | [Raspberry Pi Pico 2 H](https://link.amazon/B0aubtZ3O) (with pin headers) | 1 | ¥1,320 | [¥1,320](https://www.switch-science.com/products/10257) each |
| Buttons | [QANBA Gravity KS](https://link.amazon/B0gDZ3qvE), 30 mm, snap-in | 4 | ¥3,240 | [¥810](https://store.shopping.yahoo.co.jp/giobear/qanba-gravity-ks-30mm-d03.html) each, plus shipping |
| Sensor board | AS5600, 23 mm square, white, holes in all 4 corners | 1 | ¥375 | Pack of 4, about ¥1,500 |
| Magnet | Ø4 × 2 mm, diametrically magnetized | 1 | — | Comes with the sensor |
| Bearings | 6804RS (20 mm inner × 32 mm outer × 7 mm wide) | 2 | about ¥1,500 * | Pack of 2 |
| Filament | [PLA Plus](https://link.amazon/B09ByRLEJ) or PLA | about 300 g | ¥840 | 1 kg, about ¥2,800 |
| Wire, etc. | Thin wire, solder, heat-shrink tubing, glue | — | about ¥1,000 * | ¥0 if you already have them |
| Total | | | about ¥8,300 | about ¥11,400 if you buy full packs |

- Prices are estimates checked on December 25, 2026, not what was actually paid. Amazon prices differ, so check the linked pages.
- The two items marked * are rough guesses, because no Japanese price could be confirmed.
- You also need a Micro USB cable that carries data. A charge-only cable will not work.
- Tools: a soldering iron, wire cutters and, ideally, a multimeter.

Two parts are easy to get wrong:

- AS5600 sensor boards come in several shapes. The one that fits the pins on the stand is 23.2 mm square, with holes about 15.8 mm apart.
- The magnet must be diametrically magnetized. An ordinary disc magnet, with its poles on the top and bottom faces, cannot be used to read rotation.

## What to print

![The 10 kinds of printed parts and their plate numbers](../images/en/printed-parts.png)

All 13 pieces (10 kinds) are in [djc4omm-v1.3mf](../../models/v1/djc4omm-v1.3mf), arranged on 6 plates. The names inside the file are in Japanese.

| Plate | Parts | Name in the 3MF | Time | Filament |
|---:|---|---|---:|---:|
| 1 | Platter, ring, nut | プラッター、リング、ナット | 2 h 3 min | 75 g |
| 2 | Platter base | プラッター受け | 2 h 5 min | 83 g |
| 3 | Grip plate | 溝プレート | 58 min | 18 g |
| 4 | Stand | スタンド | 1 h 34 min | 48 g |
| 5 | Button cover, button base | ボタンカバー、ボタン台 | 1 h 40 min | 64 g |
| 6 | MCU base, 4 cable holders | マイコン台、ケーブルホルダー | 33 min | 10 g |
| | Total | | about 8 h 52 min | 297 g |

Settings: Bambu Lab P1S, 0.4 mm nozzle, PLA, 0.2 mm layers, 4 walls, 5 top and 5 bottom layers, 20% infill, no supports.

The parts are already in their printing orientation, so print them without rotating them.

If you use a different printer, print the ring and other small parts from plate 1 first and check how they fit. The mating dimensions are in the [design notes](design.md#fits).
