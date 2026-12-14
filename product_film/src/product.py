"""
Procedural geometry of the wellness bracelet, reconstructed from the 6-view
reference sheet (dimensions were measured in pixels on the sheet and scaled so
that the ring is 68 mm wide).  All dimensions in millimetres.

Local frame of the bracelet:
    ring lies in the XY plane, sensor module at +Y, keepers at -Y,
    Z is the ring axis (= width direction of the metal bar).

Parts
    Plate      thick, pillow-edged rose-gold bar that follows the ring
    Bezel      turned rose-gold housing (lathe) sunk through the bar, stepped lip
    Pearl      low-dome mother-of-pearl cabochon
    Strap      ONE over-moulded silicone band: flat at the bar ends, necking
               into a 4.2 mm round cord that runs all the way round
    Bar        short separate length of the same cord lying against the outside
               of the ring at the bottom, both ends free
    KeeperA/B  two closed stadium-section sleeves that hold ring cord + bar

`assemble()` returns the parts in their RESTING pose on a horizontal table
(z = 0): the rigid module rests on its bezel wall, the keepers lie flat, and the
flexible silicone sags from the module down onto the table.
"""
import numpy as np

MM = 0.001

# ------------------------------------------------- dimensions (mm, measured)
A_RING, B_RING, N_SUPER = 31.9, 26.6, 2.7      # centre-line superellipse
CORD_R = 2.1
PLATE_X = 21.25                                # half chord of the metal bar
PLATE_W, PLATE_T, PLATE_R = 3.85, 2.05, 1.15   # half width (Z), half thickness, edge radius
PLATE_CROWN = 0.14
TAPER_LEN = 13.0
KEEPER_S = 4.6                                 # keeper centre arclength from the bottom
KEEPER_LEN = 4.8
KEEPER_WALL = 1.0
BAR_HALF = 9.9                                 # half length of the short bar (to the tip)
PINCH = 0.045
BEZEL_RO, BEZEL_RI = 6.65, 5.70
PEARL_R = 5.66
RIM_ABOVE = 2.5                                # rim height above the bar's outer face
MODULE_TILT = np.radians(3.2)                  # resting tilt of the rigid module
SAG_LEN = 30.0


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


# ----------------------------------------------------------------- base curve
class BaseCurve:
    """Arc-length parametrised superellipse.  s = 0 at the bottom (-Y), s > 0
    runs counter-clockwise (towards +X).  s in (-total/2, total/2]."""

    def __init__(self, n=200001):
        th = np.linspace(-np.pi / 2 - np.pi, -np.pi / 2 + np.pi, n)
        c, s_ = np.cos(th), np.sin(th)
        e = 2.0 / N_SUPER
        pts = np.stack([A_RING * np.sign(c) * np.abs(c) ** e, B_RING * np.sign(s_) * np.abs(s_) ** e], 1)
        d = np.linalg.norm(np.diff(pts, axis=0), axis=1)
        s = np.concatenate([[0], np.cumsum(d)])
        self.total = s[-1]
        self.s = s - self.total / 2
        self.pts = pts

    def pos(self, s):
        s = np.asarray(s, float)
        return np.stack([np.interp(s, self.s, self.pts[:, 0]),
                         np.interp(s, self.s, self.pts[:, 1])], -1)

    def frame(self, s, e=0.15):
        s = np.asarray(s, float)
        t = self.pos(s + e) - self.pos(s - e)
        t /= np.linalg.norm(t, axis=-1, keepdims=True)
        n = np.stack([-t[..., 1], t[..., 0]], -1)       # inward normal (CCW travel)
        return t, n

    def s_at_x_top(self, x):
        """arclength of the point on the upper half with the given x (>0 -> s>0)."""
        m = self.pts[:, 1] > 0
        xs, ss = self.pts[m, 0], self.s[m]
        # on the upper half x decreases monotonically with theta; s is discontinuous
        # at the top (wraps), so handle the two sides separately
        if x >= 0:
            mm = ss > 0
            return float(np.interp(x, xs[mm][::-1], ss[mm][::-1]))
        mm = ss < 0
        return float(np.interp(x, xs[mm][::-1], ss[mm][::-1]))


