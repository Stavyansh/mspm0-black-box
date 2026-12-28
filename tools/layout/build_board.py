import pcbnew
import sys
import os
import math
import shutil
import subprocess
import xml.etree.ElementTree as E
from shapely.geometry import box, Point, LineString, Polygon
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "..")
plf, rtf, outd = sys.argv[1:4]
MM = pcbnew.FromMM
mm = pcbnew.ToMM
OX, OY = 110, 70
V = lambda x, y: pcbnew.VECTOR2I(MM(round(float(x) + OX, 4)), MM(round(float(y) + OY, 4)))
L = open(plf).read().split("\n")
h = L[0].split()
W = float(h[h.index("W") + 1])
H = float(h[h.index("H") + 1])
pos = {}
for l in L[1:]:
    if l:
        r, x, y, o = l.split()
        pos[r] = (float(x), float(y), int(o))
os.makedirs(outd, exist_ok=True)
pcb = f"{outd}/MSPM0.kicad_pcb"
if os.path.exists(pcb):
    os.remove(pcb)
NET = os.path.join(outd, "netlist.xml")
subprocess.run(
    ["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml", "-o", NET, os.path.join(SRC, "MSPM0.kicad_sch")],
    check=True,
    capture_output=True,
)
root = E.parse(NET).getroot()
pn = {}
for n in root.iter("net"):
    for p in n.iter("node"):
        pn[p.get("ref"), p.get("pin")] = (n.get("name"), p.get("pinfunction") or "", p.get("pintype") or "")
b = pcbnew.NewBoard(pcb)
b.SetCopperLayerCount(2)
ds = b.GetDesignSettings()
ds.m_CopperEdgeClearance = MM(0.5)
ds.m_HoleClearance = MM(0.25)
ds.m_HoleToHoleMin = MM(0.25)
ds.m_MinClearance = MM(0.15)
ds.SetBoardThickness(MM(1.6))
tb = b.GetTitleBlock()
tb.SetTitle("MSPM0G3507_BlackBox")
tb.SetDate("2026-12-28")
tb.SetRevision("A")
b.SetTitleBlock(tb)
nets = {}


def net(n):
    if n.startswith("unconnected-("):
        n = n.replace("/", "{slash}")
    if n not in nets:
        q = pcbnew.NETINFO_ITEM(b, n)
        b.Add(q)
        nets[n] = q
    return nets[n]


fps = {}
for c in root.iter("comp"):
    r = c.get("ref")
    f = c.findtext("footprint") or "MountingHole:MountingHole_2.7mm_M2.5_Pad_Via"
    lib, name = f.split(":")
    fp = pcbnew.FootprintLoad(f"/usr/share/kicad/footprints/{lib}.pretty", name)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    fp.SetReference(r)
    fp.SetValue(c.findtext("value"))
    sp = c.find("sheetpath")
    fp.SetPath(pcbnew.KIID_PATH(sp.get("tstamps") + c.findtext("tstamps")))
    fp.SetSheetname(sp.get("names"))
    pr = {p.get("name"): p.get("value") for p in c.iter("property")}
    if "Sheetfile" in pr:
        fp.SetSheetfile(pr["Sheetfile"])
    for fl in c.iter("field"):
        if fl.get("name") in ("Footprint",):
            continue
        fp.SetField(fl.get("name"), fl.text or "")
    a = fp.GetAttributes()
    for k, v in (
        ("exclude_from_bom", pcbnew.FP_EXCLUDE_FROM_BOM),
        ("exclude_from_pos_files", pcbnew.FP_EXCLUDE_FROM_POS_FILES),
        ("dnp", pcbnew.FP_DNP),
    ):
        a = (a | v) if k in pr else (a & ~v)
    fp.SetAttributes(a)
    b.Add(fp)
    x, y, o = pos[r]
    fp.SetPosition(V(x, y))
    fp.SetOrientationDegrees(o)
    for fd in fp.GetFields():
        if fd.GetName() not in ("Reference",):
            fd.SetVisible(False)
    for p in fp.Pads():
        k = (r, p.GetNumber())
        if k in pn:
            p.SetNet(net(pn[k][0]))
            p.SetPinFunction(pn[k][1])
            p.SetPinType(pn[k][2])
    if r in ("J4",) or r[0] == "H":
        for p in fp.Pads():
            if p.GetNetname() == "GND":
                p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    if r == "U3":
        for p in fp.Pads():
            if p.GetNumber() == "2":
                p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    fps[r] = fp
