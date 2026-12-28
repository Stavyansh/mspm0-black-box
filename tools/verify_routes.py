#!/usr/bin/env python3
"""verify_routes.py BOARD.kicad_pcb [--report OUT.md] [--no-selftest]

Checks every route from the copper shapes alone. Net names stored in the board are
ignored when deciding what is connected: tracks, pads, vias and filled zones are joined
only where their copper really touches, and the result is compared pin by pin with a
fresh netlist exported from the schematic of the same name.

 1. shorts and opens on the copper as drawn
 2. opens again with all copper shrunk 0.045 mm per side (finds hairline joints)
 3. shorts again with all copper grown 0.06 mm per side (finds near-touching copper)
 4. self-test: cuts and bridges planted on purpose must all be found

Read only. Uses the zone fill saved in the file: refill (B) and save in KiCad first.
Exit 0 pass, 1 fault found, 2 could not run. It proves connectivity, not signal quality."""

import argparse
import collections
import random
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
import pcbnew
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree

mm = pcbnew.ToMM
SHRINK, GROW = 0.045, 0.06


def polys(s):
    out = []
    for i in range(s.OutlineCount()):
        ring = lambda c: [(mm(c.CPoint(k).x), mm(c.CPoint(k).y)) for k in range(c.PointCount())]
        out.append(Polygon(ring(s.Outline(i)), [ring(s.Hole(i, h)) for h in range(s.HoleCount(i))]).buffer(0))
    return out


def load(path):
    """-> shapes [(layer, geometry, kind, id, stored net)], barrels [indices joined by plating]"""
    b = pcbnew.LoadBoard(str(path))
    layers = list(b.GetEnabledLayers().CuStack())
    S, bar = [], []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                continue
            ix = []
            for l in layers:
                if p.IsOnLayer(l):
                    s = pcbnew.SHAPE_POLY_SET()
                    p.TransformShapeToPolygon(s, l, 0, pcbnew.FromMM(0.002), pcbnew.ERROR_INSIDE)
                    ix.append(len(S))
                    S.append((l, unary_union(polys(s)), "pad", (fp.GetReference(), p.GetNumber()), p.GetNetname()))
            if len(ix) > 1 and p.GetDrillSize().x > 0:
                bar.append(ix)
        for g in fp.GraphicalItems():
            if g.GetLayer() in layers:
                sys.exit(f"copper drawing in {fp.GetReference()}: not supported")
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            g = Point(mm(t.GetPosition().x), mm(t.GetPosition().y))
            ix = []
            for l in layers:
                if t.IsOnLayer(l):
                    ix.append(len(S))
                    S.append((l, g.buffer(mm(t.GetWidth(l)) / 2, 32), "via", None, t.GetNetname()))
            bar.append(ix)
        elif t.GetClass() == "PCB_ARC":
            sys.exit("curved tracks: not supported")
        else:
            a, e = [(mm(q.x), mm(q.y)) for q in (t.GetStart(), t.GetEnd())]
            S.append(
                (
                    t.GetLayer(),
                    (LineString([a, e]) if a != e else Point(a)).buffer(mm(t.GetWidth()) / 2, 32),
                    "track",
                    mm(t.GetWidth()),
                    t.GetNetname(),
                )
            )
    for z in b.Zones():
        if z.GetIsRuleArea():
            continue
        for l in layers:
            if z.IsOnLayer(l):
                S += [(l, g, "zone", None, z.GetNetname()) for g in polys(z.GetFilledPolysList(l))]
    return S, bar, layers, b


def islands(S, bar, layers, d=0):
    par = list(range(len(S)))

    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    for l in layers:
        ix = [i for i, s in enumerate(S) if s and s[0] == l]
        if not ix:
            continue
        if d < 0:
            m = unary_union([S[i][1] for i in ix]).buffer(d)
            pc = list(getattr(m, "geoms", [m]))
            t = STRtree(pc)
            own = {}
            for i in ix:
                for k in t.query(S[i][1], predicate="intersects"):
                    if S[i][1].intersection(pc[k]).area > 1e-4:
                        par[f(i)] = f(own.setdefault(k, i))
        else:
            g = [S[i][1].buffer(d) if d else S[i][1] for i in ix]
            for a, c in zip(*STRtree(g).query(g, predicate="intersects")):
                if a < c:
                    par[f(ix[a])] = f(ix[c])
    for q in bar:
        for a, c in zip(q, q[1:]):
            if S[a] and S[c]:
                par[f(a)] = f(c)
    return [f(i) if s else -1 for i, s in enumerate(S)]


