"""
Shot list and camera choreography (30 s @ 24 fps = 720 frames).

Every camera move is defined the way a camera operator would set it up on a
slider / jib: a look-at target on the product, an orbit azimuth and elevation,
a distance, with gentle in-motion easing, a touch of fluid-head drift, optical
focus pulls and lens breathing.
"""
import math
import numpy as np
from mathutils import Vector, Quaternion, Matrix

FPS = 24
TOTAL_FRAMES = 720
MM = 0.001

SHOTS = [
    dict(name='S1_macro_open',   start=1,   end=96),
    dict(name='S2_pearl',        start=97,  end=192),
    dict(name='S3_pull_back',    start=193, end=288),
    dict(name='S4_keepers',      start=289, end=384),
    dict(name='S5_junction',     start=385, end=480),
    dict(name='S6_top_down',     start=481, end=576),
    dict(name='S7_hero',         start=577, end=720),
]

# bracelet-local feature points (mm)
PT = dict(
    pearl=(0.0, 32.6, 0.0),
    plate=(0.0, 30.7, 0.0),
    centre=(0.0, 0.0, 0.0),
    keeperA=(4.1, -29.4, 0.0),
    keeperB=(-4.1, -29.4, 0.0),
    junctionR=(20.83, 22.60, 0.0),
)


def lerp(a, b, t):
    return a + (b - a) * t


def sstep(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def ease_running(t, k=0.35):
    """Mostly constant speed (the move is already running at the cut) with a
    little speed variation."""
    return lerp(t, sstep(t), k)


def ease_out(t, p=2.0):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** p


def drift(seed, t, amp):
    """Very small smooth wander (operator / fluid head), 3 components."""
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 2 * math.pi, (3, 3))
    fr = rng.uniform(0.07, 0.33, (3, 3))
    out = []
    for i in range(3):
        v = sum(math.sin(2 * math.pi * fr[i, j] * t + ph[i, j]) / (j + 1) for j in range(3))
        out.append(amp * v / 1.8)
    return Vector(out)


def frame_axes(W):
    R = W.to_3x3()
    em = R @ Vector((0, 1, 0)); em.z = 0; em.normalize()      # module direction (horizontal)
    et = R @ Vector((1, 0, 0)); et.z = 0; et.normalize()      # tangent
    return em, et, Vector((0, 0, 1))


def wpt(W, p):
    return W @ (Vector(p) * MM)


def orbit(W, target, az_deg, el_deg, dist):
    em, et, up = frame_axes(W)
    az, el = math.radians(az_deg), math.radians(el_deg)
    d = (em * math.cos(az) + et * math.sin(az)) * math.cos(el) + up * math.sin(el)
    return target + d * dist


def look_quat(loc, target, roll=0.0):
    d = (target - loc).normalized()
    q = d.to_track_quat('-Z', 'Y')
    if roll:
        q = q @ Quaternion((0, 0, 1), roll)
    return q


