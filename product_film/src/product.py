"""
Procedural geometry of the wellness bracelet, reconstructed from the 6-view
reference sheet.  All dimensions in millimetres; converted to metres when the
Blender meshes are created.

Local frame of the bracelet:
    ring lies in the XY plane, sensor module at +Y, sliding keepers at -Y,
    Z is the ring axis (= width direction of the metal plate).

Parts
    Plate      curved rose-gold band carrying the module
    Bezel      turned rose-gold cup (lathe) holding the mother-of-pearl
    Pearl      low-dome mother-of-pearl cabochon
    StrapL/R   two over-moulded silicone straps: flat at the plate, necking
               down into a 3.2 mm round cord, overlapping at the bottom
    KeeperA/B  two stadium-section metal sleeves that hold the overlapping cords
"""
import numpy as np

MM = 0.001

# ----------------------------------------------------------------- dimensions
A_RING, B_RING = 32.4, 29.5          # centre-line ellipse semi axes
TH_PLATE = (50.0, 130.0)             # plate angular span (deg)
PLATE_W, PLATE_T, PLATE_R = 5.0, 1.2, 0.55   # half width (Z), half thickness, edge radius
PLATE_CROWN = 0.10                   # slight crown of the outer face
CORD_R = 1.6
TAPER_LEN = 14.0
KEEPER_S = 4.1                       # keeper centre arclength from bottom
KEEPER_LEN = 4.2
KEEPER_WALL = 0.75
TIP_S = 10.9                         # cord tip arclength from bottom
PINCH = 0.03
BEZEL_RO, BEZEL_RI = 7.2, 6.34
PEARL_R = 6.30


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


# ----------------------------------------------------------------- base curve
class BaseCurve:
    """Arc-length parametrised ellipse.  s = 0 at the bottom (-Y), s > 0 runs
    counter-clockwise (towards +X)."""

    def __init__(self, n=40000):
        th = np.linspace(-np.pi / 2 - np.pi, -np.pi / 2 + np.pi, n)
        pts = np.stack([A_RING * np.cos(th), B_RING * np.sin(th)], 1)
        d = np.linalg.norm(np.diff(pts, axis=0), axis=1)
        s = np.concatenate([[0], np.cumsum(d)])
        self.total = s[-1]
        self.s = s - self.total / 2
        self.pts = pts
        self.th = th

    def pos(self, s):
        return np.stack([np.interp(s, self.s, self.pts[:, 0]),
                         np.interp(s, self.s, self.pts[:, 1])], -1)

    def s_of_theta(self, deg):
        th = np.radians(deg)
        # map to (-3pi/2, pi/2]
        while th > np.pi / 2:
            th -= 2 * np.pi
        return float(np.interp(th, self.th, self.s))

    def frame(self, s):
        e = 1e-3
        t = self.pos(np.asarray(s) + e) - self.pos(np.asarray(s) - e)
        t /= np.linalg.norm(t, axis=-1, keepdims=True)
        n = np.stack([-t[..., 1], t[..., 0]], -1)       # inward normal (CCW)
        return t, n


CURVE = BaseCurve()


# ------------------------------------------------------------ section helpers
def rounded_rect(w, t, r, m):
    """m points, arclength-uniform, on a rounded rectangle with half-width w
    (returned as 2nd coord, 'z'), half-thickness t (1st coord, 'n') and corner
    radius r.  Start on the +z axis mid-side, counter-clockwise."""
    r = min(r, w, t)
    sw, st = w - r, t - r                 # half straight lengths
    q = np.pi * r / 2
    # segments (z, n): start (w,0) -> up side -> corner -> top ...
    seg = [st, q, 2 * sw, q, 2 * st, q, 2 * sw, q, st]
    cum = np.concatenate([[0], np.cumsum(seg)])
    per = cum[-1]
    u = (np.arange(m) / m) * per
    z = np.empty(m)
    n = np.empty(m)
    for i, uu in enumerate(u):
        k = min(np.searchsorted(cum, uu, side='right') - 1, 8)
        d = uu - cum[k]
        if k == 0:
            z[i], n[i] = w, d
        elif k == 1:
            a = d / r if r > 0 else 0
            z[i], n[i] = sw + r * np.cos(a), st + r * np.sin(a)
        elif k == 2:
            z[i], n[i] = sw - d, t
        elif k == 3:
            a = np.pi / 2 + (d / r if r > 0 else 0)
            z[i], n[i] = -sw + r * np.cos(a), st + r * np.sin(a)
        elif k == 4:
            z[i], n[i] = -w, st - d
        elif k == 5:
            a = np.pi + (d / r if r > 0 else 0)
            z[i], n[i] = -sw + r * np.cos(a), -st + r * np.sin(a)
        elif k == 6:
            z[i], n[i] = -sw + d, -t
        elif k == 7:
            a = 1.5 * np.pi + (d / r if r > 0 else 0)
            z[i], n[i] = sw + r * np.cos(a), -st + r * np.sin(a)
        else:
            z[i], n[i] = w, -st + d
    return np.stack([n, z], 1)