# 3D bodies: KiCad has no file for these two, so use the same-size ABM8 crystal and a simple block for the GPS module
for r, m in (
    ("x1", "${KICAD10_3DMODEL_DIR}/Crystal.3dshapes/Crystal_SMD_Abracon_ABM8G-4Pin_3.2x2.5mm.step"),
    ("U5", "${KIPRJMOD}/3d/MAX-M10S_block.wrl"),
):
    fps[r].Models().clear()
    q = pcbnew.FP_3DMODEL()
    q.m_Filename = m
    q.m_Scale = pcbnew.VECTOR3D(1, 1, 1)
    q.m_Rotation = pcbnew.VECTOR3D(0, 0, 0)
    q.m_Offset = pcbnew.VECTOR3D(0, 0, 0)
    q.m_Show = True
    fps[r].Add3DModel(q)
shutil.copytree(SRC + "/3d", outd + "/3d", dirs_exist_ok=True)
# outline
R = 3.0


def seg(x1, y1, x2, y2, ly=pcbnew.Edge_Cuts, w=0.1):
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(V(x1, y1))
    s.SetEnd(V(x2, y2))
    s.SetLayer(ly)
    s.SetWidth(MM(w))
    b.Add(s)


def arc(cx, cy, a0):
    q = [math.radians(a0 + t) for t in (0, 45, 90)]
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_ARC)
    s.SetArcGeometry(*[V(cx + R * math.cos(t), cy + R * math.sin(t)) for t in q])
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(MM(0.1))
    b.Add(s)


seg(R, 0, W - R, 0)
seg(W, R, W, H - R)
seg(W - R, H, R, H)
seg(0, H - R, 0, R)
arc(R, R, 180)
arc(W - R, R, 270)
arc(W - R, H - R, 0)
arc(R, H - R, 90)
# copper
trk = []
vias = []
for l in open(rtf):
    s = l.split()
    if s[0] == "T":
        trk.append((s[1], int(s[2]), *map(float, s[3:])))
    else:
        vias.append((s[1], float(s[2]), float(s[3])))
real = {n.replace(" ", "_"): n for n in [q.get("name") for q in root.iter("net")]}


def addt(n, l, w, x1, y1, x2, y2):
    t = pcbnew.PCB_TRACK(b)
    t.SetStart(V(x1, y1))
    t.SetEnd(V(x2, y2))
    t.SetWidth(MM(w))
    t.SetLayer(pcbnew.B_Cu if l else pcbnew.F_Cu)
    t.SetNet(net(real[n]))
    b.Add(t)


def addv(n, x, y):
    t = pcbnew.PCB_VIA(b)
    t.SetPosition(V(x, y))
    t.SetWidth(MM(0.6))
    t.SetDrill(MM(0.3))
    t.SetNet(net(real[n]))
    b.Add(t)


for t in trk:
    addt(*t)
for v in vias:
    addv(*v)
# stitching
bad = []
badv = []
for r, fp in fps.items():
    for p in fp.Pads():
        bb = p.GetBoundingBox()
        g = box(mm(bb.GetLeft()) - OX, mm(bb.GetTop()) - OY, mm(bb.GetRight()) - OX, mm(bb.GetBottom()) - OY)
        np = p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH
        bad.append(g.buffer(0.3 + (0.27 if np else 0.12 if p.GetNetname() == "GND" else 0.22)))
    for z in fp.Zones():
        bb = z.GetBoundingBox()
        bad.append(
            box(mm(bb.GetLeft()) - OX, mm(bb.GetTop()) - OY, mm(bb.GetRight()) - OX, mm(bb.GetBottom()) - OY).buffer(
                0.32
            )
        )
