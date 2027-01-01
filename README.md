# moon-lamp

A 150 mm moon lamp, designed to play motivation clips when I walk into the room, wake me with light and sound, and flash its LEDs with the music. It runs on an ESP32-S3 and a board I had made after the first hand-soldered version burned its amplifier.

![Board v2, front and back, drawn from the factory files](docs/img/board-v2.png)

> **Status, 1 January 2027: ordered, not yet tested.**
> Board v2 passed its computer checks, but no finished board has been powered on yet. The lamp firmware for its new pins is not written. Please don't order this board expecting a proven design.

## What is here

| Folder | Contents |
|---|---|
| `hardware/kicad` | The board. Open `lamp_v2.kicad_pro` in KiCad |
| `hardware/fab` | Gerbers and drill file, parts list (BOM) and placement file (CPL) in JLCPCB format |
| `docs/paper-check.pdf` | Print at 100 % and push the real modules through the paper before ordering |
| `firmware/esp32_pin_check` | Arduino sketch that tests every ESP32 pin the board uses |
| `tools` | The Python scripts that drew, routed and checked the board |

## The board

48 x 100 mm, 2 layers, all parts on one side. It stands upright inside the lamp, so it has no screw holes.

- **Controller:** ESP32-S3 N16R8 board with 2 x 22 pins, plugged into sockets
- **Sound:** Adafruit 3006 (MAX98357A) amplifier and a 4 ohm speaker
- **Light:** up to 40 addressable LEDs, data lifted to 5 V by a 74AHCT125
- **Sockets for:** 1.83" Waveshare screen, motion sensor, microphone, 3.3 V mini SD module
- **Power:** 12 V adapter through an XL4015 converter set to **5.20 V**, over two thick wires of 10 cm or less

### Pins

| Part | GPIO |
|---|---|
| Screen | DIN 5, CLK 6, CS 7, DC 15, RST 16, BL 17 |
| SD card | CS 10, MOSI 11, CLK 12, MISO 13 |
| LED data | 4 |
| Motion sensor | 9 |
| Amplifier | LRC 38, BCLK 47, DIN 21, mute 48 (HIGH = on) |
| 5 V sense | 8 |
| Microphone | SCK 42, WS 41, SD 40 |

## What failed first

The first lamp was soldered by hand on perfboard. All five parts worked alone, and they worked together too. After I rebuilt it in a compact form, the speaker and amplifier got very hot, even in silence. The amplifier was putting out about 5 V DC whenever the ESP32 sent it clock signals, and during the tests it burned.

I never proved the exact cause. One known way to get DC from this type of amplifier is to lose the LRC clock while the other clock keeps running, so v2 is built to survive that fault:

- two capacitors back to back keep DC away from the speaker
- a mute pin keeps the amplifier off at start
- a resettable fuse limits the amplifier's supply
- LRC moved from GPIO 48 to GPIO 38

In simulation, the old fault now gives one short click instead of heat.

## Why it is built this way

| Choice | Reason |
|---|---|
| 12 V adapter and XL4015 | On a phone charger and thin jumper wires the 5 V line fell to 4.1-4.6 V, and the ESP32 reset on loud songs |
| 3.3 V mini SD module | The common blue SD module needs 5 V and can hang on the ESP32-S3 |
| A plug for every part | The ESP32 and amplifier were soldered in before, so nothing could be swapped |
| 48 mm wide, not 46 | The first outline left one part 0.15 mm from the edge; JLCPCB wants more than 0.3 mm |
| Beat lights from a microphone | The ESP32-S3 can't feed normal Bluetooth speakers |

## Checked so far, by computer only

- KiCad rule check: 0 violations
- Gerbers traced by a second program: 150 pins and 54 connections compared with the makers' pin tables, 0 wrong
- JLCPCB's checker: 0 errors in copper, solder mask and drilling. Its assembly check still marks J1 and H3 as close to the short edges (0.28 and 0.31 mm)
- Power simulated with ngspice for 1000 lamps with random part tolerances: lowest 3.3 V rail 3.15 V at a 5.20 V supply

## Before you power it on

1. Don't run firmware written for other pins. It can put DC on the amplifier output.
2. Check GND, a short between 5 V and 3.3 V, and the polarity at J1.
3. First power-on with the speaker unplugged: the two AMP TEST pads must read about 0 V.
4. Limits for the firmware: volume about 80 %, LEDs about 1.8 A in total, steady white light about 30 %. My rough estimate is 60 °C inside the ball at 60 % white.
5. Keep the amplifier muted when nothing plays.

## Using the files

**Order the board:** upload `hardware/fab/moon-lamp-v2-gerbers.zip` to JLCPCB, then the BOM and CPL for assembly. Check the placement picture yourself, above all D1, C1-C5 and U2. The ESP32, amplifier and SD module are not in the BOM.

**Test an ESP32:** connect nothing but USB, upload `esp32_pin_check.ino`, and open the Serial Monitor at 115200.

**The scripts** are my working files, not a polished tool. `tools/design.py` holds every position and net. They need KiCad's Python module; some also need OpenCV, gerbonara, shapely or ngspice, and some expect output of earlier scripts in the same folder.

## Next

- [ ] Receive the boards and test them
- [ ] Write the lamp firmware for the v2 pins
- [ ] Publish the results, including whatever goes wrong

## Licence

MIT. Use it for anything, and keep the credit to **trueartisan**. It comes without warranty.
