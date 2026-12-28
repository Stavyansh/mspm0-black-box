import pcbnew
import sys
import math

mm = pcbnew.ToMM
b = pcbnew.LoadBoard(sys.argv[1] + "/MSPM0.kicad_pcb")
F = {f.GetReference(): f for f in b.GetFootprints()}


def P(s):
    r, p = s.split(".")
    return next(q for q in F[r].Pads() if q.GetNumber() == p)


def gap(a, c):
    A, C = P(a).GetBoundingBox(), P(c).GetBoundingBox()
    return math.hypot(
        max(0, mm(max(A.GetLeft(), C.GetLeft()) - min(A.GetRight(), C.GetRight()))),
        max(0, mm(max(A.GetTop(), C.GetTop()) - min(A.GetBottom(), C.GetBottom()))),
    )


for n, a, c in (
    ("MCU VDD 470n", "C20.1", "U1.6"),
    ("MCU VDD 10u", "C1.1", "U1.6"),
    ("MCU VCORE 470n", "C2.1", "U1.48"),
    ("MCU VREF+ 470n", "C3.1", "U1.43"),
    ("NRST cap", "C4.1", "U1.4"),
    ("ROSC 100k", "R3.2", "U1.8"),
    ("Crystal HFXIN", "x1.1", "U1.11"),
    ("Crystal HFXOUT", "x1.3", "U1.12"),
    ("Crystal load C6", "C6.1", "x1.1"),
    ("Crystal load C5", "C5.1", "x1.3"),
    ("LDO in 10u", "C9.1", "U3.1"),
    ("LDO out 10u", "C10.1", "U3.5"),
    ("LDO bypass", "C11.1", "U3.4"),
    ("VBUS 470n", "C7.1", "U2.5"),
    ("CH340 VCC", "C12.1", "U4.7"),
    ("CH340 V3", "C13.2", "U4.10"),
    ("IMU 470n", "C14.2", "U6.8"),
    ("SD 470n", "C16.1", "J3.4"),
    ("SD 10u", "C15.1", "J3.4"),
    ("GPS 470n", "C18.1", "U5.8"),
    ("GPS 10u", "C17.1", "U5.8"),
    ("RF feed cap", "C19.1", "L1.1"),
):
    print(f"{n:18}{a:>6} to {c:<6} {gap(a, c):4.1f} mm")
u, h, l = F["U6"].GetPosition(), F["U3"].GetPosition(), F["J4"].GetPosition()
print(
    "IMU to LDO",
    round(math.hypot(mm(u.x - h.x), mm(u.y - h.y)), 1),
    "mm; IMU to nearest hole",
    round(
        min(
            math.hypot(mm(u.x - F[k].GetPosition().x), mm(u.y - F[k].GetPosition().y)) for k in ("H1", "H2", "H3", "H4")
        ),
        1,
    ),
    "mm",
)
