"""
Shot list and camera choreography (30 s @ 24 fps = 720 frames).

Every move is set up the way it would be on a real macro stage: slider, jib or
orbit arm with a fluid head.  Moves start already running at the cut or ramp
up, and they settle before the outgoing cut; a little operator drift, a trace
of mechanical vibration, optical focus pulls with a small overshoot, and lens
breathing are part of the camera model.

`W` is a dict of two world frames delivered by build_scene:
    W['mod']   rigid sensor module in its (slightly tilted) resting pose
    W['flat']  the keepers / lower cord lying flat on the stone
Feature points are given in bracelet-local millimetres in one of those frames.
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

# local feature points (mm); frame 'mod' unless noted
Y_FACE = 29.05         # outer face of the metal bar (crown)
Y_RIM = 30.6           # bezel rim
Y_PEARL = 31.3         # pearl apex
PT = dict(
    pearl=(0.0, Y_PEARL, 0.0),
    face=(0.0, Y_FACE, 0.0),
    centre=(0.0, 0.0, 0.0),
    junctionR=(21.25, 22.9, 0.0),
)


def lerp(a, b, t):
    return a + (b - a) * t


def sstep(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def ease_out(t, p=2.0):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** p


def move_settle(t, land=0.86, run_in=0.0):
    """0..1 progress of a move that lands at `land` and then only creeps.
    run_in > 0: the move is already running at the cut."""
    t = min(max(t, 0.0), 1.0)
    x = min(t / land, 1.0)
    if run_in > 0:
        x0 = run_in
        e = (sstep(x0 + (1 - x0) * x) - sstep(x0)) / (1 - sstep(x0))
    else:
        e = sstep(x)
    return 0.93 * e + 0.07 * t          # the rig never comes to a dead stop


def wobble(seed, t, n=3, f_lo=0.07, f_hi=0.33):
    """Smooth pseudo-random 3-vector in about [-1, 1]."""
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 2 * math.pi, (3, n))
    fr = rng.uniform(f_lo, f_hi, (3, n))
    out = []
    for i in range(3):
        v = sum(math.sin(2 * math.pi * fr[i, j] * t + ph[i, j]) / (j + 1) for j in range(n))
        out.append(v / 1.8)
    return Vector(out)


def drift(seed, t, amp):
    """operator / fluid-head wander (metres)"""
    return wobble(seed, t) * amp


def vibration(seed, t, amp_rad):
    """residual mechanical vibration of the rig: 2-7 Hz, a fraction of a pixel"""
    w = wobble(seed + 100, t, n=4, f_lo=2.0, f_hi=7.0) * amp_rad
    return Quaternion((1, 0, 0), w.x) @ Quaternion((0, 1, 0), w.y) @ Quaternion((0, 0, 1), w.z * 0.5)


def frame_axes(W):
    R = W['flat'].to_3x3()
    em = R @ Vector((0, 1, 0)); em.z = 0; em.normalize()      # module direction (horizontal)
    et = R @ Vector((1, 0, 0)); et.z = 0; et.normalize()      # tangent
    return em, et, Vector((0, 0, 1))


def wpt(W, p, space='mod'):
    return W[space] @ (Vector(p) * MM)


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


def effective_fstop(marked, lens_mm, focus_m):
    """Bellows factor of a unit-focusing macro lens: at magnification m the
    working aperture is marked * (1 + m).  The renderer's thin lens has no
    bellows loss, so the working aperture is what it is given."""
    m = lens_mm * 0.001 / max(focus_m - lens_mm * 0.001 * 0.0, 1e-3)
    return marked * (1 + m)


def camera_state(shot, f, W):
    n = shot['name']
    dur = shot['end'] - shot['start']
    t = (f - shot['start']) / dur                    # may slightly exceed 0..1 (pre/post roll)
    tc = min(max(t, 0.0), 1.0)
    tsec = (f - shot['start']) / FPS
    roll = 0.0
    breathe_ref = None
    vib = 0.00005

    if n == 'S1_macro_open':
        # slider low along the bar, already running, lands on the bezel shoulder
        lens, fstop = 100.0, 5.6
        e = move_settle(tc, land=0.88, run_in=0.30) + (t - tc) * 0.3
        tgt = wpt(W, (lerp(-15.0, -3.5, e), Y_FACE, 0.4))
        loc = orbit(W, tgt, lerp(-40.0, -21.0, e), lerp(11.5, 12.5, e), lerp(0.205, 0.182, e))
        loc += drift(11, tsec, 0.00012)
        tgt = tgt + drift(31, tsec, 0.0004)
        loc.z = max(loc.z, 0.042)                                   # a real macro barrel needs this clearance
        fo = lerp(-0.010, 0.0, sstep(tc / 0.40))                    # focus arrives on the metal
        focus = (tgt - loc).length + fo
        breathe_ref = 0.19
    elif n == 'S2_pearl':
        # opposite side of the axis, higher: slow push-in with a small arc
        lens, fstop = 100.0, 8.0
        e = move_settle(tc, land=0.92, run_in=0.2) + (t - tc) * 0.2
        tgt = wpt(W, (lerp(-1.6, 0.4, e), Y_PEARL - 0.6, lerp(0.8, 0.1, e)))
        loc = orbit(W, tgt, lerp(14.0, 31.0, e), lerp(27.0, 21.0, e), lerp(0.124, 0.104, e))
        loc += drift(12, tsec, 0.00007)
        tgt = tgt + drift(32, tsec, 0.00025)
        focus = (wpt(W, (0, Y_PEARL - 0.25, 0)) - loc).length
        breathe_ref = 0.112
        vib = 0.00004
    elif n == 'S3_pull_back':
        # jib pulls back and up; comes to rest well before the cut
        lens, fstop = 85.0, 4.0
        e = move_settle(tc, land=0.84) + (t - tc) * 0.1
        tgt = wpt(W, (lerp(0.0, 2.0, e), lerp(Y_FACE, 5.0, e), 0.0), 'flat')
        tgt.z = lerp(0.006, 0.002, e)
        loc = orbit(W, tgt, lerp(5.0, -8.0, e), lerp(13.0, 24.0, e), lerp(0.25, 0.43, e))
        loc += drift(13, tsec, 0.00022)
        tgt = tgt + drift(33, tsec, 0.0012)
        focus = (wpt(W, (0, Y_RIM, 0)) - loc).length
        breathe_ref = 0.40
    elif n == 'S4_keepers':
        # locked-off macro with a slow creep; the event is the focus pull
        lens, fstop = 100.0, 5.6
        e = move_settle(tc, land=0.92) + (t - tc) * 0.2
        em, et, up = frame_axes(W)
        mid = wpt(W, (0.0, -29.2, 0.0), 'flat')
        phi = math.radians(lerp(49.0, 55.0, e))        # off the cord axis, seen from outside the ring
        el = math.radians(lerp(27.0, 30.0, e))
        d = (et * math.cos(phi) - em * math.sin(phi)) * math.cos(el) + up * math.sin(el)
        tgt = mid + et * lerp(-0.0008, 0.0012, e)
        loc = tgt + d * lerp(0.112, 0.106, e)
        loc += drift(14, tsec, 0.00007)
        fa = (wpt(W, (4.75, -32.4, 2.4), 'flat') - loc).length      # front keeper, outer/top edge
        fb = (wpt(W, (-4.75, -32.4, 2.4), 'flat') - loc).length     # rear keeper
        x = (tc - 0.34) / 0.30                                      # hold rear, pull, hold front
        k = sstep(x)
        # the puller overshoots by a hair and comes back
        k += 0.035 * math.exp(-((x - 1.12) / 0.13) ** 2) if x > 0.6 else 0.0
        focus = lerp(fb, fa, k)
        breathe_ref = (fa + fb) / 2
        vib = 0.00004
    elif n == 'S5_junction':
        # true lateral slider: fixed heading, the junction travels through frame
        lens, fstop = 100.0, 8.0
        e = move_settle(tc, land=0.82, run_in=0.22) + (t - tc) * 0.3
        em, et, up = frame_axes(W)
        p0 = wpt(W, (11.0, 28.4, 0.0)); p1 = wpt(W, (23.5, 22.0, 0.0))
        tgt = p0.lerp(p1, e)
        az, el = math.radians(37.0), math.radians(16.5)
        d = (em * math.cos(az) + et * math.sin(az)) * math.cos(el) + up * math.sin(el)
        loc = tgt + d * 0.132
        loc += drift(15, tsec, 0.00007)
        tgt = tgt + drift(25, tsec, 0.00025)
        focus = (tgt - loc).length - 0.0015
        breathe_ref = 0.128
    elif n == 'S6_top_down':
        lens, fstop = 50.0, 8.0
        e = move_settle(tc, land=0.90, run_in=0.15) + (t - tc) * 0.2
        c = wpt(W, (1.5, 1.0, 0.0), 'flat')
        h = lerp(0.300, 0.272, e)
        loc = Vector((c.x + lerp(0.010, 0.003, e), c.y + lerp(-0.005, 0.0, e), h))
        loc += drift(16, tsec, 0.0002)
        roll = math.radians(lerp(-2.2, 1.6, e))
        q = Quaternion((0, 0, 1), roll) @ vibration(16, tsec, 0.00004)
        focus = h - 0.004
        return dict(loc=loc, quat=q, lens=lens, focus=focus, fstop=effective_fstop(fstop, lens, focus))
    elif n == 'S7_hero':
        lens, fstop = 85.0, 6.3
        e = 0.90 * ease_out(tc / 0.85, 2.2) + 0.10 * tc
        em, et, up = frame_axes(W)
        centre = wpt(W, (0.0, 4.0, 0.0), 'flat')
        centre.z = 0.0
        loc = orbit(W, centre, lerp(-23.0, -16.0, e), lerp(20.5, 22.5, e), lerp(0.505, 0.452, e))
        view = (centre - loc).normalized()
        right = view.cross(up).normalized()
        tgt = centre + right * lerp(0.052, 0.047, e) + up * 0.004     # product on the left third
        loc += drift(17, tsec, 0.00015)
        focus = (wpt(W, (0, Y_FACE, 0)) - loc).length + 0.002
        tgt = tgt + drift(37, tsec, 0.0009)
        breathe_ref = 0.5
        vib = 0.00003
    else:
        raise KeyError(n)

    q = look_quat(loc, tgt, roll) @ vibration(sum(map(ord, n)), tsec, vib)
    if breathe_ref:
        lens = lens * (1 + 0.25 * (breathe_ref / focus - 1))
    return dict(loc=loc, quat=q, lens=lens, focus=focus, fstop=effective_fstop(fstop, lens, focus))


def shot_of_frame(f):
    for s in SHOTS:
        if s['start'] <= f <= s['end']:
            return s
    return SHOTS[-1]