x, y, o = pos["U6"]
bad.append(box(x - 1.9, y - 1.9, x + 1.9, y + 1.9))
x, y, o = pos["x1"]
bad.append(box(x - 1.7, y - 1.7, x + 1.7, y + 1.7))
for n, l, w, x1, y1, x2, y2 in trk:
    bad.append(LineString([(x1, y1), (x2, y2)]).buffer(0.3 + w / 2 + (0.21 if n != "GND" else 0.0)))
for n, x, y in vias:
    bad.append(Point(x, y).buffer(0.6 + (0.21 if n != "GND" else 0.1)))
U = unary_union(bad)
ok = box(0.85, 0.85, W - 0.85, H - 0.85).difference(U)
st = []
import numpy as np
import shapely

shapely.prepare(ok)
rs = {}


def tryv(x, y, rad, need=None):
    k = np.arange(-int(rad * 10), int(rad * 10) + 1) / 10
    X, Y = np.meshgrid(x + k, y + k)
    D = np.hypot(X - x, Y - y)
    m = (D <= rad) & shapely.contains_xy(ok, X, Y)
    for a, c, r in rsv:
        m &= np.hypot(X - a, Y - c) >= max(0.62, need or 1.0) - 1e-6
    if not m.any():
        return False
    D[~m] = 9e9
    i = np.unravel_index(D.argmin(), D.shape)
    q = (round(float(X[i]), 2), round(float(Y[i]), 2))
    st.append(q)
    rsv.append((*q, need or 1.0))
    return True


rsv = []
gv = [(x, y) for n, x, y in vias if n == "GND"]
miss = 0
yR = pos["J4"][1]
ux = pos["U5"][0]
i = ux + 6.2
while i < W - 1:  # RF fence, both sides of the 50 ohm line
    for s in (-1, 1):
        tryv(i, yR + s * 1.25, 0.35, 0.75)
    i += 1.3
for sx in (-1, 1):  # ground the SMA legs at both planes
    for k in range(4):
        tryv(W - 5.6 + k * 1.6, yR + sx * (5.5 if k % 2 else 3.1), 0.5, 0.8)
for n, x, y in vias:  # return via next to every signal layer change
    if n == "GND":
        continue
    if any(math.hypot(x - a, y - c) < 1.2 for a, c in gv + st):
        continue
    if not tryv(x, y, 2.4, 0.62):
        miss += 1
for n, l, w, x1, y1, x2, y2 in trk:  # guard vias along the SD clock
    if n == "/SD_SCK":
        D = math.hypot(x2 - x1, y2 - y1)
        for k in range(int(D / 2.5) + 1):
            t = min(1, (k * 2.5 + 1) / max(D, 1e-6))
            px, py = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
            if not any(math.hypot(px - a, py - c) < 1.4 for a, c in gv + st):
                tryv(px, py, 1.3)
x, y, o = pos["U3"]  # LDO heat
for k in range(4):
    tryv(x, y, 3.2, 0.8)
gx = [1.1 + k * (W - 2.2) / round((W - 2.2) / 3.5) for k in range(round((W - 2.2) / 3.5) + 1)]
gy = [1.1 + k * (H - 2.2) / round((H - 2.2) / 3.5) for k in range(round((H - 2.2) / 3.5) + 1)]
for X in gx:
    for Y in gy:
        if not any(math.hypot(X - a, Y - c) < 2.2 for a, c in gv + st):
            tryv(X, Y, 1.2)
for x, y in st:
    addv("GND", x, y)
