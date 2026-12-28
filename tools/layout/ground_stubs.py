# distance along top-side GND copper to the nearest ground via; long dead ends act as antennas (UBX-20053088 p.80-81)
import numpy as np
import heapq
import shapely


def geo(polys, vias, W, H, g=0.2):
    """polys: shapely list (board coords), vias: [(x,y)], returns [(dist,x,y)] of local worst points"""
    nx, ny = int(W / g) + 1, int(H / g) + 1
    X, Y = np.meshgrid(np.arange(nx) * g, np.arange(ny) * g)
    U = shapely.unary_union(polys)
    shapely.prepare(U)
    M = shapely.contains_xy(U, X, Y)
    D = np.full(M.shape, 1e9)
    q = []
    for x, y in vias:
        for j in range(max(0, int((y - 0.4) / g)), min(ny, int((y + 0.4) / g) + 2)):
            for i in range(max(0, int((x - 0.4) / g)), min(nx, int((x + 0.4) / g) + 2)):
                if M[j, i] and (i * g - x) ** 2 + (j * g - y) ** 2 < 0.17:
                    D[j, i] = 0
                    q.append((0, j, i))
    heapq.heapify(q)
    while q:
        d, j, i = heapq.heappop(q)
        if d > D[j, i]:
            continue
        for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            v, u = j + a, i + b
            if 0 <= v < ny and 0 <= u < nx and M[v, u]:
                e = d + g * (1.4142 if a and b else 1)
                if e < D[v, u] - 1e-6:
                    D[v, u] = e
                    heapq.heappush(q, (e, v, u))
    D[~M] = -1
    out = []
    E = D.copy()
    while True:
        j, i = np.unravel_index(E.argmax(), E.shape)
        if E[j, i] < 2.5:
            break
        out.append((min(99, round(float(E[j, i]), 1)), round(i * g, 2), round(j * g, 2)))
        E[np.hypot(X - i * g, Y - j * g) < 2.5] = -1
    return out
