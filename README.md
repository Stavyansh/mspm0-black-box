# MSPM0 black box

A 48 × 40 mm, 2-layer board that records how a robot moved. An accelerometer and gyroscope capture the motion, a GPS module adds position and exact time, and everything is written to a microSD card. If an autonomous robot crashes or misbehaves, the card shows what it was doing.

**This is a design study: the board has not been manufactured and there is no firmware.** The checks and simulations below are real and can be repeated, but no hardware has been measured.

![3D view of the board](images/board.png)

## What is on it

```mermaid
flowchart LR
  USB[USB-C<br/>5 V + data] --> ESD[USBLC6-2<br/>ESD protection]
  ESD --> LDO[SPX3819<br/>3.3 V regulator]
  ESD --> UART[CH340E<br/>USB to serial]
  UART <-->|UART0| MCU[MSPM0G3507<br/>Arm Cortex-M0+]
  IMU[LSM6DS3TR-C<br/>accelerometer + gyro] <-->|I2C + 2 interrupts| MCU
  MCU <-->|SPI| SD[microSD]
  GPS[MAX-M10S<br/>GNSS receiver] <-->|UART1 + 1 pulse per second| MCU
  SMA[SMA<br/>active antenna] --> GPS
  SWD[Tag-Connect SWD] <--> MCU
```

- **Power and data over one USB-C cable.** The LED shows serial traffic.
- **Active GPS antenna support.** The antenna gets about 3 V through the signal cable.
- **Five test points:** 5 V, 3.3 V, GND, reset and bootloader entry.
- **No battery.** The board records only while USB power is present.