def plate_section(m_corner=14, m_face=10, m_side=3):
    """Explicit rounded-rect section for the metal plate with dense corners and
    a slightly crowned outer (n<0) face.  Returns (M,2) of (n, z)."""
    w, t, r = PLATE_W, PLATE_T, PLATE_R
    sw, st = w - r, t - r
    pts = []

    def arc(cz, cn, a0, a1):
        for a in np.linspace(a0, a1, m_corner, endpoint=False):
            pts.append((cn + r * np.sin(a), cz + r * np.cos(a)))

    def line(z0, n0, z1, n1, k):
        for f in np.linspace(0, 1, k, endpoint=False):
            pts.append((n0 + (n1 - n0) * f, z0 + (z1 - z0) * f))

    line(w, -st, w, st, m_side)
    arc(sw, st, 0, np.pi / 2)
    line(sw, t, -sw, t, m_face)
    arc(-sw, st, np.pi / 2, np.pi)
    line(-w, st, -w, -st, m_side)
    arc(-sw, -st, np.pi, 1.5 * np.pi)
    line(-sw, -t, sw, -t, m_face)
    arc(sw, -st, 1.5 * np.pi, 2 * np.pi)
    p = np.array(pts)
    # crown on the outer face (n negative = outward)
    outer = p[:, 0] < 0
    crown = PLATE_CROWN * (1 - (p[:, 1] / w) ** 2)
    p[outer, 0] -= crown[outer] * np.clip(-p[outer, 0] / t, 0, 1)
    return p


# -------------------------------------------------------------------- sweeps
def sweep(centres, T, N, sections, cap_start=True, cap_end=True, closed_u=False):
    """centres (K,3), T/N (K,3) frames, sections (K,M,2) of (n,z) offsets.
    Returns verts, faces, uvs(per-vertex)."""
    K, M, _ = sections.shape
    Z = np.cross(T, N)
    V = (centres[:, None, :] + sections[:, :, 0:1] * N[:, None, :]
         + sections[:, :, 1:2] * Z[:, None, :]).reshape(-1, 3)
    faces = []
    for i in range(K - 1):
        b0, b1 = i * M, (i + 1) * M
        for k in range(M):
            k2 = (k + 1) % M
            faces.append((b0 + k, b0 + k2, b1 + k2, b1 + k))
    if closed_u:
        b0, b1 = (K - 1) * M, 0
        for k in range(M):
            k2 = (k + 1) % M
            faces.append((b0 + k, b0 + k2, b1 + k2, b1 + k))
    if cap_start:
        faces.append(tuple(range(M - 1, -1, -1)))
    if cap_end:
        faces.append(tuple(range((K - 1) * M, K * M)))
    uu = np.repeat(np.linspace(0, 1, K), M)
    vv = np.tile(np.arange(M) / M, K)
    return V, faces, np.stack([uu, vv], 1)


def frames_from_polyline(P2):
    """P2 (K,2) planar points -> 3D centres, tangents, in-plane left normals."""
    t = np.gradient(P2, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    n = np.stack([-t[:, 1], t[:, 0]], 1)
    z = np.zeros((len(P2), 1))
    return np.hstack([P2, z]), np.hstack([t, z]), np.hstack([n, z])


# --------------------------------------------------------------------- parts
def build_plate():
    s0 = CURVE.s_of_theta(TH_PLATE[0])
    s1 = CURVE.total / 2 + (CURVE.total / 2 + CURVE.s_of_theta(TH_PLATE[1]))
    # s runs from right end (s0) up over the top to the left end.  The curve
    # object wraps at the top, so build positions from theta directly.
    th = np.radians(np.linspace(TH_PLATE[0], TH_PLATE[1], 361))
    P2 = np.stack([A_RING * np.cos(th), B_RING * np.sin(th)], 1)
    C, T, N = frames_from_polyline(P2)
    base = plate_section()
    K = len(C)
    # end fillets: shrink the section along a quarter circle of radius f
    f = 0.22
    nf = 7

    def inset(sec, d):
        out = sec.copy()
        out[:, 0] *= (PLATE_T - d) / PLATE_T
        out[:, 1] *= (PLATE_W - d) / PLATE_W
        return out

    # rebuild cleanly: plate body is shortened by f at both ends, fillet occupies it
    secs = []
    cen = []
    tan = []
    nor = []
    for j in range(nf, 0, -1):          # start cap fillet
        a = j / nf * np.pi / 2
        cen.append(C[0] + T[0] * (f - f * np.sin(a)))
        secs.append(inset(base, f * (1 - np.cos(a))))
        tan.append(T[0]); nor.append(N[0])
    # body between s=f and s=len-f
    seglen = np.linalg.norm(np.diff(P2, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seglen)])
    L = cum[-1]
    keep = (cum >= f) & (cum <= L - f)
    for i in np.where(keep)[0]:
        cen.append(C[i]); secs.append(base); tan.append(T[i]); nor.append(N[i])
    for j in range(1, nf + 1):          # end cap fillet
        a = j / nf * np.pi / 2
        cen.append(C[-1] - T[-1] * (f - f * np.sin(a)))
        secs.append(inset(base, f * (1 - np.cos(a))))
        tan.append(T[-1]); nor.append(N[-1])
    return sweep(np.array(cen), np.array(tan), np.array(nor), np.array(secs))


