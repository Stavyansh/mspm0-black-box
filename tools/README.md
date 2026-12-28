# Layout and checking tools

Written for this board. They use KiCad's own Python module (`pcbnew`) and `kicad-cli`.

## Checks

| Tool | What it does |
|---|---|
| [verify_routes.py](verify_routes.py) `BOARD.kicad_pcb` | checks every connection from the copper shapes alone, then tests itself with planted faults |
| [audit.py](audit.py) `FOLDER` | per net: length on each layer, vias, distance to the nearest ground via, length without ground beneath |
| [ir_drop.py](ir_drop.py) `FOLDER` | voltage drop on the supply tracks |
| [cap_distance.py](cap_distance.py) `FOLDER` | distance from each capacitor to the chip pin it serves |
| [drc.py](drc.py) `FOLDER` | refills the ground areas, **saves the board**, and runs KiCad's design rule check |

The latest output is in [reports/](../reports).

[render.sh](render.sh) makes the 3D pictures in [images/](../images). The board colour comes from [render-config/](render-config), not from the board file.

## Placement and routing search

| File in `layout/` | What it does |
|---|---|
| `extract.py`, `netlist.py` | read part sizes, pads and connections from the KiCad project |
| `place.cpp` | places the parts by simulated annealing |
| `route.cpp` | routes a placement on a 0.1 mm grid and gives it a score |
| `evolve.py` | repeats both, keeping and varying the best layouts |
| `rank.py`, `ground_stubs.py` | build the finalists as KiCad boards and rank them |
| `build_board.py` | writes the KiCad board: tracks, vias, ground areas and labels |
| `final/` | placement and routes of the board in this repository |

The router's score, lower is better:

```
top-layer length + 3 × bottom-layer length + 2 × vias + 2 × SD clock length
+ 40 × signal length without ground beneath (weighted by net)
+ 2000 for each net that is not fully connected
```

`evolve.py` adds the placer's terms: capacitor distances and the keep-away zones around the antenna line, the regulator and the motion sensor.

```sh
cd layout
./build.sh                                          # rebuild the board from final/ and check it
./search.sh search_1 48 40 300 final/placement.txt  # search for 5 minutes, starting from the final layout
```