CURVE = BaseCurve()
S_J = CURVE.s_at_x_top(PLATE_X)                 # junction arclength (right side, >0)


def top_polyline(ds=0.12):
    """Centre-line over the top from the right bar end to the left bar end,
    uniformly sampled; returns (K,2)."""
    half = CURVE.total / 2
    n = int(np.ceil(2 * (half - S_J) / ds)) + 1
    d = np.linspace(0, 2 * (half - S_J), n)
    s = S_J + d
    s = np.where(s > half, s - CURVE.total, s)
    return CURVE.pos(s)


# ------------------------------------------------------------ section helpers
def rounded_rect(w, t, r, m):
    """m points, arclength-uniform, on a rounded rectangle with half-width w
    (2nd coord, 'z'), half-thickness t (1st coord, 'n') and corner radius r.
    Starts mid-side on +z, runs towards +n."""
    r = min(r, w, t)
    sw, st = w - r, t - r
    q = np.pi * r / 2
    seg = [st, q, 2 * sw, q, 2 * st, q, 2 * sw, q, st]
    cum = np.concatenate([[0], np.cumsum(seg)])
    u = (np.arange(m) / m) * cum[-1]
    z = np.empty(m); n = np.empty(m)
    for i, uu in enumerate(u):
        k = min(np.searchsorted(cum, uu, side='right') - 1, 8)
        d = uu - cum[k]
        a = d / r if r > 0 else 0.0
        if k == 0:
            z[i], n[i] = w, d
        elif k == 1:
            z[i], n[i] = sw + r * np.cos(a), st + r * np.sin(a)
        elif k == 2:
            z[i], n[i] = sw - d, t
        elif k == 3:
            z[i], n[i] = -sw + r * np.cos(np.pi / 2 + a), st + r * np.sin(np.pi / 2 + a)
        elif k == 4:
            z[i], n[i] = -w, st - d
        elif k == 5:
            z[i], n[i] = -sw + r * np.cos(np.pi + a), -st + r * np.sin(np.pi + a)
        elif k == 6:
            z[i], n[i] = -sw + d, -t
        elif k == 7:
            z[i], n[i] = sw + r * np.cos(1.5 * np.pi + a), -st + r * np.sin(1.5 * np.pi + a)
        else:
            z[i], n[i] = w, -st + d
    return np.stack([n, z], 1)


def plate_section(m=176):
    """Pillow-edged bar section with a crowned outer (n<0) and inner face."""
    p = rounded_rect(PLATE_W, PLATE_T, PLATE_R, m)
    crown = PLATE_CROWN * (1 - (p[:, 1] / PLATE_W) ** 2)
    p[:, 0] += np.sign(p[:, 0]) * crown * np.clip(np.abs(p[:, 0]) / PLATE_T, 0, 1)
    return p


# -------------------------------------------------------------------- sweeps
def sweep(centres, T, N, sections, cap_start=True, cap_end=True):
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
    if cap_start:
        faces.append(tuple(range(M - 1, -1, -1)))
    if cap_end:
        faces.append(tuple(range((K - 1) * M, K * M)))
    uu = np.repeat(np.linspace(0, 1, K), M)
    vv = np.tile(np.arange(M) / M, K)
    return V, faces, np.stack([uu, vv], 1)