def strap_centreline(side, ds=0.2):
    """side=+1: strap attached at the right plate end (theta=50), runs down the
    right side, through the keepers, tip on the left.  It rides on the OUTER
    track in the overlap.  side=-1 is the 180-degree-rotated partner (mirror in
    X, inner track)."""
    s_j = CURVE.s_of_theta(TH_PLATE[0])            # junction arclength (>0)
    s = np.arange(s_j, -TIP_S + CORD_R - 1e-6, -ds)  # junction -> tip (minus cap)
    pos = CURVE.pos(s)
    _, n_in = CURVE.frame(s)
    # radial offset: outer track (negative = outward) for side=+1
    blend = smoothstep((s - 7.0) / 20.0)            # 1 far away, 0 in overlap
    pinch = np.exp(-((s - KEEPER_S) / 2.3) ** 4) + np.exp(-((s + KEEPER_S) / 2.3) ** 4)
    off = -(CORD_R * (1 - PINCH * pinch)) * (1 - blend)
    if side < 0:
        off = -off                                  # inner track
    P2 = pos + n_in * off[:, None]
    if side < 0:
        P2 = P2 * np.array([-1.0, 1.0])             # mirror -> left strap
    u = s_j - s                                     # distance from junction
    return P2, u, pinch


def build_strap(side, m=144):
    P2, u, pinch = strap_centreline(side)
    C, T, N = frames_from_polyline(P2)
    # gravity sag of the free side arcs when the ring lies flat (Z down)
    K = len(C)
    secs = np.empty((K, m, 2))
    wj, tj, rj = PLATE_W - 0.07, PLATE_T - 0.07, PLATE_R - 0.05
    for i in range(K):
        x = u[i] / TAPER_LEN
        k = (1 - smoothstep(x)) ** 1.6
        kt = (1 - smoothstep(x * 1.4))
        w = CORD_R + (wj - CORD_R) * k
        t = CORD_R + (tj - CORD_R) * kt
        r = CORD_R + (rj - CORD_R) * (1 - smoothstep(x * 1.15)) ** 1.2
        r = min(r, w, t)
        sec = rounded_rect(w, t, r, m)
        # pinch inside the keepers
        sec[:, 0] *= 1 - PINCH * pinch[i]
        sec[:, 1] *= 1 - 0.5 * PINCH * pinch[i]
        secs[i] = sec
    # entry lip at the junction: small round-over
    nf, f = 5, 0.14
    lead_c, lead_s = [], []
    for j in range(nf, 0, -1):
        a = j / nf * np.pi / 2
        lead_c.append(C[0] + T[0] * (f - f * np.sin(a)) * 1.0)
        sc = secs[0].copy()
        d = f * (1 - np.cos(a))
        sc[:, 0] *= (tj - d) / tj
        sc[:, 1] *= (wj - d) / wj
        lead_s.append(sc)
    # shift the body start by f so the lip does not overlap
    start = int(np.ceil(f / 0.2)) + 1
    # hemispherical tip
    nt = 14
    tip_c, tip_s = [], []
    for j in range(1, nt + 1):
        a = j / nt * np.pi / 2 * 0.985
        tip_c.append(C[-1] + T[-1] * CORD_R * np.sin(a))
        tip_s.append(secs[-1] * np.cos(a))
    cen = np.vstack([np.array(lead_c), C[start:], np.array(tip_c)])
    sec_all = np.concatenate([np.array(lead_s), secs[start:], np.array(tip_s)])
    Tn = np.vstack([np.repeat(T[:1], nf, 0), T[start:], np.repeat(T[-1:], nt, 0)])
    Nn = np.vstack([np.repeat(N[:1], nf, 0), N[start:], np.repeat(N[-1:], nt, 0)])
    if side < 0:
        # mirrored path runs clockwise -> flip normal so that (n,z) stays right handed
        pass
    V, F, UV = sweep(cen, Tn, Nn, sec_all)
    return V, F, UV