# zones
for ly, nm in ((pcbnew.F_Cu, "GND_TOP"), (pcbnew.B_Cu, "GND_BOTTOM")):
    z = pcbnew.ZONE(b)
    z.SetLayer(ly)
    z.SetNet(net("GND"))
    z.SetZoneName(nm)
    z.SetLocalClearance(MM(0.2))
    z.SetMinThickness(MM(0.2))
    z.SetThermalReliefGap(MM(0.25))
    z.SetThermalReliefSpokeWidth(MM(0.35))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    o = z.Outline()
    o.NewOutline()
    for x, y in ((0.5, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (0.5, H - 0.5)):
        o.Append(V(x, y).x, V(x, y).y)
    z.SetAssignedPriority(0)
    b.Add(z)
# ---- silkscreen: labels, title, bottom text ----
# reference / label placement: no overlap with pads, bodies, silk or each other

SH = 0.8
ST = 0.12


def bx(i):
    q = i.GetBoundingBox()
    return (mm(q.GetLeft()) - OX, mm(q.GetTop()) - OY, mm(q.GetRight()) - OX, mm(q.GetBottom()) - OY)


obs = []
body = {}
for r, fp in fps.items():
    for p in fp.Pads():
        obs.append(box(*bx(p)).buffer(0.12))
    f = [bx(g) for g in fp.GraphicalItems() if g.GetLayer() == pcbnew.F_Fab and g.GetClass() == "PCB_SHAPE"]
    if f:
        body[r] = box(min(q[0] for q in f), min(q[1] for q in f), max(q[2] for q in f), max(q[3] for q in f))
    if r[:2] == "TP":
        pass
    for g in fp.GraphicalItems():
        if g.GetLayer() == pcbnew.F_SilkS and g.GetClass() == "PCB_SHAPE":
            if g.GetShape() == pcbnew.SHAPE_T_SEGMENT:
                obs.append(
                    LineString(
                        [
                            (mm(g.GetStart().x) - OX, mm(g.GetStart().y) - OY),
                            (mm(g.GetEnd().x) - OX, mm(g.GetEnd().y) - OY),
                        ]
                    ).buffer(0.18)
                )
            else:
                obs.append(box(*bx(g)).buffer(0.1))
obs += [q.buffer(0.08) for q in body.values()]
taken = unary_union(obs)
inner = box(0.45, 0.45, W - 0.45, H - 0.45)
vh = unary_union([Point(x, y).buffer(0.17) for _, x, y in vias] + [Point(x, y).buffer(0.17) for x, y in st])
lab = {"TP1": "5V", "TP2": "3V3", "TP3": "GND", "TP4": "NRST", "TP5": "BSL"}
todo = []
hid = []


def cand(cx, cy, x1, y1, x2, y2, w, h):
    o = []
    for rot_, tw, th in ((0, w, h), (90, h, w)):
        for side in range(4):
            for off in (0.05, 0.15, 0.3, 0.5, 0.8, 1.2, 1.6):
                rng = np.linspace(-1.2, 1.2, 13)
                for t in rng:
                    if side < 2:
                        X = cx + t * ((x2 - x1) / 2 + tw / 2)
                        Y = (y1 - off - th / 2) if side == 0 else (y2 + off + th / 2)
                    else:
                        Y = cy + t * ((y2 - y1) / 2 + th / 2)
                        X = (x1 - off - tw / 2) if side == 2 else (x2 + off + tw / 2)
                    o.append((abs(t) * 0.5 + off * 1.2 + (rot_ > 0) * 0.25, X, Y, tw, th, rot_))
    return sorted(o)


def anch(r):
    ps = [bx(p) for p in fps[r].Pads()]
    return box(min(q[0] for q in ps), min(q[1] for q in ps), max(q[2] for q in ps), max(q[3] for q in ps))


AN = {r: anch(r) for r in fps if r[0] != "H"}


def put(me, text, anchor, size, ly=pcbnew.F_SilkS, must=False):
    global taken
    tp = me[:2] == "TP"
    riv = shapely.MultiPolygon(
        [
            a
            for r, a in AN.items()
            if r != me
            and (r[:2] == "TP") == tp
            and (tp or len(r) < 4 and r[0] in ("RCLDx" if me[0] in "RCL" else "RCLDUx"))
        ]
    )
    own = AN[me]
    t = pcbnew.PCB_TEXT(b)
    t.SetText(text)
    t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
    t.SetTextThickness(MM(ST if size >= 0.8 else 0.1))
    t.SetLayer(ly)
    t.SetPosition(V(0, 0))
    q = bx(t)
    w, h = q[2] - q[0], size + 0.12
    cx, cy = (anchor[0] + anchor[2]) / 2, (anchor[1] + anchor[3]) / 2
    best = None
    for s, X, Y, tw, th, ro in cand(cx, cy, *anchor, w, h):
        if best and s >= best[0]:
            break
        g = box(X - tw / 2, Y - th / 2, X + tw / 2, Y + th / 2)
        if inner.contains(g) and not taken.intersects(g) and own.distance(g) + (0.3 if tp else -0.06) < riv.distance(g):
            s2 = s + g.intersection(vh).area * 3
            if best is None or s2 < best[0]:
                best = (s2, X, Y, ro, g)
    if not best:
        return None
    taken = unary_union([taken, best[4].buffer(0.07)])
    return best


order = sorted((r for r in fps if r[0] != "H"), key=lambda r: (r[:2] != "TP", r[0] not in "UJx", r))
for r in fps:
    if r[0] == "H":
        fps[r].Reference().SetVisible(False)


def area(r):
    ps = [bx(p) for p in fps[r].Pads()]
    a = (min(q[0] for q in ps), min(q[1] for q in ps), max(q[2] for q in ps), max(q[3] for q in ps))
    if r in body:
        g = body[r].bounds
        a = (min(a[0], g[0]), min(a[1], g[1]), max(a[2], g[2]), max(a[3], g[3]))
    return (max(a[0], 0), max(a[1], 0), min(a[2], W), min(a[3], H))


taken0 = taken
bestrun = None
size = 0.8
for tr in range(9):  # labels that found no room go first in the next try
    taken = taken0
    res = {}
    hid = []
    for r in order:
        s_ = put(r, lab.get(r, r), area(r), size)
        if s_ is None:
            hid.append(r)
        else:
            res[r] = s_
    if bestrun is None or len(hid) < len(bestrun[1]):
        bestrun = (res, hid, taken)
    if not hid:
        break
    order = hid + [r for r in order if r not in hid]
res, hid, taken = bestrun
for r in hid:
    fps[r].Reference().SetVisible(False)
for r, s in res.items():
    rf = fps[r].Reference()
    if r in lab:
        rf.SetVisible(False)
        t = pcbnew.PCB_TEXT(b)
        t.SetText(lab[r])
        b.Add(t)
        t.SetLayer(pcbnew.F_SilkS)
    else:
        t = rf
        t.SetKeepUpright(False) if hasattr(t, "SetKeepUpright") else None
    t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
    t.SetTextThickness(MM(ST))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    t.SetPosition(V(s[1], s[2]))
    t.SetTextAngleDegrees(s[3])
print("silk: hidden refs", hid)


# bottom labels
def btxt(s, x, y, size, th):
    t = pcbnew.PCB_TEXT(b)
    t.SetText(s)
    t.SetLayer(pcbnew.B_SilkS)
    t.SetMirrored(True)
    t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
    t.SetTextThickness(MM(th))
    t.SetPosition(V(x, y))
    b.Add(t)


btxt("MSPM0G3507 BLACK BOX", W / 2, H - 5.2, 1.6, 0.25)
btxt("Motion + GPS logger   Rev A   2026-12", W / 2, H - 2.9, 1.0, 0.15)
btxt("USB-C 5V", 5.2, pos["J1"][1], 1.0, 0.15)
btxt("GPS ANT", W - 8.2, pos["J4"][1], 1.0, 0.15)
btxt("microSD", pos["J3"][0], (H - 9.2 if pos["J3"][1] > H / 2 else 3), 1.0, 0.15)


# board name on the top side, in the biggest free spot
def big(lines):
    global taken
    bxs = []
    for s_, sz, th in lines:
        t = pcbnew.PCB_TEXT(b)
        t.SetText(s_)
        t.SetTextSize(pcbnew.VECTOR2I(MM(sz), MM(sz)))
        t.SetTextThickness(MM(th))
        t.SetLayer(pcbnew.F_SilkS)
        t.SetPosition(V(0, 0))
        q = bx(t)
        bxs.append((q[2] - q[0], sz))
    w = max(q[0] for q in bxs)
    h = sum(q[1] for q in bxs) + 0.55 * (len(lines) - 1)
    best = None
    crt = unary_union(
        [box(*area(r)).buffer(0.3) for r in fps if r[0] != "H"]
        + [Point(pos[r][0], pos[r][1]).buffer(2.95) for r in ("H1", "H2", "H3", "H4")]
    )
    T = unary_union([taken, crt])
    for ro, tw, th_ in ((0, w, h), (90, h, w)):
        for X in np.arange(0.8 + tw / 2, W - 0.8 - tw / 2, 0.25):
            for Y in np.arange(0.8 + th_ / 2, H - 0.8 - th_ / 2, 0.25):
                g = box(X - tw / 2, Y - th_ / 2, X + tw / 2, Y + th_ / 2)
                if T.intersects(g):
                    continue
                k = min(T.distance(g), 1.2) - g.intersection(vh).area * 2 - (0.4 if ro else 0)
                if best is None or k > best[0]:
                    best = (k, X, Y, ro, g)
    if not best:
        return False
    _, X, Y, ro, g = best
    off = -h / 2
    for (s_, sz, th), _ in zip(lines, bxs):
        t = pcbnew.PCB_TEXT(b)
        t.SetText(s_)
        t.SetLayer(pcbnew.F_SilkS)
        t.SetTextSize(pcbnew.VECTOR2I(MM(sz), MM(sz)))
        t.SetTextThickness(MM(th))
        c = off + sz / 2
        t.SetPosition(V(X + (c if ro else 0), Y + (0 if ro else c)))
        t.SetTextAngleDegrees(ro)
        b.Add(t)
        off += sz + 0.55
    taken = unary_union([taken, g])
    return True


print(
    "board name placed:",
    big([("BLACK BOX", 1.3, 0.2), ("MSPM0G3507", 1.0, 0.15), ("Rev A", 1.0, 0.15)])
    or big([("BLACK BOX", 1.0, 0.15), ("Rev A", 0.8, 0.12)]),
)
# ---- fill ----
b.BuildListOfNets()
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
# end every dead-end piece of top ground in a via, then refill
import ground_stubs


def zp(ly):
    r = []
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.GetLayer() == ly:
            s = z.GetFilledPolysList(ly)
            for i in range(s.OutlineCount()):
                c = s.Outline(i)
                r.append(
                    Polygon(
                        [(mm(c.CPoint(k).x) - OX, mm(c.CPoint(k).y) - OY) for k in range(c.PointCount())],
                        [
                            [
                                (mm(s.Hole(i, q).CPoint(k).x) - OX, mm(s.Hole(i, q).CPoint(k).y) - OY)
                                for k in range(s.Hole(i, q).PointCount())
                            ]
                            for q in range(s.HoleCount(i))
                        ],
                    ).buffer(0)
                )
    return r


hw = [
    (x + rx, y + ry) for r in ("H1", "H2", "H3", "H4") for x, y, o in [pos[r]] for rx in (-2, 0, 2) for ry in (-2, 0, 2)
]
pth = [
    (mm(p.GetPosition().x) - OX, mm(p.GetPosition().y) - OY)
    for f in fps.values()
    for p in f.Pads()
    if p.GetNetname() == "GND" and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH
]
add = 0
for it in range(4):
    top = zp(pcbnew.F_Cu)
    bad_ = ground_stubs.geo(top, gv + st + pth, W, H)
    n0 = len(st)
    for d, x, y in bad_:
        if d > 2.6 and tryv(x, y, 1.5, 0.8):
            pass
    new_ = st[n0:]
    for x, y in new_:
        addv("GND", x, y)
    add += len(new_)
    if not new_:
        break
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())


