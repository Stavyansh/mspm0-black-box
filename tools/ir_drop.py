import pcbnew
import sys
import math
import numpy as np

mm = pcbnew.ToMM
b = pcbnew.LoadBoard(sys.argv[1] + "/MSPM0.kicad_pcb")
RS = 0.000492  # ohm/sq, 35 um Cu at 20C
F = {f.GetReference(): f for f in b.GetFootprints()}


def solve(net, src, loads):
    T = [t for t in b.GetTracks() if t.GetNetname() == net]
    idx = {}
    E = []

    def node(x, y, l):
        k = (round(x, 2), round(y, 2), l)
        return idx.setdefault(k, len(idx))

    ends = {
        (round(mm(p.x), 2), round(mm(p.y), 2), t.GetLayer())
        for t in T
        if t.GetClass() != "PCB_VIA"
        for p in (t.GetStart(), t.GetEnd())
    } | {
        (round(mm(t.GetPosition().x), 2), round(mm(t.GetPosition().y), 2), l)
        for t in T
        if t.GetClass() == "PCB_VIA"
        for l in (0, 2)
    }
    for t in T:
        if t.GetClass() == "PCB_VIA":
            x, y = mm(t.GetPosition().x), mm(t.GetPosition().y)
            E.append((node(x, y, 0), node(x, y, 2), 0.0013))
            continue
        a = np.array([mm(t.GetStart().x), mm(t.GetStart().y)])
        e = np.array([mm(t.GetEnd().x), mm(t.GetEnd().y)])
        l = t.GetLayer()
        L = np.hypot(*(e - a))
        if L == 0:
            continue
        on = []
        for x, y, q in ends:
            if q == l:
                s = np.dot(np.array([x, y]) - a, e - a) / L / L
                if -(mm(t.GetWidth()) / 2 - 0.03) / L <= s <= 1 + (mm(t.GetWidth()) / 2 - 0.03) / L and abs(
                    (e - a)[0] * (y - a[1]) - (e - a)[1] * (x - a[0])
                ) / L < max(0.02, mm(t.GetWidth()) / 2 - 0.03):
                    on.append((s, x, y))
        on.sort()
        for p, q in zip(on, on[1:]):
            d = math.hypot(p[1] - q[1], p[2] - q[2])
            if d > 1e-6:
                E.append((node(p[1], p[2], l), node(q[1], q[2], l), RS * d / mm(t.GetWidth())))
    pn = {}
    for r, f in F.items():
        for p in f.Pads():
            if p.GetNetname() == net:
                n = idx.setdefault((r, p.GetNumber()), len(idx))
                pn[r, p.GetNumber()] = n
                c = p.GetBoundingBox()
                L = [0] if p.IsOnLayer(0) else []
                L += [2] if p.IsOnLayer(2) else []
                for k, i in list(idx.items()):
                    if (
                        len(k) == 3
                        and k[2] in L
                        and mm(c.GetLeft()) - 0.01 <= k[0] <= mm(c.GetRight()) + 0.01
                        and mm(c.GetTop()) - 0.01 <= k[1] <= mm(c.GetBottom()) + 0.01
                    ):
                        E.append((n, i, 1e-5))
    N = len(idx)
    G = np.zeros((N, N))
    I = np.zeros(N)
    for i, j, r in E:
        g = 1 / r
        G[i, i] += g
        G[j, j] += g
        G[i, j] -= g
        G[j, i] -= g
    G += np.eye(N) * 1e-9
    for (r, p), a in loads.items():
        I[pn[r, p]] -= a
    s = pn[src]
    G[s, s] += 1e9
    V = np.linalg.solve(G, I)
    print(
        net,
        "from",
        src,
        "|",
        ", ".join(
            f"{r}.{p} {a * 1000:.0f} mA: {-(V[pn[r, p]] - V[s]) * 1000:.1f} mV drop" for (r, p), a in loads.items()
        ),
    )


solve(
    "+3V3",
    ("U3", "5"),
    {("J3", "4"): 0.2, ("U5", "8"): 0.075, ("U1", "6"): 0.05, ("U4", "7"): 0.02, ("U6", "8"): 0.002},
)
solve("+VBUS", ("J1", "A4"), {("R4", "1"): 0.35})
solve("+VBUSF", ("R4", "2"), {("U3", "1"): 0.35})
