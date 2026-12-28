"""Write simulation.json for gerber2ems: python3 settings.py OUTDIR [normal|fine]

Port 1 sits on the GPS module pad, port 2 on the SMA pad at the board edge, both 50 ohm. Sizes in micrometres."""

import json
import sys

out, mesh = sys.argv[1], (sys.argv[2:] or ["normal"])[0]
near, across, far, layers = {"normal": (50, 150, 300, 10), "fine": (40, 100, 220, 14)}[mesh]
port = {"impedance": 50, "layer": 0, "plane": 1}
config = {
    "format_version": "1.2",
    "frequency": {"start": 2e8, "stop": 4e9},
    "pixel_size": 5,
    "max_steps": 300000,
    "via": {"plating_thickness": 25, "filling_epsilon": 1},
    "grid": {
        "inter_layers": layers,
        "optimal": near,
        "diagonal": near,
        "perpendicular": across,
        "max": far,
        "margin": {"xy": 2500, "z": 4000, "from_trace": False},
    },
    "ports": [
        {"width": 800, "length": 1800, "excite": True, **port},
        {"width": 1500, "length": 2000, "excite": False, **port},
    ],
    "traces": [{"start": 0, "stop": 1, "name": "GPS_RF", "nets": ["/Peripherals/GPS_RF"]}],
}
json.dump(config, open(f"{out}/simulation.json", "w"), indent=1)
