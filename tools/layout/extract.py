import pcbnew
from netlist import load

mm = pcbnew.ToMM
# extra courtyard (left, top, right, bottom in mm) that keeps room for a readable label
LABEL_ROOM = {
    **dict.fromkeys(("R14", "C15", "C16", "C18"), (-1.745, -1.025, 1.745, 2.0)),
    "TP5": (-1.298, -1.296, 1.295, 2.15),
}
c, n = load("netlist.xml")
for h in ("H1", "H2", "H3", "H4"):
    c[h] = (c[h][0], "MountingHole:MountingHole_2.7mm_M2.5_Pad_Via")
pn = {(r, p): k for k, v in n.items() for r, p, _ in v}
out = open("parts.txt", "w")
for r in sorted(c):
    lib, name = c[r][1].split(":")
    fp = pcbnew.FootprintLoad(f"/usr/share/kicad/footprints/{lib}.pretty", name)
    b = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
    if r[0] == "H":
        cy = (-2.95, -2.95, 2.95, 2.95)
    else:
        cy = [mm(v) for v in (b.GetLeft(), b.GetTop(), b.GetRight(), b.GetBottom())]
    cy = LABEL_ROOM.get(r, cy)
    if r == "x1":
        cy = [cy[0] - 0.95, *cy[1:]]
    print("PART", r, *[f"{v:.3f}" for v in cy], file=out)
    for p in fp.Pads():
        bb = p.GetBoundingBox()
        x, y = mm(p.GetPosition().x), mm(p.GetPosition().y)
        L = ("F" if p.IsOnLayer(pcbnew.F_Cu) else "") + ("B" if p.IsOnLayer(pcbnew.B_Cu) else "")
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            L = "N"
        if not L:
            continue
        num = p.GetNumber() or "-"
        net = pn.get((r, num), "-").replace(" ", "_")
        if net.startswith("unconnected"):
            net = "-"
        dr = mm(p.GetDrillSize().x)
        print(
            "PAD",
            r,
            num,
            net,
            f"{x:.3f} {y:.3f} {mm(bb.GetWidth()) / 2:.3f} {mm(bb.GetHeight()) / 2:.3f}",
            L,
            f"{dr:.2f}",
            file=out,
        )
    for z in fp.Zones():
        if z.GetDoNotAllowTracks() or r == "J2":
            o = z.Outline().Outline(0)
            pts = [(mm(o.CPoint(i).x), mm(o.CPoint(i).y)) for i in range(o.PointCount())]
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            print(
                "KEEP",
                r,
                "T" if z.GetDoNotAllowTracks() else "V",
                f"{min(xs):.3f} {min(ys):.3f} {max(xs):.3f} {max(ys):.3f}",
                file=out,
            )
out.close()