def build_keeper(sign, n_around=96, n_prof=40):
    """Stadium tube sleeve centred at s = sign*KEEPER_S."""
    s = sign * KEEPER_S
    c2 = CURVE.pos(np.array([s]))[0]
    t2, n2 = CURVE.frame(np.array([s]))
    t2, n2 = t2[0], n2[0]
    T = np.array([t2[0], t2[1], 0.0])
    N = np.array([n2[0], n2[1], 0.0])
    Z = np.array([0.0, 0.0, 1.0])
    C = np.array([c2[0], c2[1], 0.0])
    ri = CORD_R * (1 - 0.5 * PINCH) + 0.005           # inner radius (Z half width)
    hs = CORD_R * (1 - PINCH) * 2 - ri                  # half straight length
    # stadium centre path (mid wall) parametrised by arclength
    rm = ri + KEEPER_WALL / 2
    per = 4 * hs + 2 * np.pi * rm
    pts, nrm = [], []
    for k in range(n_around):
        d = k / n_around * per
        if d < hs:
            pts.append((d, rm)); nrm.append((0, 1))
        elif d < hs + np.pi * rm:
            a = (d - hs) / rm
            pts.append((hs + rm * np.sin(a), rm * np.cos(a))); nrm.append((np.sin(a), np.cos(a)))
        elif d < 3 * hs + np.pi * rm:
            dd = d - hs - np.pi * rm
            pts.append((hs - dd, -rm)); nrm.append((0, -1))
        elif d < 3 * hs + 2 * np.pi * rm:
            a = (d - 3 * hs - np.pi * rm) / rm
            pts.append((-hs - rm * np.sin(a), -rm * np.cos(a))); nrm.append((-np.sin(a), -np.cos(a)))
        else:
            dd = d - 3 * hs - 2 * np.pi * rm
            pts.append((-hs + dd, rm)); nrm.append((0, 1))
    pts = np.array(pts); nrm = np.array(nrm)          # (n-coord, z-coord)
    # wall profile: rounded rect in (along T = a, wall normal = b)
    prof = rounded_rect(KEEPER_LEN / 2, KEEPER_WALL / 2, 0.26, n_prof)  # (b, a)
    # very slight barrel on the outside for livelier reflections
    V = []
    for k in range(n_around):
        base = C + N * pts[k, 0] + Z * pts[k, 1]
        wn = N * nrm[k, 0] + Z * nrm[k, 1]
        for j in range(n_prof):
            b, a = prof[j]
            bar = 0.04 * (1 - (a / (KEEPER_LEN / 2)) ** 2) if b > 0 else 0.0
            V.append(base + wn * (b + bar) + T * a)
    V = np.array(V)
    F = []
    for k in range(n_around):
        k2 = (k + 1) % n_around
        for j in range(n_prof):
            j2 = (j + 1) % n_prof
            F.append((k * n_prof + j, k * n_prof + j2, k2 * n_prof + j2, k2 * n_prof + j))
    uu = np.repeat(np.arange(n_around) / n_around, n_prof)
    vv = np.tile(np.arange(n_prof) / n_prof, n_around)
    return V, F, np.stack([uu, vv], 1)


def lathe(profile, seg=160, axis_origin_y=0.0):
    """profile: (P,2) of (radius, y) open polyline starting and ending on the
    axis (r=0).  Revolved around the local Y axis."""
    P = len(profile)
    V = []
    ring_index = []
    for i, (r, y) in enumerate(profile):
        if r < 1e-9:
            ring_index.append((len(V), 1))
            V.append((0.0, y, 0.0))
        else:
            ring_index.append((len(V), seg))
            for k in range(seg):
                a = 2 * np.pi * k / seg
                V.append((r * np.cos(a), y, r * np.sin(a)))
    F = []
    for i in range(P - 1):
        (b0, n0), (b1, n1) = ring_index[i], ring_index[i + 1]
        for k in range(seg):
            k2 = (k + 1) % seg
            if n0 == 1 and n1 == 1:
                continue
            if n0 == 1:
                F.append((b0, b1 + k2, b1 + k))
            elif n1 == 1:
                F.append((b0 + k, b0 + k2, b1))
            else:
                F.append((b0 + k, b0 + k2, b1 + k2, b1 + k))
    V = np.array(V)
    ang = np.arctan2(V[:, 2], V[:, 0]) / (2 * np.pi) + 0.5
    UV = np.stack([ang, (V[:, 1] - V[:, 1].min()) / (np.ptp(V[:, 1]) + 1e-9)], 1)
    return V, F, UV


