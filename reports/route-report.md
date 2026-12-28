# Route report: MSPM0

Every net, checked from copper shapes against the schematic. Lengths and gaps in mm.

| Net | Pins | Result | F.Cu | B.Cu | Vias | Narrowest track | Smallest gap to other copper |
|---|---|---|---|---|---|---|---|
| +1V35 | 2 | ok | 1.5 | 0.0 | 0 | 0.30 | 0.20 (unconnected-(U1-PA27{slash}RTC_OUT{slash}A0_0-Pad47)) |
| +3V3 | 30 | ok | 99.7 | 10.8 | 8 | 0.20 | 0.15 (/INT2_IMU) |
| +VBUS | 8 | ok | 9.9 | 11.2 | 3 | 0.30 | 0.20 (/USBCC2) |
| +VBUSF | 5 | ok | 7.9 | 0.0 | 0 | 0.60 | 0.20 (GND) |
| /BSL_INVOKE | 3 | ok | 7.7 | 0.0 | 0 | 0.20 | 0.20 (/SD_MOSI) |
| /GPS_PPS | 2 | ok | 8.1 | 7.0 | 2 | 0.20 | 0.20 (/SWCLK) |
| /HFXIN | 3 | ok | 7.1 | 0.0 | 0 | 0.20 | 0.20 (/HFXOUT) |
| /HFXOUT | 3 | ok | 6.7 | 0.0 | 0 | 0.20 | 0.20 (/HFXIN) |
| /INT1_IMU | 2 | ok | 2.0 | 6.0 | 2 | 0.20 | 0.15 (GND) |
| /INT2_IMU | 2 | ok | 6.0 | 0.0 | 0 | 0.20 | 0.15 (+3V3) |
| /NRST | 5 | ok | 22.4 | 0.0 | 0 | 0.20 | 0.20 (unconnected-(U1-PA28-Pad3)) |
| /Peripherals/GPS_RF | 3 | ok | 7.3 | 0.0 | 0 | 0.25 | 0.20 (GND) |
| /ROSC | 2 | ok | 1.8 | 0.0 | 0 | 0.20 | 0.20 (GND) |
| /SCL_IMU | 3 | ok | 3.5 | 0.0 | 0 | 0.20 | 0.15 (+3V3) |
| /SDA_IMU | 3 | ok | 12.0 | 1.3 | 2 | 0.20 | 0.15 (/SCL_IMU) |
| /SD_CS | 3 | ok | 9.1 | 10.5 | 2 | 0.20 | 0.20 (+3V3) |
| /SD_DET | 2 | ok | 11.8 | 11.1 | 4 | 0.20 | 0.20 (/SD_CS) |
| /SD_MISO | 3 | ok | 10.2 | 0.0 | 0 | 0.20 | 0.20 (+3V3) |
| /SD_MOSI | 3 | ok | 14.7 | 5.9 | 4 | 0.20 | 0.20 (/BSL_INVOKE) |
| /SD_SCK | 2 | ok | 10.8 | 0.0 | 0 | 0.20 | 0.20 (/SD_MISO) |
| /SWCLK | 2 | ok | 9.6 | 9.5 | 2 | 0.20 | 0.20 (/GPS_PPS) |
| /SWDIO | 2 | ok | 9.6 | 5.9 | 4 | 0.20 | 0.20 (/BSL_INVOKE) |
| /UART0CTS | 2 | ok | 2.5 | 9.1 | 2 | 0.20 | 0.15 (/UART0RTS) |
| /UART0RTS | 2 | ok | 3.6 | 9.0 | 2 | 0.20 | 0.15 (/UART0CTS) |
| /UART0RX | 2 | ok | 4.3 | 3.2 | 2 | 0.20 | 0.15 (+3V3) |
| /UART0TX | 2 | ok | 2.9 | 5.5 | 2 | 0.20 | 0.15 (+3V3) |
| /UART1RX | 2 | ok | 8.1 | 6.3 | 2 | 0.20 | 0.20 (/GPS_PPS) |
| /UART1TX | 2 | ok | 7.4 | 11.2 | 4 | 0.20 | 0.20 (/UART0CTS) |
| /USBCC1 | 2 | ok | 6.0 | 0.0 | 0 | 0.20 | 0.20 (/USBCD-) |
| /USBCC2 | 2 | ok | 5.9 | 0.0 | 0 | 0.20 | 0.20 (+VBUS) |
| /USBCD+ | 3 | ok | 4.5 | 0.0 | 0 | 0.20 | 0.20 (/USBCD-) |
| /USBCD- | 3 | ok | 5.4 | 0.0 | 0 | 0.20 | 0.20 (/USBCC1) |
| /USBD+ | 2 | ok | 4.1 | 0.0 | 0 | 0.20 | 0.15 (/USBD-) |
| /USBD- | 2 | ok | 5.1 | 0.0 | 0 | 0.20 | 0.15 (/USBD+) |
| /VREF+ | 2 | ok | 1.8 | 0.0 | 0 | 0.25 | 0.20 (unconnected-(U1-PA24{slash}A0_3-Pad44)) |
| /VREF- | 3 | ok | 3.3 | 0.0 | 0 | 0.25 | 0.20 (/SD_CS) |
| GND | 54 | ok | 35.4 | 0.0 | 185 | 0.20 | 0.15 (/INT1_IMU) |
| Net-(C19-Pad1) | 3 | ok | 4.1 | 0.0 | 0 | 0.20 | 0.20 (GND) |
| Net-(D1-A) | 2 | ok | 1.1 | 0.0 | 0 | 0.20 | 0.20 (+3V3) |
| Net-(J3-DAT1) | 2 | ok | 11.0 | 0.0 | 0 | 0.20 | 0.20 (+3V3) |
| Net-(J3-DAT2) | 2 | ok | 6.4 | 0.0 | 0 | 0.20 | 0.20 (GND) |
| Net-(U3-BP) | 2 | ok | 1.1 | 0.0 | 0 | 0.20 | 0.20 (GND) |
| Net-(U4-TNOW) | 2 | ok | 8.0 | 0.0 | 0 | 0.20 | 0.15 (+3V3) |
| Net-(U5-VCC_RF) | 2 | ok | 3.3 | 0.0 | 0 | 0.20 | 0.20 (GND) |