def camera_state(shot, f, W):
    n = shot['name']
    t = (f - shot['start']) / (shot['end'] - shot['start'])      # may slightly exceed 0..1 (pre/post roll)
    tc = min(max(t, 0.0), 1.0)
    tsec = (f - shot['start']) / FPS
    e = ease_running(tc) + (t - tc)                                # extrapolate linearly outside
    roll = 0.0
    breathe_ref = None

    if n == 'S1_macro_open':
        lens, fstop = 100.0, 4.0
        tgt = wpt(W, (lerp(-10.0, 1.5, e), 31.0, 0.5))
        loc = orbit(W, tgt, lerp(-34.0, -15.0, e), lerp(9.5, 10.5, e), lerp(0.212, 0.186, e))
        loc += drift(11, tsec, 0.00012)
        # focus eases in from ~9 mm short of the subject
        fo = lerp(-0.009, 0.0, sstep(tc / 0.42))
        focus = (tgt - loc).length + fo - 0.0015
        breathe_ref = 0.2
    elif n == 'S2_pearl':
        lens, fstop = 100.0, 8.0
        tgt = wpt(W, (lerp(1.2, -0.3, e), 32.4, lerp(-0.4, 0.2, e)))
        loc = orbit(W, tgt, lerp(-18.0, -6.0, e), lerp(13.0, 17.0, e), lerp(0.122, 0.110, e))
        loc += drift(12, tsec, 0.00008)
        focus = (wpt(W, (0, 32.9, 0)) - loc).length
        breathe_ref = 0.116
    elif n == 'S3_pull_back':
        lens, fstop = 85.0, 4.0
        tgt = wpt(W, (lerp(0.0, 3.0, e), lerp(30.0, 6.0, e), 0.0))
        loc = orbit(W, tgt, lerp(7.0, -9.0, e), lerp(11.0, 24.0, e), lerp(0.25, 0.60, e))
        loc += drift(13, tsec, 0.0002)
        focus = (wpt(W, PT['pearl']) - loc).length
        breathe_ref = 0.42
    elif n == 'S4_keepers':
        lens, fstop = 100.0, 3.5
        em, et, up = frame_axes(W)
        mid = wpt(W, (0.0, -30.5, 0.0))
        phi = math.radians(lerp(50.0, 58.0, e))        # angle off the cord axis, seen from outside the ring
        el = math.radians(lerp(29.0, 32.0, e))
        d = (et * math.cos(phi) - em * math.sin(phi)) * math.cos(el) + up * math.sin(el)
        tgt = mid + et * lerp(-0.001, 0.0015, e)
        loc = tgt + d * lerp(0.106, 0.100, e)
        loc += drift(14, tsec, 0.00008)
        fa = (wpt(W, (4.1, -32.2, 2.2)) - loc).length      # front keeper, top/outer edge
        fb = (wpt(W, (-4.1, -32.2, 2.2)) - loc).length     # rear keeper, top/outer edge
        k = sstep((tc - 0.33) / 0.36)                      # hold rear, pull, hold front
        focus = lerp(fb, fa, k)
        breathe_ref = (fa + fb) / 2
    elif n == 'S5_junction':
        lens, fstop = 100.0, 5.6
        tgt = wpt(W, (lerp(13.0, 27.0, e), lerp(27.5, 15.5, e), 0.0))
        loc = orbit(W, tgt, lerp(20.0, 52.0, e), lerp(11.0, 10.0, e), lerp(0.135, 0.128, e))
        loc += drift(15, tsec, 0.00008)
        focus = (tgt - loc).length - 0.002
        breathe_ref = 0.13
    elif n == 'S6_top_down':
        lens, fstop = 50.0, 8.0
        c = wpt(W, (2.0, 2.0, 0.0))
        h = lerp(0.300, 0.268, e)
        loc = Vector((c.x + lerp(0.012, 0.004, e), c.y + lerp(-0.006, 0.0, e), h))
        loc += drift(16, tsec, 0.0002)
        roll = math.radians(lerp(-3.0, 3.5, e))
        q = Quaternion((0, 0, 1), roll)
        focus = h - 0.004
        return dict(loc=loc, quat=q, lens=lens, focus=focus, fstop=fstop)
    elif n == 'S7_hero':
        lens, fstop = 85.0, 6.3
        e = ease_out(tc, 2.2) + (t - tc) * 0.0
        em, et, up = frame_axes(W)
        centre = wpt(W, (0.0, 4.0, 0.0))
        az = lerp(-22.0, -15.0, e)
        el_ = lerp(21.0, 23.0, e)
        dist = lerp(0.50, 0.445, e)
        loc = orbit(W, centre, az, el_, dist)
        # aim to the right of the product so it sits on the left third
        view = (centre - loc).normalized()
        right = view.cross(up).normalized()
        tgt = centre + right * lerp(0.050, 0.046, e) + up * 0.004
        loc += drift(17, tsec, 0.00015)
        focus = (wpt(W, (0, 31.0, 0)) - loc).length + 0.003
        breathe_ref = 0.5
    else:
        raise KeyError(n)

    q = look_quat(loc, tgt, roll)
    if breathe_ref:
        lens = lens * (1 + 0.25 * (breathe_ref / focus - 1))
    return dict(loc=loc, quat=q, lens=lens, focus=focus, fstop=fstop)


def shot_of_frame(f):
    for s in SHOTS:
        if s['start'] <= f <= s['end']:
            return s
    return SHOTS[-1]
