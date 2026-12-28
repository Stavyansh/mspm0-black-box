import subprocess
import sys
import re
import os
from concurrent.futures import ThreadPoolExecutor

O = sys.argv[1]
os.makedirs(O, exist_ok=True)
jobs = []
NWK = int(os.environ.get("NW", 14))
V = ((25, 30, 1), (18, 40, 2), (32, 25, 3), (32, 30, 4), (28, 25, 5), (36, 30, 6))[: int(os.environ.get("NV", 6))]
for f in sys.argv[2:]:
    for v in V:
        jobs.append((f, *v))
R_ = lambda c, e=None: subprocess.run(["nice"] + c, capture_output=True, text=True, env={**os.environ, **(e or {})})


def go(j):
    f, vc, ex, sd = j
    n = f"{O}/{f.replace('/', '_')[:-4]}_{sd}"
    os.makedirs(n, exist_ok=True)
    try:
        r = R_(["./route", f, n + "/r.rt", str(sd), "12"], {"VC": str(vc), "EXC": str(ex)}).stdout
        open(n + "/r.log", "w").write(r)
        if "conv=1" not in r or "bad=[]" not in r:
            return (9e9, n, "unrouted")
        q = R_(["python3", "build_board.py", f, n + "/r.rt", n])
        b = q.stdout
        assert q.returncode == 0, q.stderr[-300:]
        d = R_(["python3", "../drc.py", n]).stdout
        a = R_(["python3", "../audit.py", n]).stdout
        g = lambda k: float(re.search(re.escape(k) + r" +\S+ +\S+ +\S+ +\S+ +(\S+) mm", a)[1])
        ln = lambda k: sum(map(float, re.search(re.escape(k) + r" +(\S+) +(\S+)", a).groups()))
        hid = re.search(r"hidden refs (.*)", b)[1]
        nh = len(re.findall(r"'\w+'", hid))
        un = int(re.search(r"unconnected (\d+)", d)[1])
        vio = int(re.search(r"violations (\d+)", d)[1])
        par = int(re.search(r"parity (\d+)", d)[1])
        pc = int(re.search(r"bottom GND pieces (\d+)", a)[1])
        bot = float(re.search(r"total bottom track (\S+)", a)[1])
        near = re.search(r"vias (\d+) with GND via within 1.5 mm: (\d+) max (\S+)", a)
        cov = re.search(r"covers (\d+)%", a)[1]
        nr = R_(["python3", "../cap_distance.py", n]).stdout
        gp = {m[0].strip(): float(m[1]) for m in re.findall(r"^(.{18}) *\S+ to \S+ +([\d.]+) mm", nr, re.M)}
        lim = lambda k: 4.5 if "10u" in k else 3.5 if ("cap" in k or "load" in k or "ROSC" in k or "HFX" in k) else 2.5
        far = {k: v for k, v in gp.items() if v > lim(k)}
        fp = sum(v - lim(k) for k, v in far.items())
        tot = sum(float(m) for m in re.findall(r" (\S+) mm +\S+$", a, re.M))
        dead = re.search(r"left \(mm, x, y\) (.*)", b)[1]
        dm = float(re.search(r"\(([\d.]+)", dead)[1]) if "(" in dead else 0
        pk = float(re.search(r"after \d+ (\S+) mm2", b)[1])
        s = dict(
            far_caps=far,
            pock=pk,
            bot=bot,
            cov=cov,
            sck=(ln("/SD_SCK"), g("/SD_SCK")),
            hfx=round(g("/HFXIN") + g("/HFXOUT"), 2),
            allmiss=round(tot, 1),
            pieces=pc,
            hid=hid,
            viol=vio,
            unc=un,
            par=par,
            vias=near[1],
            near=near[2],
            far=near[3],
            dead=dm,
        )
        c = (
            20 * fp
            + 2 * pk
            + bot
            + tot
            + 25 * g("/SD_SCK")
            + 30 * s["hfx"]
            + 60 * (pc - 1)
            + 12 * nh
            + 200 * un
            + 20 * vio
            + (int(near[1]) - int(near[2])) * 2
            + 3 * max(0, dm - 3)
        )
        return (c, n, s)
    except Exception as e:
        return (8e9, n, "ERR " + repr(e)[:300])


with ThreadPoolExecutor(NWK) as ex:
    R = sorted(ex.map(go, jobs), key=lambda r: r[0])
for r in R[: int(os.environ.get("TOP", 10))]:
    print(round(r[0]) if r[0] < 8e9 else "-", r[1], r[2])
