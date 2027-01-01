![A glowing moon behind the moon-lamp circuit board](docs/img/hero.png)

# moon-lamp

A 150 mm moon lamp, designed to play motivation clips when I walk into the room, wake me with light and sound, and flash its LEDs with the music. My first one burned. This is the second, on a circuit board made for it.

> **Status, 1 January 2027: boards ordered, not yet tested.** The pictures are computer renders based on the design files, not photos. The lamp firmware for this board is not written yet, so please don't order it expecting a proven design.

## Inside the ball

![Cutaway of the lamp: board, speaker, 40 LEDs, motion sensor, microphone, screen and 5 V converter](docs/img/inside.png)

Everything is planned to go in through a 52 mm hole at the bottom. The ball doubles as the speaker's box.

## How it works

![Motion sensor, microphone and SD card feed the ESP32-S3, which drives the speaker, the LEDs and the screen](docs/img/how.png)

## The first one burned

I soldered version 1 by hand. Every part worked, until the speaker and amplifier got very hot in complete silence. The amplifier was putting out about 5 V DC whenever the ESP32 sent it clock signals. During the tests it went up in smoke.

![Version 1 sent a constant 5 V to the speaker. In version 2 two capacitors block it, with a fuse and a mute pin as backup](docs/img/fault.png)

I never proved the exact cause. Losing the LRC clock while the other clock runs is one known way to get DC out of this type of amplifier. So version 2 is built to survive the fault, whatever starts it: two capacitors back to back, a mute pin and a resettable fuse.

## The board

![Exploded view of board v2 with the ESP32, amplifier and SD module lifted out of their sockets](docs/img/exploded.png)

**48 x 100 mm, 2 layers, every part on one side.** In version 1 the modules were soldered in for good. Here the ESP32, amplifier and SD card lift out, and every sensor has its own socket.

- **Brain:** ESP32-S3 N16R8 board, 2 x 22 pins
- **Sound:** Adafruit 3006 (MAX98357A) amplifier, 4 ohm speaker
- **Light:** up to 40 addressable LEDs, data lifted to 5 V by a 74AHCT125
- **Power:** 12 V adapter through an XL4015 converter set to **5.20 V**, over two thick wires of 10 cm or less

<details>
<summary><b>Front and back of the bare board</b></summary>

![Board v2, front and back, drawn from the factory files](docs/img/board-v2.png)

</details>

<details>
<summary><b>Pin map</b></summary>

| Part | GPIO |
|---|---|
| Screen | DIN 5, CLK 6, CS 7, DC 15, RST 16, BL 17 |
| SD card | CS 10, MOSI 11, CLK 12, MISO 13 |
| LED data | 4 |
| Motion sensor | 9 |
| Amplifier | LRC 38, BCLK 47, DIN 21, mute 48 (HIGH = on) |
| 5 V sense | 8 |
| Microphone | SCK 42, WS 41, SD 40 |

</details>

<details>
<summary><b>Why it is built this way</b></summary>

| Choice | Reason |
|---|---|
| 12 V adapter and XL4015 | On a phone charger and thin jumper wires the 5 V line fell to 4.1-4.6 V, and the ESP32 reset on loud songs |
| 3.3 V mini SD module | The common blue SD module needs 5 V and can hang on the ESP32-S3 |
| A plug for every part | The ESP32 and amplifier were soldered in before, so nothing could be swapped |
| 48 mm wide, not 46 | The first outline left one part 0.15 mm from the edge; JLCPCB wants more than 0.3 mm |
| Beat lights from a microphone | The ESP32-S3 can't feed normal Bluetooth speakers |

</details>

<details>
<summary><b>What has been checked, by computer only</b></summary>

- KiCad rule check: 0 violations
- Gerbers traced by a second program: 150 pins and 54 connections compared with the makers' pin tables, 0 wrong
- JLCPCB's checker: 0 errors in copper, solder mask and drilling. Its assembly check still marks J1 and H3 as close to the short edges (0.28 and 0.31 mm)
- Power simulated with ngspice for 1000 lamps with random part tolerances: lowest 3.3 V rail 3.15 V at a 5.20 V supply

</details>

## Before you power it on

1. Don't run firmware written for other pins. It can put DC on the amplifier output.
2. Check GND, a short between 5 V and 3.3 V, and the polarity at J1.
3. First power-on with the speaker unplugged: the two AMP TEST pads must read about 0 V.
4. Limits for the firmware: volume about 80 %, LEDs about 1.8 A in total, steady white light about 30 %. My rough estimate is 60 °C inside the ball at 60 % white.
5. Keep the amplifier muted when nothing plays.

## Build it yourself

| Folder | Contents |
|---|---|
| `hardware/kicad` | The board. Open `lamp_v2.kicad_pro` in KiCad |
| `hardware/fab` | Gerbers and drill file, parts list (BOM) and placement file (CPL) in JLCPCB format |
| `docs/paper-check.pdf` | Print at 100 % and push the real modules through the paper before ordering |
| `firmware/esp32_pin_check` | Arduino sketch that tests every ESP32 pin the board uses |
| `tools` | The Python scripts that drew, routed and checked the board |

**Order the board:** upload `hardware/fab/moon-lamp-v2-gerbers.zip` to JLCPCB, then the BOM and CPL for assembly. Check the placement picture yourself, above all D1, C1-C5 and U2. The ESP32, amplifier and SD module are not in the BOM.

**Test an ESP32:** connect nothing but USB, upload `esp32_pin_check.ino`, and open the Serial Monitor at 115200.

**The scripts** are my working files, not a polished tool. `tools/design.py` holds every position and net. They need KiCad's Python module; some also need OpenCV, gerbonara, shapely or ngspice, and some expect output of earlier scripts in the same folder.

## Next

- [x] Design the board and check it by computer
- [x] Order it
- [ ] Receive the boards and test them
- [ ] Write the lamp firmware for the v2 pins
- [ ] Publish the results with real photos, including whatever goes wrong

## Licence

MIT. Use it for anything, and keep the credit to **trueartisan**. It comes without warranty.
