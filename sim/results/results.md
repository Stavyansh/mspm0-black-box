# ngspice results

| Simulation | Measurement | Result | Limit | Where the limit comes from | |
|---|---|---|---|---|---|
| 3.3 V rail during card writes, GPS and MCU load steps | sd_min | 3.27 V | 2.7 to 3.6 V | 2.7 V: lowest supply the SD card and MAX-M10S accept. 3.6 V: their highest | pass |
| 3.3 V rail during card writes, GPS and MCU load steps | sd_max | 3.3 V | 2.7 to 3.6 V | 2.7 V: lowest supply the SD card and MAX-M10S accept. 3.6 V: their highest | pass |
| 3.3 V rail during card writes, GPS and MCU load steps | gps_min | 3.28 V | 2.7 to 3.6 V | 2.7 V: lowest supply the SD card and MAX-M10S accept. 3.6 V: their highest | pass |
| 3.3 V rail during card writes, GPS and MCU load steps | gps_max | 3.3 V | 2.7 to 3.6 V | 2.7 V: lowest supply the SD card and MAX-M10S accept. 3.6 V: their highest | pass |
| 3.3 V rail during card writes, GPS and MCU load steps | mcu_min | 3.28 V | 1.62 to 3.6 V | MSPM0G3507 supply range | pass |
| 3.3 V rail during card writes, GPS and MCU load steps | mcu_max | 3.3 V | 1.62 to 3.6 V | MSPM0G3507 supply range | pass |
| Plugging in USB | vbus_peak | 5.19 V | 4.5 to 6 V | USBLC6-2 breaks down at 6 V or more | pass |
| Plugging in USB | inrush_peak | 3.12 A | 0 to 5 A | own target | pass |
| 16 MHz SD clock: MCU pad and card | hi | 3.3 V | 2.97 to 3.6 V | own target: at least 90 % swing, at most VDD + 0.3 V | pass |
| 16 MHz SD clock: MCU pad and card | lo | -2.33e-06 V | -0.3 to 0.33 V | own target: within 10 % of ground | pass |
| 16 MHz SD clock: MCU pad and card | trise | 1.57 ns | 0 to 5 ns | own target: much shorter than the 31 ns half period | pass |
| Antenna supply network: loss on the RF line | v20 | 3 V | 2.7 to 3.3 V | own target for a 3 V active antenna drawing 20 mA | pass |
| Antenna supply network: loss on the RF line | gain | -0.0259 dB | -0.2 to 0.1 dB | own target at 1575.42 MHz | pass |
| Reset pin at power-up | t_high | 2.89 ms | 1 to 20 ms | own target: well after the supply is valid | pass |