def frames_from_polyline(P2):
    t = np.gradient(P2, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    n = np.stack([-t[:, 1], t[:, 0]], 1)
    z = np.zeros((len(P2), 1))
    return np.hstack([P2, z]), np.hstack([t, z]), np.hstack([n, z])


def end_fillet(C0, T0, N0, section, half_n, half_z, f, nf, sign):
    """Stations that round the end of a swept bar over a quarter circle of
    radius f.  sign=+1: stations run from the cap inwards (start of sweep)."""
    cen, secs = [], []
    order = range(nf, 0, -1) if sign > 0 else range(1, nf + 1)
    for j in order:
        a = j / nf * np.pi / 2
        cen.append(C0 + sign * T0 * (f - f * np.sin(a)))
        d = f * (1 - np.cos(a))
        sc = section.copy()
        sc[:, 0] *= (half_n - d) / half_n
        sc[:, 1] *= (half_z - d) / half_z
        secs.append(sc)
    return cen, secs


# --------------------------------------------------------------------- parts
def build_plate():
    P2 = top_polyline()
    C, T, N = frames_from_polyline(P2)
    base = plate_section()
    f, nf = 0.30, 8
    seglen = np.linalg.norm(np.diff(P2, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seglen)])
    L = cum[-1]
    keep = np.where((cum >= f) & (cum <= L - f))[0]
    c0, s0 = end_fillet(C[0], T[0], N[0], base, PLATE_T, PLATE_W, f, nf, +1)
    c1, s1 = end_fillet(C[-1], T[-1], N[-1], base, PLATE_T, PLATE_W, f, nf, -1)
    cen = np.vstack([np.array(c0), C[keep], np.array(c1)])
    secs = np.concatenate([np.array(s0), np.repeat(base[None], len(keep), 0), np.array(s1)])
    Tn = np.vstack([np.repeat(T[:1], nf, 0), T[keep], np.repeat(T[-1:], nf, 0)])
    Nn = np.vstack([np.repeat(N[:1], nf, 0), N[keep], np.repeat(N[-1:], nf, 0)])
    V, F, UV = sweep(cen, Tn, Nn, secs)
    return V, F, UV, None


def pinch_profile(s):
    return np.exp(-((s - KEEPER_S) / 2.6) ** 4) + np.exp(-((s + KEEPER_S) / 2.6) ** 4)


def bulge_profile(s):
    """rubber squeezed out next to the sleeves"""
    out = 0
    for c in (KEEPER_S, -KEEPER_S):
        for e in (-1, 1):
            out = out + np.exp(-((s - (c + e * (KEEPER_LEN / 2 + 0.9))) / 0.9) ** 2)
    return out


def build_strap(m=160, ds=0.18):
    """The moulded band: from the right bar end, down and round the bottom,
    up to the left bar end.  Returns extra per-vertex arrays (u_min, s)."""
    n = int(np.ceil(2 * S_J / ds)) + 1
    s = np.linspace(S_J, -S_J, n)
    P2 = CURVE.pos(s)
    C, T, N = frames_from_polyline(P2)
    u = np.minimum(S_J - s, s + S_J)                 # distance from the nearer junction
    wj, tj, rj = PLATE_W - 0.11, PLATE_T - 0.11, PLATE_R - 0.08
    pin, bul = pinch_profile(s), bulge_profile(s)
    secs = np.empty((n, m, 2))
    for i in range(n):
        x = u[i] / TAPER_LEN
        k = (1 - smoothstep(x)) ** 1.35
        w = CORD_R + (wj - CORD_R) * k
        t = CORD_R + (tj - CORD_R) * (1 - smoothstep(x * 1.3))
        r = CORD_R + (rj - CORD_R) * (1 - smoothstep(x * 1.1)) ** 1.2
        sec = rounded_rect(w, t, min(r, w, t), m)
        g = 1 - PINCH * pin[i] + 0.018 * bul[i]
        # squeezed against the neighbouring cord: flattened on the outer side
        sec[:, 0] *= g
        sec[:, 1] *= 1 - 0.4 * PINCH * pin[i] + 0.012 * bul[i]
        secs[i] = sec
    f, nf = 0.16, 5
    c0, s0 = end_fillet(C[0], T[0], N[0], secs[0], tj, wj, f, nf, +1)
    c1, s1 = end_fillet(C[-1], T[-1], N[-1], secs[-1], tj, wj, f, nf, -1)
    k0 = int(np.ceil(f / ds)) + 1
    body = slice(k0, n - k0)
    cen = np.vstack([np.array(c0), C[body], np.array(c1)])
    sec_all = np.concatenate([np.array(s0), secs[body], np.array(s1)])
    Tn = np.vstack([np.repeat(T[:1], nf, 0), T[body], np.repeat(T[-1:], nf, 0)])
    Nn = np.vstack([np.repeat(N[:1], nf, 0), N[body], np.repeat(N[-1:], nf, 0)])
    u_st = np.concatenate([np.zeros(nf), u[body], np.zeros(nf)])
    s_st = np.concatenate([np.full(nf, s[0]), s[body], np.full(nf, s[-1])])
    V, F, UV = sweep(cen, Tn, Nn, sec_all)
    extra = dict(u=np.repeat(u_st, m), s=np.repeat(s_st, m))
    return V, F, UV, extra


