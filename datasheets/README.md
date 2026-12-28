# Datasheets

The PDFs are copyrighted by their makers and TI and u-blox do not allow others to redistribute them, so they are linked here instead of stored. To download all of them into this folder:

```sh
./get_datasheets.sh
```

All links in the script worked on 28 December 2026.

| Part | Document | Used for |
|---|---|---|
| U1 microcontroller, TI MSPM0G3507 | [SLASEX6C, October 2025](https://www.ti.com/lit/ds/symlink/mspm0g3507.pdf) | p. 8 pinout, p. 25 supply range and core capacitor, pp. 32–33 oscillator resistor, pp. 41–42 reference capacitor, p. 76 supply and reset circuit |
| U5 GNSS module, u-blox MAX-M10S | [Data sheet UBX-20035208 R08](https://content.u-blox.com/sites/default/files/MAX-M10S_DataSheet_UBX-20035208.pdf) | p. 11 supply limits, 50 Ω input, antenna supply current |
| U5, same | [Integration manual UBX-20053088](https://content.u-blox.com/sites/default/files/MAX-M10S_IntegrationManual_UBX-20053088.pdf) | p. 29 time pulse and safe boot, p. 73 supply resistance, p. 79 antenna supply circuit, pp. 80–81 layout and grounding, p. 98 antennas and capacitor values |
| U6 motion sensor, ST LSM6DS3TR-C | [DocID030071 Rev 3](https://www.st.com/resource/en/datasheet/lsm6ds3tr-c.pdf) | pp. 18–20 pins, p. 39 I2C address, pp. 45–47 connection example and pull-ups |
| U3 regulator, MaxLinear SPX3819 | [Rev 2.0.5](https://www.maxlinear.com/ds/spx3819.pdf) | p. 2 input range, p. 3 pins, pp. 7–8 output and bypass capacitors |
| U4 USB to serial, WCH CH340E | [Version 3B, copy at SparkFun](https://cdn.sparkfun.com/assets/5/0/a/8/5/CH340DS1.PDF), [WCH page](https://www.wch-ic.com/downloads/CH340DS1_PDF.html) | pp. 3–4 pins and the V3 connection at 3.3 V |
| U2 ESD protection, ST USBLC6-2 | [Data sheet](https://www.st.com/resource/en/datasheet/usblc6-2.pdf) | p. 2 breakdown voltage and capacitance |
| J3 microSD socket, Hirose DM3AT | [Catalogue, copy at Farnell](https://www.farnell.com/datasheets/2691071.pdf) | p. 3 dimensions, card detect switch |
| J1 USB-C socket, GCT USB4105 | [Drawing](https://gct.co/files/drawings/usb4105.pdf), [specification](https://gct.co/files/specs/usb4105-spec.pdf) | land pattern |
| J2 debug connector, Tag-Connect TC2030 | [Data sheet](https://www.tag-connect.com/wp-content/uploads/bsk-pdf-manager/TC2030-CTX_1.pdf) | footprint and pinout |
| x1 crystal, Abracon 3.2 × 2.5 mm | [ABM8G](https://abracon.com/Resonators/ABM8G.pdf) | size and pads. The footprint is named ABM8AIG; its own data sheet link did not work, and the exact crystal is not chosen yet |
| J4 antenna connector, Amphenol 132289 | not linked | the maker's site refuses scripts, so its drawing was **not** checked. The footprint is KiCad's own |
| microSD card | [SD Physical Layer Simplified Specification 6.00](https://www.sdcard.org/downloads/pls/) | p. 21 supply range and 25 MHz clock limit |

## Where the design differs from the datasheets

Most of these reuse a value that is already on the board, to keep the number of different parts low.

| Place | Datasheet suggests | Used here | Effect |
|---|---|---|---|
| MCU supply, C20 | 0.1 µF (with 10 µF) | 470 nF (with 10 µF) | more capacitance, same package |
| MCU reset, R2 and C4 | 47 kΩ and 10 nF | 5.1 kΩ and 470 nF | reset is held longer, about 2.9 ms in simulation |
| **MCU voltage reference, C3** | **1 µF (0.7 to 1.15 µF)** | **470 nF** | **too small: keep the internal reference off, or fit 1 µF** |
| Regulator bypass, C11 | 10 nF | 470 nF | less noise, slower start |
| Motion sensor supply, C14 | 100 nF | 470 nF | more capacitance |
| USB to serial supply, C12 and C13 | 0.1 µF | 470 nF | more capacitance |

These match the datasheet exactly because the value matters: 470 nF on the MCU core supply (C2), 100 kΩ on ROSC (R3, use a 0.1 % part) and 10 nF in the antenna supply (C19).