def judge(S, isl, want):
    byi, byn = collections.defaultdict(set), collections.defaultdict(set)
    for i, s in enumerate(S):
        if s and s[2] == "pad" and s[3][1]:
            n = want.get(s[3], f"(no net) {s[3][0]}.{s[3][1]}")
            byi[isl[i]].add(n)
            byn[n].add(isl[i])
    return (
        [sorted(v) for v in byi.values() if len(v) > 1],
        [n for n, v in byn.items() if len(v) > 1 and n in set(want.values())],
        len({isl[i] for i, s in enumerate(S) if s} - set(byi)),
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("board")
    ap.add_argument("--report")
    ap.add_argument("--no-selftest", action="store_true")
    a = ap.parse_args()
    pcb = Path(a.board).resolve()
    sch = pcb.with_suffix(".kicad_sch")
    if not pcb.is_file() or not sch.is_file():
        print("ERROR need", pcb.name, "and", sch.name, "side by side")
        return 2
    with tempfile.TemporaryDirectory() as d:
        x = Path(d) / "n.xml"
        subprocess.run(
            ["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml", "-o", x, sch], capture_output=True
        )
        if not x.is_file():
            print("ERROR netlist export failed")
            return 2
        want = {
            (p.get("ref"), p.get("pin")): n.get("name")
            for n in ET.parse(x).getroot().iter("net")
            for p in n.iter("node")
        }
    S, bar, L, b = load(pcb)
    pads = {s[3] for s in S if s[2] == "pad"}
    miss = sorted(k for k in want if k not in pads)
    sh, op, dead = judge(S, islands(S, bar, L), want)
    hair = judge(S, islands(S, bar, L, -SHRINK), want)[1]
    near = judge(S, islands(S, bar, L, GROW), want)[0]
    print(f"{pcb.name}: {len(want)} schematic pins, {len(set(want.values()))} nets, {len(S)} copper shapes")
    print("pins with no pad      ", miss or "none")
    print("shorts                ", sh or "none")
    print("opens                 ", op or "none")
    print(f"opens if {SHRINK} thinner", hair or "none")
    print(f"shorts if {GROW} fatter ", near or "none")
    print("stray copper pieces   ", dead or "none")
    ok = not (miss or sh or op or hair or near or dead)
    if not a.no_selftest:
        random.seed(1)
        cut = br = nc = nb = 0
        tr = [i for i, s in enumerate(S) if s[2] == "track"]
        random.shuffle(tr)
        for i in tr:
            rest = unary_union([s[1] for k, s in enumerate(S) if k != i and s[0] == S[i][0] and s[4] == S[i][4]])
            if nc >= 25:
                break
            if S[i][4] == "" or S[i][4] == "GND" or S[i][1].intersection(rest).area > 0.6 * S[i][1].area:
                continue
            T = list(S)
            T[i] = None
            nc += 1
            cut += S[i][4] in judge(T, islands(T, bar, L), want)[1]
        for i in tr:
            if nb >= 25:
                break
            j = next(
                (j for j in tr if S[j][0] == S[i][0] and S[j][4] != S[i][4] and S[i][1].distance(S[j][1]) < 0.4), None
            )
            if j is None:
                continue
            T = S + [(S[i][0], LineString([S[i][1].centroid, S[j][1].centroid]).buffer(0.05), "track", 0.1, "?")]
            nb += 1
            br += any(S[i][4] in q and S[j][4] in q for q in judge(T, islands(T, bar, L), want)[0])
        print(f"self-test: planted cuts found {cut}/{nc}, planted bridges found {br}/{nb}")
        ok &= cut == nc and br == nb
    if a.report:
        G = collections.defaultdict(lambda: collections.defaultdict(list))
        W = collections.defaultdict(list)
        V = collections.Counter()
        ln = collections.defaultdict(collections.Counter)
        for s in S:
            G[s[0]][s[4]].append(s[1])
        for t in b.GetTracks():
            n = t.GetNetname()
            if t.GetClass() == "PCB_VIA":
                V[n] += 1
            else:
                W[n].append(mm(t.GetWidth()))
                ln[n][t.GetLayer()] += mm(t.GetLength())
        U = {l: {n: unary_union(g) for n, g in q.items()} for l, q in G.items()}
        pin = collections.defaultdict(list)
        for k, n in want.items():
            pin[n].append(".".join(k))
        R = [
            f"# Route report: {pcb.stem}",
            "",
            "Every net, checked from copper shapes against the schematic. Lengths and gaps in mm.",
            "",
            "| Net | Pins | Result | "
            + " | ".join(b.GetLayerName(l) for l in L)
            + " | Vias | Narrowest track | Smallest gap to other copper |",
            "|" + "---|" * (6 + len(L)),
        ]
        for n in sorted(k for k in pin if len(pin[k]) > 1):
            gap = min(
                (
                    (g.distance(o), m)
                    for l in L
                    for g in [U[l].get(n)]
                    if g is not None
                    for m, o in U[l].items()
                    if m != n
                ),
                default=(0, "-"),
            )
            bad = "OPEN" if n in op else "SHORT" if any(n in q for q in sh) else "ok"
            R.append(
                f"| {n} | {len(pin[n])} | {bad} | "
                + " | ".join(f"{ln[n][l]:.1f}" for l in L)
                + f" | {V[n]} | {min(W[n], default=0):.2f} | {gap[0]:.2f} ({gap[1] or 'no net'}) |"
            )
        Path(a.report).write_text("\n".join(R) + "\n")
        print("report", a.report)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