# enclosed pockets on the bottom lose their copper unless a via ties them to ground: add one to each
def pockets():
    z = unary_union(zp(pcbnew.B_Cu)).buffer(0.02)
    o = (
        [
            LineString([(x1, y1), (x2, y2)]).buffer(w / 2 + 0.22)
            for n, l, w, x1, y1, x2, y2 in trk
            if l == 1 and n != "GND"
        ]
        + [Point(x, y).buffer(0.52) for n, x, y in vias if n != "GND"]
        + [
            Point(mm(p.GetPosition().x) - OX, mm(p.GetPosition().y) - OY).buffer(
                mm(max(p.GetSize(pcbnew.B_Cu).x, p.GetSize(pcbnew.B_Cu).y, p.GetDrillSize().x)) / 2 + 0.3
            )
            for f in fps.values()
            for p in f.Pads()
            if p.GetDrillSize().x > 0
        ]
        + [box(*bx(p)).buffer(0.3) for p in fps["J4"].Pads()]
    )
    e = box(0.6, 0.6, W - 0.6, H - 0.6).difference(unary_union(o + [z])).buffer(-0.12).buffer(0.12)
    return [g for g in getattr(e, "geoms", [e]) if g.area > 0.6]


p0 = pockets()
add2 = 0
for g in sorted(p0, key=lambda g: -g.area):
    c = g.buffer(-0.28).intersection(ok)
    for q in sorted(getattr(c, "geoms", [c]), key=lambda q: -q.area)[:3]:
        if q.is_empty:
            continue
        r = q.representative_point()
        n0 = len(st)
        if tryv(r.x, r.y, 0.6, 0.62) and g.contains(Point(*st[-1])):
            addv("GND", *st[-1])
            add2 += 1
            break
        elif len(st) > n0:
            st.pop()
            rsv.pop()
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
p1 = pockets()
print(
    "empty bottom pockets: before",
    len(p0),
    round(sum(g.area for g in p0), 1),
    "mm2, vias added",
    add2,
    ", after",
    len(p1),
    round(sum(g.area for g in p1), 1),
    "mm2",
)
# a stitching via that does not reach ground copper on both layers is useless: remove it
for it in range(3):
    A, B_ = unary_union(zp(pcbnew.F_Cu)).buffer(0.02), unary_union(zp(pcbnew.B_Cu)).buffer(0.02)
    rm = [
        t
        for t in b.GetTracks()
        if t.GetClass() == "PCB_VIA"
        and t.GetNetname() == "GND"
        and (round(mm(t.GetPosition().x) - OX, 2), round(mm(t.GetPosition().y) - OY, 2)) in set(st)
        and not all(
            g.intersection(Point(mm(t.GetPosition().x) - OX, mm(t.GetPosition().y) - OY).buffer(0.3)).area > 0.05
            for g in (A, B_)
        )
    ]
    if not rm:
        break
    for t in rm:
        k = (round(mm(t.GetPosition().x) - OX, 2), round(mm(t.GetPosition().y) - OY, 2))
        st.remove(k)
        b.Delete(t)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    print("useless vias removed", len(rm))
bad_ = ground_stubs.geo(zp(pcbnew.F_Cu), gv + st + pth, W, H)
print("dead ends: vias added", add, "| worst distance to a ground via left (mm, x, y)", bad_[:4])
pcbnew.SaveBoard(pcb, b)
for f in ("MSPM0.kicad_pro",):
    shutil.copy(SRC + "/" + f, outd)
shutil.copy(SRC + "/MSPM0.kicad_dru", outd)
for f in ("MSPM0.kicad_sch", "peripherals.kicad_sch"):
    shutil.copy(SRC + "/" + f, outd)
print("stitch", len(st), "signal vias without nearby return via", miss)