| What | Where |
|---|---|
| Schematic | [PDF](images/schematic.pdf), [main sheet](images/schematic-1.png), [peripherals sheet](images/schematic-2.png) |
| Board | [top](images/top.png), [bottom](images/bottom.png), [copper layers](images/copper.png) |
| Gerbers | [mspm0-black-box-gerbers.zip](fabrication/mspm0-black-box-gerbers.zip), see [board settings](#gerbers) |
| Parts | [bom.csv](bom.csv): 20 different parts |
| Datasheets | [datasheets/](datasheets/README.md): every document, with links and the pages used |
| Simulations | [sim/](sim/README.md) |
| Layout and checking tools | [tools/](tools/README.md) |

Open `MSPM0.kicad_pro` in KiCad 10.

## Layout

![Both copper layers](images/copper.png)

*Left: top copper. Right: bottom copper, seen through the board.*

Two layers are enough here because the bottom is almost all ground: one connected piece covering 87 % of the board, with only short crossings cut into it. The fast and sensitive signals keep that ground directly beneath them for their return current. Slower ones cross the cuts, at worst for 6.9 mm in total (GPS serial line, [all nets](reports/layout-audit.txt)).

- **SD clock:** 10.8 mm, top layer only, no vias, ground beneath all but 0.04 mm of it.
- **Crystal:** top layer only, ground beneath all of both tracks.
- **GPS antenna line:** 1.3 mm wide for 50 Ω, straight from the module to the connector, fenced with ground vias.
- **Power tracks:** 5 V runs at 0.6 mm from the USB connector to the regulator, and the 3.3 V main track is 0.5 mm. Branches narrow to 0.2 mm near the chips, because their pins are too close together for a wide track. No part has more than 5 mm of narrow track in its supply path, so this adds little resistance: the worst calculated drop on 3.3 V is 9.5 mV.
- **Capacitors:** the 470 nF ones sit 0.8 to 1.3 mm from the chip pins they serve in most places ([all distances](reports/cap-distances.txt)).
- **Motion sensor:** 23 mm from the regulator, the main heat source.
- **Connectors:** USB-C and SMA are each centred on their edge.

## How it was optimised

The board was placed and routed by a search program written for it ([tools/layout](tools/README.md)):

1. **Place.** Simulated annealing moves the parts to shorten tracks, avoid crossings, keep capacitors at their pins, and keep heat and the SD clock away from sensitive parts.
2. **Route.** A grid router connects everything, then gives the result a score. Bottom-layer track costs three times as much as top-layer track, and signals without ground beneath them cost the most.
3. **Repeat.** The best layouts are changed slightly and tried again. Each placement is judged by its actual routing, not by estimated track length.
4. **Choose.** The finalists are built as real KiCad boards and ranked using KiCad's own design rule check.

The first complete version was measured, its weak points were listed, and the search was run again:

| | First version | This version |
|---|---|---|
| Size | 52 × 38 mm | **48 × 40 mm** |
| Worst voltage drop on the 3.3 V tracks | 23.3 mV | **9.5 mV** |
| SD clock length | 12.5 mm | **10.8 mm** |
| SD clock without ground beneath | 0.15 mm | **0.04 mm** |
| Ground vias | 160 | **185** |
| Board area with bottom ground | 88 % | 87 % |
| Track on the bottom layer | **102 mm** | 124 mm |
| Signal and power vias | **43** | 47 |
| Part labels hidden | 8 | **0** |
| Test points | 18 | 5 (only the useful ones) |

The smaller size and centred connectors cost some extra bottom-layer track and four vias.

**Fewer different parts.** Values were reused wherever the circuit allows it: 12 capacitors are 470 nF, 12 resistors are 5.1 kΩ and 5 capacitors are 10 µF. The [datasheet list](datasheets/README.md#where-the-design-differs-from-the-datasheets) shows every place where this differs from the manufacturer's suggested value.

## Checks

| Check | Result |
|---|---|
| KiCad design rules, unrouted connections, match with the schematic | 0, 0 and 0 problems |
| KiCad electrical rules | 1 known false alarm, 3 warnings ¹ |
| Independent route check | pass: 226 pins, 77 nets |
| Gerber and drill files, read back and compared with the schematic | pass: 77 nets, no shorts or breaks |

¹ The CH340E symbol marks its V3 pin as a power output. At 3.3 V that pin must be tied to the supply (CH340 datasheet, p. 4), so KiCad reports two outputs joined together.

The route check ([verify_routes.py](tools/verify_routes.py), [report](reports/route-report.md)) ignores the net names stored in the board. It works out what is connected from the copper shapes alone and compares that with the schematic. It repeats this with all copper slightly thinner and slightly fatter, to catch joints and gaps that only just work. It also tests itself: it found all 25 cuts and all 25 bridges planted in copies of the copper.

## Simulations

**Circuit (ngspice).** All limits met ([table with limits](sim/results/results.md)):

| | Result |
|---|---|
| 3.3 V supply during card writes and GPS load | 3.27 to 3.30 V |
| Highest input voltage when USB is plugged in | 5.19 V |
| SD clock at the card, 16 MHz | 0 to 3.30 V, no overshoot, 1.6 ns rise |
| Antenna supply at 20 mA | 3.00 V |
| Reset released after power-up | 2.9 ms |

![3.3 V supply during load steps](sim/results/rail.png)

**GPS antenna line (openEMS field solver, through gerber2ems).** The real copper around the line was cut out of the board and simulated in 3D:

| Case | Power reflected at 1575.42 MHz | Impedance seen by the module |
|---|---|---|
| Nominal board | 0.27 % (−25.8 dB) | 54 Ω |
| Same, finer mesh | 0.18 % (−27.4 dB) | 53 Ω |
| Board material and thickness varied | 0.17 to 0.38 % | 54 to 55 Ω |

![Reflection on the antenna line](sim/gps_line/results.png)

Less than 0.4 % of the signal power is reflected in every case, so the line is well matched to 50 Ω.

## What is not proven

- **Nothing has been built or measured.** That includes GPS reception, the 50 Ω line and USB behaviour.
- **The circuit simulations use generic models** for the regulator, USB cable and pin drivers. They are estimates.
- **The field solver covers only the board copper.** The SMA connector and the 27 nH antenna supply coil are not in that model.
- **The internal voltage reference must stay off as drawn.** C3 is 470 nF, but TI asks for 0.7 to 1.15 µF on VREF+ (data sheet p. 41). Fit 1 µF before using it.
- **The antenna supply has no short-circuit shutdown.** Only a 10 Ω resistor limits the current.

**Firmware rule:** never drive PB14 low while the GPS module starts. Its time pulse pin also selects safe boot mode (u-blox integration manual, p. 29).

## Gerbers

[fabrication/mspm0-black-box-gerbers.zip](fabrication/mspm0-black-box-gerbers.zip) holds copper, solder mask, paste, silkscreen and outline for both sides, plus separate drill files for plated and unplated holes. No board has been ordered from these files.

| Setting | Value |
|---|---|
| Layers, size | 2, 48.1 × 40.1 mm |
| Material | FR-4, 1.6 mm thick (the 50 Ω antenna line depends on this) |
| Copper | 35 µm (1 oz) |
| Smallest track and via | 0.2 mm track, 0.3 mm hole in a 0.6 mm pad |
| Smallest gap | 0.15 mm, between neighbouring pads of the CH340E and the motion sensor |
| Slots | four plated 0.6 mm slots for the USB-C connector |
| Vias | covered by solder mask |

## Repeat it

```sh
python3 tools/verify_routes.py MSPM0.kicad_pcb   # route check
python3 sim/run.py                               # all circuit simulations
sim/gps_line/run.sh                              # antenna line, needs Docker
tools/layout/build.sh                            # rebuild the board and check it
tools/render.sh                                  # the 3D pictures in images/
datasheets/get_datasheets.sh                     # download the datasheets
```

Needs KiCad 10, ngspice, a C++ compiler, and Python with numpy, shapely and matplotlib.

## Credits

- [KiCad](https://www.kicad.org) and its symbol, footprint and 3D model libraries (CC-BY-SA 4.0 with the KiCad library exception).
- MSPM0G3507 symbol: imported from LCSC part [C22362630](https://www.lcsc.com/datasheet/C22362630.pdf), all 48 pins checked against TI's data sheet (pp. 8 and 11–22).
- [gerber2ems](https://github.com/antmicro/gerber2ems) by Antmicro and [openEMS](https://www.openems.de), used for the antenna line.
- [ngspice](https://ngspice.sourceforge.io) for the circuit simulations.

The files made for this project are under the [MIT licence](LICENSE).
