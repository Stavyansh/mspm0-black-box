import pcbnew
import sys
import math
import collections
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

mm = pcbnew.ToMM
b = pcbnew.LoadBoard(sys.argv[1] + "/MSPM0.kicad_pcb")
OX, OY = 110, 70


def poly(z, l):
    s = z.GetFilledPolysList(l)
    o = []
    for i in range(s.OutlineCount()):
        c = s.Outline(i)
        P = [(mm(c.CPoint(k).x) - OX, mm(c.CPoint(k).y) - OY) for k in range(c.PointCount())]
        H = [
            [
                (mm(s.Hole(i, h).CPoint(k).x) - OX, mm(s.Hole(i, h).CPoint(k).y) - OY)
                for k in range(s.Hole(i, h).PointCount())
            ]
            for h in range(s.HoleCount(i))
        ]
        o.append(Polygon(P, H).buffer(0))
    return o


gp = {}
for z in b.Zones():
    if not z.GetIsRuleArea():
        l = z.GetLayer()
        gp[l] = poly(z, l)
bot = unary_union(gp[pcbnew.B_Cu])
bb = b.GetBoardEdgesBoundingBox()
A = mm(bb.GetWidth()) * mm(bb.GetHeight())
print(
    f"board {mm(bb.GetWidth()):.1f} x {mm(bb.GetHeight()):.1f} mm, bottom GND pieces {len(gp[pcbnew.B_Cu])}, bottom GND covers {bot.area / A * 100:.0f}% of board; top GND pieces {len(gp[pcbnew.F_Cu])}"
)
gv = [
    (mm(v.GetPosition().x) - OX, mm(v.GetPosition().y) - OY)
    for v in b.GetTracks()
    if v.GetClass() == "PCB_VIA" and v.GetNetname() == "GND"
]
gth = [
    (mm(p.GetPosition().x) - OX, mm(p.GetPosition().y) - OY)
    for f in b.GetFootprints()
    for p in f.Pads()
    if p.GetNetname() == "GND" and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH
]
D = collections.defaultdict(lambda: [0, 0, 0, [], 0, 9, 0])
for t in b.GetTracks():
    n = t.GetNetname()
    d = D[n]
    if t.GetClass() == "PCB_VIA":
        if n != "GND":
            p = (mm(t.GetPosition().x) - OX, mm(t.GetPosition().y) - OY)
            d[3].append(min(math.dist(p, q) for q in gv + gth))
        continue
    a = (mm(t.GetStart().x) - OX, mm(t.GetStart().y) - OY)
    e = (mm(t.GetEnd().x) - OX, mm(t.GetEnd().y) - OY)
    L = math.dist(a, e)
    w = mm(t.GetWidth())
    if t.GetLayer() == pcbnew.F_Cu:
        d[0] += L
        ln = LineString([a, e]).buffer(w / 2 + 0.3) if L else Point(a).buffer(w / 2 + 0.3)
        d[6] += L * (1 - ln.intersection(bot).area / ln.area)
    else:
        d[1] += L
    d[5] = min(d[5], w)
print(f"{'net':28}top   bottom  vias  worst GND-via dist  ground missing under top track  min width")
key = sys.argv[2].split(",") if len(sys.argv) > 2 else None
for n, d in sorted(D.items()):
    if n != "GND" and (not key or any(k in n for k in key)):
        print(
            f"{n:28}{d[0]:5.1f} {d[1]:5.1f}  {len(d[3]):3}   {max(d[3]) if d[3] else 0:5.2f}              {d[6]:5.2f} mm              {d[5]:.2f}"
        )
al = [x for d in D.values() for x in d[3]]
print(
    "signal/power vias",
    len(al),
    "with GND via within 1.5 mm:",
    sum(x < 1.5 for x in al),
    "max",
    round(max(al), 2),
    "| GND vias",
    len(gv),
    "| total bottom track",
    round(sum(d[1] for n, d in D.items()), 1),
)
