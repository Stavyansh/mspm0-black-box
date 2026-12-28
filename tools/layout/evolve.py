import subprocess
import sys
import random
import re
import time
import os
import shutil
from concurrent.futures import ThreadPoolExecutor

# usage: evolve.py OUTDIR WIDTH HEIGHT SECS placement.txt... (see README.md in this folder)
o, W, H, secs = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
init = sys.argv[5:]
os.makedirs(o, exist_ok=True)
NW = int(os.environ.get("NW", 14))
t0 = time.time()
pop = []
cnt = 0


def top(f):
    return re.search(r"top (\d)", open(f).readline())[1]


def ev(a):
    src, T, k = a
    f = f"{o}/c{k}.txt"
    with open(f, "w") as h:
        subprocess.run(
            ["nice", "./place", W, H, top(src), str(k), str(random.choice([1, 2, 3])), src, str(T)], stdout=h
        )
    m = re.search(r"hard (\S+) .*links (\S+) zone (\S+)", open(f).readline())
    if float(m[1]) > 0.01:
        return 1e6 + float(m[1]), f, "overlap"
    r = subprocess.run(["nice", "./route", f, f[:-4] + ".rt", "1", "7"], capture_output=True, text=True).stdout
    return float(re.search(r"score=(\S+)", r)[1]) + 0.5 * float(m[2]) + 20 * float(m[3]), f, r


base = random.randrange(10**6) * 1000
pop = []
with ThreadPoolExecutor(NW) as ex:
    g = 0
    while time.time() - t0 < secs - 9:
        jobs = []
        for i in range(NW):
            cnt += 1
            if len(pop) < 3:
                src = init[i % len(init)]
                T = random.choice([0.3, 1, 2, 4])
            else:
                src = random.choice(pop[:5])[1]
                T = random.choice([0.1, 0.2, 0.4, 0.8, 1.5, 3])
            jobs.append((src, T, base % 100000000 + cnt))
        for r in ex.map(ev, jobs):
            if r[0] < 1e6:
                pop.append(r)
        pop.sort(key=lambda r: r[0])
        seen = set()
        q = []
        for r in pop:
            if round(r[0], 1) not in seen:
                seen.add(round(r[0], 1))
                q.append(r)
        pop = q[:8]
        g += 1
for i, r in enumerate(pop[:5]):
    shutil.copy(r[1], f"{o}/best{i}.txt")
    shutil.copy(r[1][:-4] + ".rt", f"{o}/best{i}.rt")
    print(f"{r[0]:.0f}", r[2].strip()[:330])
print("gens", g)
