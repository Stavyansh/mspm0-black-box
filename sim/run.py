#!/usr/bin/env python3
"""Run every ngspice deck in this folder, check the results against limits and draw the plots.

    python3 sim/run.py        needs ngspice, numpy and matplotlib; exit code 0 = all limits met

The regulator, USB cable and pin drivers are generic models, so a pass is an estimate, not a measurement."""

import re
import subprocess
import sys
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
RAIL = "2.7 V: lowest supply the SD card and MAX-M10S accept. 3.6 V: their highest"
# deck: (title, vectors to plot, time or frequency scale, axis labels, {measurement: (low, high, unit, why)})
DECKS = {
    "rail": (
        "3.3 V rail during card writes, GPS and MCU load steps",
        ["v(sd)", "v(gps)", "v(mcu)"],
        (1e3, "Time (ms)", "Voltage (V)"),
        {
            "sd_min": (2.7, 3.6, "V", RAIL),
            "sd_max": (2.7, 3.6, "V", RAIL),
            "gps_min": (2.7, 3.6, "V", RAIL),
            "gps_max": (2.7, 3.6, "V", RAIL),
            "mcu_min": (1.62, 3.6, "V", "MSPM0G3507 supply range"),
            "mcu_max": (1.62, 3.6, "V", "MSPM0G3507 supply range"),
        },
    ),
    "inrush": (
        "Plugging in USB",
        ["v(vf)", "i(lcbl)"],
        (1e6, "Time (µs)", "Voltage (V), current (A)"),
        {"vbus_peak": (4.5, 6.0, "V", "USBLC6-2 breaks down at 6 V or more"), "inrush_peak": (0, 5, "A", "own target")},
    ),
    "sck": (
        "16 MHz SD clock: MCU pad and card",
        ["v(a)", "v(b)"],
        (1e9, "Time (ns)", "Voltage (V)"),
        {
            "hi": (2.97, 3.6, "V", "own target: at least 90 % swing, at most VDD + 0.3 V"),
            "lo": (-0.3, 0.33, "V", "own target: within 10 % of ground"),
            "trise": (0, 5e-9, "s", "own target: much shorter than the 31 ns half period"),
        },
    ),
    "ant": (
        "Antenna supply network: loss on the RF line",
        ["vdb(rfl)"],
        (1e-9, "Frequency (GHz)", "Gain (dB)"),
        {
            "v20": (2.7, 3.3, "V", "own target for a 3 V active antenna drawing 20 mA"),
            "gain": (-0.2, 0.1, "dB", "own target at 1575.42 MHz"),
        },
    ),
    "nrst": (
        "Reset pin at power-up",
        ["v(vdd)", "v(nrst)"],
        (1e3, "Time (ms)", "Voltage (V)"),
        {"t_high": (1e-3, 20e-3, "s", "own target: well after the supply is valid")},
    ),
}


NAMES = {
    "v(sd)": "SD card",
    "v(gps)": "GPS module",
    "v(mcu)": "MCU",
    "v(vf)": "voltage at the regulator input",
    "i(lcbl)": "cable current",
    "v(a)": "at the MCU pin",
    "v(b)": "at the card",
    "v(vdd)": "3.3 V supply",
    "v(nrst)": "reset pin",
    "vdb(rfl)": "gain",
}


def main():
    OUT.mkdir(exist_ok=True)
    rows, ok = [], True
    for deck, (title, vectors, (scale, xl, yl), limits) in DECKS.items():
        with tempfile.TemporaryDirectory() as d:
            text = (HERE / f"{deck}.cir").read_text()
            text = text.replace("\nquit", f"\nset wr_singlescale\nwrdata {d}/w {' '.join(vectors)}\nquit", 1)
            Path(d, "x.cir").write_text(text)
            log = subprocess.run(["ngspice", "-b", f"{d}/x.cir"], capture_output=True, text=True).stdout
            data = np.loadtxt(f"{d}/w")
        for name, (lo, hi, unit, why) in limits.items():
            m = re.search(rf"^{name}\s*=\s*(\S+)", log, re.M)
            value = float(m[1]) if m else float("nan")
            good = lo <= value <= hi
            ok &= good
            s, u = (1e9, "ns") if unit == "s" and hi < 1e-6 else (1e3, "ms") if unit == "s" else (1, unit)
            rows.append(
                (title, name, f"{value * s:.3g} {u}", f"{lo * s:g} to {hi * s:g} {u}", why, "pass" if good else "FAIL")
            )
        fig, ax = plt.subplots(figsize=(7, 3.4))
        for k, v in enumerate(vectors, 1):
            ax.plot(data[:, 0] * scale, data[:, k], label=NAMES[v])
        ax.set(title=title, xlabel=xl, ylabel=yl)
        ax.grid(alpha=0.3)
        if len(vectors) > 1:
            ax.legend()
        fig.tight_layout()
        fig.savefig(OUT / f"{deck}.png", dpi=130)
        plt.close(fig)
    table = [
        "| Simulation | Measurement | Result | Limit | Where the limit comes from | |",
        "|---|---|---|---|---|---|",
    ]
    table += ["| " + " | ".join(r) + " |" for r in rows]
    (OUT / "results.md").write_text("# ngspice results\n\n" + "\n".join(table) + "\n")
    print("\n".join(table))
    print("ALL PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