def build_bar(m=128, ds=0.18):
    """Short free length of cord on the outside of the ring, through both sleeves."""
    half = BAR_HALF - CORD_R
    n = int(np.ceil(2 * half / ds)) + 1
    s = np.linspace(half, -half, n)
    pos = CURVE.pos(s)
    _, n_in = CURVE.frame(s)
    pin, bul = pinch_profile(s), bulge_profile(s)
    off = -2 * CORD_R * (1 - PINCH * pin)             # outward by one (squeezed) diameter
    P2 = pos + n_in * off[:, None]
    C, T, N = frames_from_polyline(P2)
    secs = np.empty((n, m, 2))
    circ = rounded_rect(CORD_R, CORD_R, CORD_R, m)
    for i in range(n):
        sec = circ.copy()
        sec[:, 0] *= 1 - PINCH * pin[i] + 0.018 * bul[i]
        sec[:, 1] *= 1 - 0.4 * PINCH * pin[i] + 0.012 * bul[i]
        secs[i] = sec
    nt = 16
    def tip(Cc, Tt, sec, sign):
        cen, ss = [], []
        order = range(nt, 0, -1) if sign > 0 else range(1, nt + 1)
        for j in order:
            a = j / nt * np.pi / 2 * 0.985
            # moulded ends are slightly flatter than a hemisphere
            cen.append(Cc - sign * Tt * CORD_R * 0.82 * np.sin(a))
            ss.append(sec * np.cos(a) ** 0.85)
        return cen, ss
    c0, s0 = tip(C[0], T[0], secs[0], +1)
    c1, s1 = tip(C[-1], T[-1], secs[-1], -1)
    cen = np.vstack([np.array(c0), C, np.array(c1)])
    sec_all = np.concatenate([np.array(s0), secs, np.array(s1)])
    Tn = np.vstack([np.repeat(T[:1], nt, 0), T, np.repeat(T[-1:], nt, 0)])
    Nn = np.vstack([np.repeat(N[:1], nt, 0), N, np.repeat(N[-1:], nt, 0)])
    V, F, UV = sweep(cen, Tn, Nn, sec_all)
    return V, F, UV, None


def keeper_frame(sign):
    s = sign * KEEPER_S
    c2 = CURVE.pos(np.array([s]))[0]
    t2, n2 = CURVE.frame(np.array([s]))
    T = np.array([t2[0][0], t2[0][1], 0.0])
    N = np.array([n2[0][0], n2[0][1], 0.0])
    # sleeve centre sits between the ring cord (on the curve) and the bar (outside)
    C = np.array([c2[0], c2[1], 0.0]) - N * CORD_R * (1 - PINCH)
    return C, T, N


