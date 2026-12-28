"""Collect the gerber2ems results in runs/ into results.md and results.png."""
from math import log10
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
GPS = 1575.42  # MHz, GPS L1
CASES = {
    "er4.4_h1.6": "Nominal: εr 4.4, 1.6 mm",
    "er4.4_h1.6_fine": "Nominal, finer mesh",
    "er4.2_h1.6": "εr 4.2",
    "er4.6_h1.6": "εr 4.6",
    "er4.4_h1.5": "1.5 mm board",
}


def db(x):
    return 20 * log10(x)


rows = []
fig, ax = plt.subplots(figsize=(7, 3.6))
for name, label in CASES.items():
    f = HERE / "runs" / name / "ems" / "results" / "Port_0_data.csv"
    if not f.exists():
        print("missing", name)
        continue
    d = np.loadtxt(f, delimiter=",", skiprows=1)
    freq, s11, s21, z = d[:, 0], d[:, 1], d[:, 2], d[:, 7]
    r, t = np.interp(GPS, freq, s11), np.interp(GPS, freq, s21)
    rows.append(f"| {label} | {db(r):.1f} dB | {r * r * 100:.2f} % | {db(t):.2f} dB | {np.interp(GPS, freq, z):.0f} Ω |")
    ax.plot(freq / 1000, 20 * np.log10(s11), label=label)
ax.axvline(GPS / 1000, color="k", lw=0.8, ls="--")
ax.text(GPS / 1000 + 0.03, -42, "GPS L1")
ax.axhline(-10, color="r", lw=0.8, ls=":")
ax.text(0.25, -9, "-10 dB: 10 % of the power reflected", color="r", fontsize=8)
ax.set(title="GPS antenna line: reflection", xlabel="Frequency (GHz)", ylabel="S11 (dB)", ylim=(-45, 0))
ax.grid(alpha=0.3)
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(HERE / "results.png", dpi=130)
table = ["| Case | Reflection at 1575.42 MHz | Power reflected | Through loss | Impedance seen by the module |", "|---|---|---|---|---|"]
(HERE / "results.md").write_text("# GPS antenna line, field solver results\n\n" + "\n".join(table + rows) + "\n")
print("\n".join(table + rows))
