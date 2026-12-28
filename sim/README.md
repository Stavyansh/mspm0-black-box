# Simulations

## Circuit: ngspice

```sh
python3 sim/run.py
```

Runs the five decks, compares every result with its limit, and writes the plots and [results/results.md](results/results.md). It ends with an error if any limit is missed.

| Deck | Question |
|---|---|
| [rail.cir](rail.cir) | Does 3.3 V stay within limits while the card writes and the GPS and MCU draw current? |
| [inrush.cir](inrush.cir) | Does plugging in USB overshoot enough to harm the parts? |
| [sck.cir](sck.cir) | Is the 16 MHz SD clock clean at the card? |
| [ant.cir](ant.cir) | Does the antenna get enough voltage, and does its supply network disturb the GPS signal? |
| [nrst.cir](nrst.cir) | Is reset held long enough after power-up? |

The regulator, USB cable and pin drivers are generic models, not the makers' own. The track resistances in `rail.cir` are higher than the ones calculated from the finished board, so that deck is slightly pessimistic.

| | | |
|---|---|---|
| ![](results/rail.png) | ![](results/inrush.png) | ![](results/sck.png) |
| ![](results/ant.png) | ![](results/nrst.png) | |

## GPS antenna line: field solver

```sh
sim/gps_line/run.sh
```

1. `slice.py` cuts the area around the line out of the board, keeping the real copper and vias.
2. `settings.py` puts one 50 Ω port on the GPS module's pad and one at the board edge.
3. [gerber2ems](https://github.com/antmicro/gerber2ems) builds the 3D model and [openEMS](https://www.openems.de) solves it.
4. `summary.py` writes [gps_line/results.md](gps_line/results.md) and the plot.

![Reflection against frequency](gps_line/results.png)

**What the model leaves out**

- The SMA connector. Its ground body is a strip of copper at the board edge.
- The 27 nH coil that feeds the antenna. `ant.cir` covers it instead: 0.03 dB loss at the GPS frequency.
- Two via shapes in the normal mesh, which fall between grid lines. The finer mesh includes all vias, and its reflection differs by 1.6 dB.

**How far to trust it.** gerber2ems comes with an example board that Antmicro also measured. Solving that example on the same setup gave:

| Frequency | Reflection, simulated | Reflection, measured |
|---|---|---|
| 500 MHz | −32.9 dB | −23.0 dB |
| 1000 MHz | −21.3 dB | −17.6 dB |
| 1575 MHz | −13.1 dB | −13.9 dB |
| 2000 MHz | −9.1 dB | −6.6 dB |

It agrees within 1 dB at the GPS frequency. Very small reflections come out too optimistic, so read the antenna line result as "well matched", not as an exact figure.
