"""Cut the GPS antenna line out of the board and write the input files for gerber2ems.

    python3 slice.py OUTDIR [ER] [H]     ER = dielectric constant, H = board thickness in mm

The project file is only read. The filled copper is kept exactly as saved (no refill)."""

import sys
import os
import json
import pcbnew
from pcbnew import FromMM as MM, ToMM as mm, VECTOR2I

out = sys.argv[1]
er = float(sys.argv[2]) if len(sys.argv) > 2 else 4.4
h = float(sys.argv[3]) if len(sys.argv) > 3 else 1.6
fab = out + "/fab"
os.makedirs(fab, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
b = pcbnew.LoadBoard(os.path.join(HERE, "..", "..", "MSPM0.kicad_pcb"))
OX, OY = 110, 70
X0, Y0, X1, Y1 = 36.5, 11.8, 48.0, 25.7  # board coordinates, mm


def V(x, y):
    return VECTOR2I(MM(x + OX), MM(y + OY))


def rect(x0, y0, x1, y1):
    s = pcbnew.SHAPE_POLY_SET()
    s.NewOutline()
    for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        s.Append(V(*p))
    return s


inside = lambda p: X0 < mm(p.x) - OX < X1 and Y0 < mm(p.y) - OY < Y1
for d in list(b.GetDrawings()):
    b.Delete(d)
for t in list(b.GetTracks()):
    keep = inside(t.GetPosition()) if t.GetClass() == "PCB_VIA" else inside(t.GetStart()) and inside(t.GetEnd())
    if not keep:
        b.Delete(t)
for f in list(b.GetFootprints()):
    ps = [p for p in f.Pads()]
    if not any(inside(p.GetPosition()) for p in ps):
        b.Delete(f)
        continue
    for g in list(f.GraphicalItems()):
        f.Delete(g)
    for p in ps:
        if not inside(p.GetPosition()):
            f.Delete(p)
clip = rect(X0, Y0, X1, Y1)
for z in b.Zones():
    if z.GetIsRuleArea():
        continue
    for l in (pcbnew.F_Cu, pcbnew.B_Cu):
        if not z.IsOnLayer(l):
            continue
        s = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(l))
        s.BooleanIntersection(clip)
        if l == pcbnew.B_Cu:  # SMA body: grounds the board edge between its two prongs
            s.BooleanAdd(rect(47.3, 15.0, X1, 25.0))
        z.SetFilledPolysList(l, s)
        z.SetIsFilled(True)
gnd = b.FindNet("GND")
a = pcbnew.PCB_TRACK(b)  # C19 (10 nF) is a short at 1.5 GHz
a.SetStart(V(41.4, 17.1))
a.SetEnd(V(41.4, 15.2))
a.SetWidth(MM(0.8))
a.SetLayer(pcbnew.F_Cu)
a.SetNet(gnd)
b.Add(a)
for p, q in (((X0, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0))):
    e = pcbnew.PCB_SHAPE(b)
    e.SetShape(pcbnew.SHAPE_T_SEGMENT)
    e.SetStart(V(*p))
    e.SetEnd(V(*q))
    e.SetLayer(pcbnew.Edge_Cuts)
    e.SetWidth(MM(0.05))
    b.Add(e)
b.GetDesignSettings().SetAuxOrigin(V(X0, Y1))
b.Save(out + "/slice.kicad_pcb")
pc = pcbnew.PLOT_CONTROLLER(b)
o = pc.GetPlotOptions()
o.SetOutputDirectory(os.path.abspath(fab))
o.SetUseGerberX2format(True)
o.SetIncludeGerberNetlistInfo(True)
o.SetUseAuxOrigin(True)
o.SetPlotFrameRef(False)
o.SetUseGerberProtelExtensions(False)
for l, n in ((pcbnew.F_Cu, "F_Cu"), (pcbnew.B_Cu, "B_Cu"), (pcbnew.Edge_Cuts, "Edge_Cuts")):
    pc.SetLayer(l)
    pc.OpenPlotfile(n, pcbnew.PLOT_FORMAT_GERBER, n)
    pc.PlotLayer()
pc.ClosePlot()
w = pcbnew.EXCELLON_WRITER(b)
w.SetOptions(False, False, V(X0, Y1), False)
w.SetFormat(True)
w.CreateDrillandMapFilesSet(os.path.abspath(fab), True, False)
# ports: SP1 on the GPS module pad, SP2 on the SMA pad at the board edge
P = [("SP1", 37.75, 20.0, 270), ("SP2", 48.0, 20.0, 90)]
open(fab + "/slice-top-pos.csv", "w").write(
    "Ref,Val,Package,PosX,PosY,Rot,Side\n"
    + "".join(f"{r},Simulation_Port,Simulation_Port,{x - X0:.4f},{Y1 - y:.4f},{a},top\n" for r, x, y, a in P)
)
L = lambda n, t, th, m=None, e=None, q=None: dict(
    name=n, type=t, color=None, thickness=th, material=m, epsilon=e, lossTangent=q
)
json.dump(
    dict(
        layers=[L("F.Cu", "copper", 0.035), L("dielectric 1", "core", h, "FR4", er, 0.02), L("B.Cu", "copper", 0.035)],
        format_version="1.0",
    ),
    open(fab + "/stackup.json", "w"),
    indent=1,
)
print(sorted(os.listdir(fab)), "vias", sum(t.GetClass() == "PCB_VIA" for t in b.GetTracks()))