def build_keeper(sign, n_around=128, n_prof=56):
    """Closed stadium-section sleeve with generously rounded, slightly barrelled
    outside (a tumbled, polished stamping)."""
    C, T, N = keeper_frame(sign)
    Z = np.array([0.0, 0.0, 1.0])
    ri = CORD_R * (1 - 0.4 * PINCH) + 0.006             # inner radius = Z half width
    hs = 2 * CORD_R * (1 - PINCH) - ri + 0.004           # half straight length (radial)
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
    pts = np.array(pts); nrm = np.array(nrm)
    prof = rounded_rect(KEEPER_LEN / 2, KEEPER_WALL / 2, 0.44, n_prof)     # (b, a)
    V = []
    for k in range(n_around):
        base = C + N * pts[k, 0] + Z * pts[k, 1]
        wn = N * nrm[k, 0] + Z * nrm[k, 1]
        for j in range(n_prof):
            b, a = prof[j]
            bar = 0.10 * (1 - (a / (KEEPER_LEN / 2)) ** 2) if b > 0 else 0.0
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
    return V, F, np.stack([uu, vv], 1), None


def lathe(profile, seg=192):
    """profile (P,2) of (radius, y), starting and ending on the axis; revolved
    around local Y."""
    V, ring = [], []
    for r, y in profile:
        if r < 1e-9:
            ring.append((len(V), 1)); V.append((0.0, y, 0.0))
        else:
            ring.append((len(V), seg))
            for k in range(seg):
                a = 2 * np.pi * k / seg
                V.append((r * np.cos(a), y, r * np.sin(a)))
    F = []
    for i in range(len(profile) - 1):
        (b0, n0), (b1, n1) = ring[i], ring[i + 1]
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


def arc(cx, cy, r, a0, a1, n=10):
    return [(cx + r * np.cos(a), cy + r * np.sin(a)) for a in np.linspace(a0, a1, n)]


Y_OUT = B_RING + PLATE_T + PLATE_CROWN          # outer face of the bar at the top
Y_IN = B_RING - PLATE_T - PLATE_CROWN           # wrist-side face
BEZEL_Y = dict(boss=Y_IN - 0.85, wall0=Y_IN + 0.15, rim=Y_OUT + RIM_ABOVE, seat=Y_OUT + RIM_ABOVE - 1.25)


def build_bezel():
    yb, yw, yr, ys = BEZEL_Y['boss'], BEZEL_Y['wall0'], BEZEL_Y['rim'], BEZEL_Y['seat']
    ro, ri = BEZEL_RO, BEZEL_RI
    prof = [(0.0, yb)]
    Rd = ro - 1.2                                      # shallow domed boss on the wrist side
    for r in np.linspace(0.6, Rd, 16):
        prof.append((r, yb + (yw - 0.35 - yb) * (r / Rd) ** 2.4))
    prof += arc(ro - 1.2, yw + 0.85, 1.2, -np.pi / 2 + 0.2, 0, 14)[:-1]
    # very slightly barrelled wall
    y0, y1 = yw + 0.85, yr - 0.95
    for yy in np.linspace(y0, y1, 9):
        tt = (yy - y0) / (y1 - y0)
        prof.append((ro + 0.045 * np.sin(np.pi * tt), yy))
    # stepped lip: shoulder fillet, small land, then the raised inner lip
    step = 0.42
    prof += arc(ro - 0.38, yr - 0.95, 0.38, 0, np.pi / 2, 10)[1:]          # top of outer wall -> shoulder
    prof += [(ro - step + 0.02, yr - 0.57)]
    prof += arc(ro - step + 0.14, yr - 0.43, 0.14, np.pi, np.pi / 2, 6)    # concave corner up to the lip
    prof += arc(ro - step - 0.08 + 0.0, yr - 0.20, 0.20, np.pi / 2 - 0.9, np.pi / 2, 5)[1:]
    lip_r = ro - step - 0.08
    prof += arc(ri + 0.17, yr - 0.17, 0.17, np.pi / 2, np.pi, 8)            # lip crown into the bore
    prof += [(ri, ys + 0.08), (ri - 0.03, ys), (0.0, ys)]
    # clean up: radii must not go negative / unsorted duplicates
    out = [prof[0]]
    for p in prof[1:]:
        if abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) > 1e-4:
            out.append(p)
    V, F, UV = lathe(np.array(out))
    return V, F, UV, None