def fillet_arc(cx, cy, r, a0, a1, n=8):
    return [(cx + r * np.cos(a), cy + r * np.sin(a)) for a in np.linspace(a0, a1, n)]


BEZEL_Y = dict(bottom=B_RING - PLATE_T - 0.75,   # dome apex of the sensor back
               wall0=B_RING - PLATE_T - 0.05,
               rim=B_RING + PLATE_T + 1.55,
               seat=B_RING + PLATE_T + 0.35)


def build_bezel():
    yb, yw, yr, ys = BEZEL_Y['bottom'], BEZEL_Y['wall0'], BEZEL_Y['rim'], BEZEL_Y['seat']
    ro, ri = BEZEL_RO, BEZEL_RI
    prof = [(0.0, yb)]
    # shallow dome of the sensor back
    Rd = 5.9
    for r in np.linspace(0.5, Rd, 14):
        prof.append((r, yb + (yw - 0.25 - yb) * (r / Rd) ** 2.2))
    # bottom outer fillet up to the wall
    prof += fillet_arc(ro - 0.9, yw + 0.65, 0.9, -np.pi / 2 + 0.25, 0, 12)
    # top outer fillet
    prof += fillet_arc(ro - 0.38, yr - 0.38, 0.38, 0, np.pi / 2, 12)
    # flat rim then inner fillet into the bore
    prof += fillet_arc(ri + 0.16, yr - 0.16, 0.16, np.pi / 2, np.pi, 8)
    prof += [(ri, ys + 0.05), (ri - 0.02, ys), (0.0, ys)]
    return lathe(np.array(prof))


def build_pearl():
    ys, yr = BEZEL_Y['seat'], BEZEL_Y['rim']
    yg = yr - 0.22                      # girdle just below the metal rim
    h = 1.15                            # dome height
    R = (PEARL_R ** 2 + h ** 2) / (2 * h)
    prof = [(0.0, ys + 0.01), (PEARL_R - 0.05, ys + 0.01), (PEARL_R, ys + 0.06)]
    # girdle fillet
    a_edge = np.arcsin((PEARL_R - 0.0) / R)
    prof += fillet_arc(PEARL_R - 0.22, yg - 0.05, 0.22, 0, np.pi / 2 - a_edge * 0.9, 7)
    r_start = prof[-1][0]
    y_start = prof[-1][1]
    cy = y_start - np.sqrt(max(R ** 2 - r_start ** 2, 0))
    for r in np.linspace(r_start, 0.0, 40)[1:]:
        prof.append((r, cy + np.sqrt(R ** 2 - r ** 2)))
    return lathe(np.array(prof), seg=192)


def build_all():
    parts = {}
    parts['Plate'] = build_plate()
    parts['Bezel'] = build_bezel()
    parts['Pearl'] = build_pearl()
    parts['StrapR'] = build_strap(+1)
    parts['StrapL'] = build_strap(-1)
    parts['KeeperA'] = build_keeper(+1)
    parts['KeeperB'] = build_keeper(-1)
    return parts


def resting_transform(parts):
    """Find the pose of the bracelet lying on a horizontal plane (local Z up):
    it rests on the bezel wall and the two keepers.  Returns a 4x4 matrix
    (in mm) = translate(z) * rotX(tilt)."""
    mod = np.vstack([parts['Bezel'][0], parts['Plate'][0]])
    keep = np.vstack([parts['KeeperA'][0], parts['KeeperB'][0]])

    def minz(V, a):
        return (V[:, 1] * np.sin(a) + V[:, 2] * np.cos(a)).min()

    lo, hi = 0.0, np.radians(15)
    for _ in range(60):
        mid = (lo + hi) / 2
        if minz(mod, mid) < minz(keep, mid):
            lo = mid
        else:
            hi = mid
    a = (lo + hi) / 2
    z0 = -minz(keep, a)
    M = np.eye(4)
    M[1, 1], M[1, 2] = np.cos(a), -np.sin(a)
    M[2, 1], M[2, 2] = np.sin(a), np.cos(a)
    M[2, 3] = z0
    return M, a
