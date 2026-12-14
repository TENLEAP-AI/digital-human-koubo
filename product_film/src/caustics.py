"""
Reflective caustics of the polished metal on the stone top.

Cycles' unidirectional path tracer cannot resolve the light that the (nearly
mirror-like) metal throws back onto the table from a 1-degree sun, so this
light transport path  sun -> metal -> stone  is integrated here by forward
photon tracing and stored as an irradiance map (in units of the sun's
irradiance).  The stone shader adds it as  albedo * E / pi.

Everything is deterministic (fixed seed).
"""
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.ndimage import gaussian_filter


def _mesh_world(ob):
    me = ob.data
    n = len(me.vertices)
    co = np.empty(n * 3, np.float64); me.vertices.foreach_get('co', co)
    no = np.empty(n * 3, np.float64); me.vertices.foreach_get('normal', no)
    M = np.array(ob.matrix_world)
    V = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    Nn = no.reshape(-1, 3) @ M[:3, :3].T
    polys = [tuple(p.vertices) for p in me.polygons]
    return V, Nn, polys


def bake(metal_objs, all_objs, sun_dir, half=0.075, res=3000, ns=4, seed=3, f0=0.72):
    """Returns (res,res) float32 map E/E_sun on the plane z=0 covering
    [-half, half]^2 (row 0 = y = -half)."""
    d = np.array(sun_dir, float); d /= np.linalg.norm(d)
    l = -d
    verts, polys, off = [], [], 0
    cache = {}
    for ob in all_objs:
        V, Nn, P = _mesh_world(ob)
        cache[ob.name] = (V, Nn, P)
        verts += [Vector(v) for v in V]
        polys += [tuple(i + off for i in p) for p in P]
        off += len(V)
    bvh = BVHTree.FromPolygons(verts, polys, all_triangles=False, epsilon=0.0)
    rng = np.random.default_rng(seed)
    edges_mm = [0.0, 1.5, 4.0, 10.0, 25.0, 1e9]
    acc = [np.zeros((res, res), np.float64) for _ in range(len(edges_mm) - 1)]
    px = 2 * half / res
    ldir = Vector(l)
    total = kept = 0
    for ob in metal_objs:
        V, Nn, P = cache[ob.name]
        Q = np.array([p for p in P if len(p) == 4], np.int64)
        a, b, c, e = V[Q[:, 0]], V[Q[:, 1]], V[Q[:, 2]], V[Q[:, 3]]
        na, nb, nc, ne = Nn[Q[:, 0]], Nn[Q[:, 1]], Nn[Q[:, 2]], Nn[Q[:, 3]]
        area = 0.5 * np.linalg.norm(np.cross(c - a, e - b), axis=1)
        K = len(Q)
        for i in range(ns):
            for j in range(ns):
                u = ((i + rng.random(K)) / ns)[:, None]
                v = ((j + rng.random(K)) / ns)[:, None]
                p = (a * (1 - u) + b * u) * (1 - v) + (e * (1 - u) + c * u) * v
                n = (na * (1 - u) + nb * u) * (1 - v) + (ne * (1 - u) + nc * u) * v
                n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
                cosi = n @ l
                r = d[None, :] - 2 * (n @ d)[:, None] * n
                ok = (cosi > 0.01) & (r[:, 2] < -0.02)
                t = np.where(ok, -p[:, 2] / np.minimum(r[:, 2], -1e-6), 0.0)
                hit = p + r * t[:, None]
                ok &= (np.abs(hit[:, 0]) < half) & (np.abs(hit[:, 1]) < half) & (t > 0)
                idx = np.nonzero(ok)[0]
                total += K
                fres = f0 + (1 - f0) * (1 - cosi) ** 5
                w = area / (ns * ns) * cosi * fres
                for k in idx:
                    o = Vector(p[k] + n[k] * 2e-5)
                    if bvh.ray_cast(o, ldir)[0] is not None:          # in the product's own shadow
                        continue
                    if bvh.ray_cast(o, Vector(r[k]), float(t[k]))[0] is not None:   # blocked on the way down
                        continue
                    ix = int((hit[k, 0] + half) / px); iy = int((hit[k, 1] + half) / px)
                    tb = t[k] * 1000.0
                    bi = 0
                    while tb >= edges_mm[bi + 1]:
                        bi += 1
                    acc[bi][iy, ix] += w[k]
                    kept += 1
    out = np.zeros((res, res), np.float64)
    for bi, A in enumerate(acc):
        tm = 0.5 * (edges_mm[bi] + min(edges_mm[bi + 1], 45.0))
        sig_mm = max(0.09, 0.014 * tm)
        out += gaussian_filter(A, sig_mm * 0.001 / px, mode='constant')
    out /= px * px
    print('caustic photons: %d traced, %d landed, peak E/Esun %.2f, mean %.4f' % (total, kept, out.max(), out.mean()))
    return out.astype(np.float32)