def build_pearl():
    ys, yr = BEZEL_Y['seat'], BEZEL_Y['rim']
    yg = yr - 0.16                         # girdle sits just under the metal lip
    h = 1.25                               # dome height above the girdle (proud cabochon)
    R = (PEARL_R ** 2 + h ** 2) / (2 * h)
    prof = [(0.0, ys + 0.012), (PEARL_R - 0.06, ys + 0.012), (PEARL_R, ys + 0.07), (PEARL_R, yg - 0.30)]
    prof += arc(PEARL_R - 0.30, yg - 0.30, 0.30, 0, np.pi / 2 * 0.72, 8)[1:]
    r0, y0 = prof[-1]
    cy = y0 - np.sqrt(R ** 2 - r0 ** 2)
    for r in np.linspace(r0, 0.0, 44)[1:]:
        prof.append((r, cy + np.sqrt(R ** 2 - r ** 2)))
    V, F, UV = lathe(np.array(prof), seg=224)
    return V, F, UV, None


def build_all():
    return dict(Plate=build_plate(), Bezel=build_bezel(), Pearl=build_pearl(), Strap=build_strap(),
                Bar=build_bar(), KeeperA=build_keeper(+1), KeeperB=build_keeper(-1))


MODULE_PARTS = ('Plate', 'Bezel', 'Pearl')


def module_matrix(parts):
    """4x4 (mm) pose of the rigid module resting on its bezel wall, tilted so
    the pearl looks slightly upwards."""
    a = MODULE_TILT
    M = np.eye(4)
    M[1, 1], M[1, 2] = np.cos(a), -np.sin(a)
    M[2, 1], M[2, 2] = np.sin(a), np.cos(a)
    mod = np.vstack([parts[k][0] for k in MODULE_PARTS])
    z = mod[:, 1] * np.sin(a) + mod[:, 2] * np.cos(a)
    M[2, 3] = -z.min()
    return M


def keeper_height(parts):
    return -min(parts['KeeperA'][0][:, 2].min(), parts['KeeperB'][0][:, 2].min())


def flat_height(s, hk):
    """Centre-line height of a cord lying on the table; lifted to the sleeve
    centre near the keepers."""
    k = 1 - smoothstep((np.abs(s) - 9.0) / 14.0)
    return CORD_R + 0.03 + (hk - CORD_R - 0.03) * k


def assemble():
    """Parts in the resting pose (mm, table at z=0).  Returns (parts, info)."""
    parts = build_all()
    M = module_matrix(parts)
    hk = keeper_height(parts)
    out = {}
    for k in MODULE_PARTS:
        V, F, UV, _ = parts[k]
        Vh = np.c_[V, np.ones(len(V))] @ M.T
        out[k] = (Vh[:, :3], F, UV)
    for k in ('KeeperA', 'KeeperB', 'Bar'):
        V, F, UV, _ = parts[k]
        V = V.copy(); V[:, 2] += hk
        out[k] = (V, F, UV)
    V, F, UV, ex = parts['Strap']
    Vmod = (np.c_[V, np.ones(len(V))] @ M.T)[:, :3]
    Vflat = V.copy(); Vflat[:, 2] += flat_height(ex['s'], hk)
    w = (1 - smoothstep(ex['u'] / SAG_LEN))[:, None]
    out['Strap'] = (w * Vmod + (1 - w) * Vflat, F, UV)
    info = dict(module_matrix=M, keeper_height=hk, min_z={k: float(v[0][:, 2].min()) for k, v in out.items()})
    return out, info


if __name__ == '__main__':
    parts, info = assemble()
    for k, (V, F, UV) in parts.items():
        print(k, V.shape, len(F), V.min(0).round(2), V.max(0).round(2))
    print(info['min_z'], 'keeper h', info['keeper_height'], 'S_J', S_J, 'perimeter', CURVE.total)
