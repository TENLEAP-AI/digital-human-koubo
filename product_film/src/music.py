"""
Original score for the 30 s film, synthesised from scratch (no samples).

60 bpm, 4/4 -> one bar = 4 s, so every picture cut (4, 8, 12 ... 24 s) lands on
a bar line.  Warm analogue-style pad, felt-piano motif, soft sub, glassy bell
accents on the cuts, long hall reverb.

    python music.py out.wav
"""
import sys
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
DUR = 30.0
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(2026)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env_adsr(n, a, d, s, r, hold):
    e = np.zeros(n)
    ia, id_, ih, ir = int(a * SR), int(d * SR), int(hold * SR), int(r * SR)
    i = 0
    seg = np.linspace(0, 1, ia, endpoint=False) ** 1.5; m = min(len(seg), n - i); e[i:i + m] = seg[:m]; i += m
    seg = 1 - (1 - s) * np.linspace(0, 1, id_, endpoint=False); m = min(len(seg), n - i); e[i:i + m] = seg[:m]; i += m
    m = min(ih, n - i); e[i:i + m] = s; i += m
    seg = s * np.cos(np.linspace(0, np.pi / 2, ir)) ** 2; m = min(len(seg), n - i); e[i:i + m] = seg[:m]
    return e


def place(buf, sig, t0, pan=0.0, gain=1.0):
    i0 = int(t0 * SR)
    m = min(len(sig), N - i0)
    if m <= 0:
        return
    l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    buf[i0:i0 + m, 0] += sig[:m] * l * gain
    buf[i0:i0 + m, 1] += sig[:m] * r * gain


def pad_note(m, dur, bright=1.0):
    n = int((dur + 3.0) * SR)
    tt = np.arange(n) / SR
    f = hz(m)
    out = np.zeros(n)
    for det in (-7, -3, 0, 4, 8):                       # cents, slow drifting unison
        ff = f * 2 ** (det / 1200)
        ph = rng.uniform(0, 2 * np.pi)
        drift = 1 + 0.0012 * np.sin(2 * np.pi * rng.uniform(0.07, 0.2) * tt + ph)
        phase = 2 * np.pi * np.cumsum(ff * drift) / SR + ph
        for k, a in ((1, 1.0), (2, 0.42), (3, 0.20), (4, 0.10), (5, 0.05), (6, 0.03)):
            out += a * bright ** (k - 1) * np.sin(k * phase)
    out /= 5
    e = env_adsr(n, 1.6, 1.0, 0.8, 2.8, dur - 2.2)
    # slow filter-like movement
    trem = 1 + 0.06 * np.sin(2 * np.pi * 0.13 * tt + rng.uniform(0, 6))
    return out * e * trem


def piano_note(m, vel=0.8, dur=5.0):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    f = hz(m)
    out = np.zeros(n)
    B = 0.00035                                           # slight string inharmonicity
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + B * k * k)
        a = (0.9 ** k) / k ** 1.25 * (1.0 if k > 1 else 1.2)
        dec = np.exp(-tt * (0.55 + 0.42 * k) * (f / 262) ** 0.35)
        out += a * dec * np.sin(2 * np.pi * fk * tt + rng.uniform(0, 0.3))
    # felt hammer: soft attack + faint thump
    att = 1 - np.exp(-tt / 0.012)
    thump = 0.15 * np.exp(-tt / 0.03) * np.sin(2 * np.pi * 95 * tt)
    out = out * att + thump
    b, a_ = signal.butter(2, min(2600 * (0.6 + vel), SR / 2 - 100) / (SR / 2))
    out = signal.lfilter(b, a_, out)
    return out * vel


def bell(m, dur=6.0):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    f = hz(m)
    mod = np.sin(2 * np.pi * f * 3.5 * tt) * np.exp(-tt / 0.6) * 1.4
    out = np.sin(2 * np.pi * f * tt + mod) * np.exp(-tt / 1.7)
    out += 0.4 * np.sin(2 * np.pi * f * 2.01 * tt) * np.exp(-tt / 1.1)
    return out * (1 - np.exp(-tt / 0.004))


def reverb_ir(seconds=4.2, pre=0.028):
    n = int(seconds * SR)
    tt = np.arange(n) / SR
    ir = np.zeros((n, 2))
    for c in range(2):
        nz = rng.standard_normal(n)
        # frequency dependent decay: highs die faster
        lo = signal.lfilter(*signal.butter(2, 900 / (SR / 2)), nz) * np.exp(-tt / 1.15)
        mid = signal.lfilter(*signal.butter(2, [900 / (SR / 2), 4200 / (SR / 2)], 'band'), nz) * np.exp(-tt / 0.85)
        hi = signal.lfilter(*signal.butter(2, 4200 / (SR / 2), 'high'), nz) * np.exp(-tt / 0.42)
        x = lo * 1.0 + mid * 0.9 + hi * 0.5
        x *= np.clip(tt / 0.06, 0, 1) ** 0.7                 # diffuse build-up
        ir[:, c] = np.concatenate([np.zeros(int(pre * SR)), x])[:n]
    ir /= np.sqrt((ir ** 2).sum(axis=0, keepdims=True))
    return ir


def main(out):
    dry_pad = np.zeros((N, 2)); dry_pno = np.zeros((N, 2)); dry_bell = np.zeros((N, 2)); sub = np.zeros((N, 2))
    # --- harmony (bar = 4 s):  Dmaj9 | Dmaj9 | Bm11 | Bm11 | Gmaj9 | A6/9sus | Dadd9 ....
    chords = [
        (0.0, 8.4, [50, 57, 61, 64, 66], 38),      # D  A  C# E  F#
        (8.0, 8.4, [47, 54, 57, 62, 64], 35),      # B  F# A  D  E
        (16.0, 4.4, [43, 50, 54, 57, 62], 31),     # G  D  F# A  D
        (20.0, 4.4, [45, 52, 54, 59, 64], 33),     # A  E  F# B  E
        (24.0, 6.0, [50, 57, 62, 64, 69], 38),     # D  A  D  E  A
    ]
    for t0, d, notes, root in chords:
        for i, m in enumerate(notes):
            place(dry_pad, pad_note(m, d, bright=0.86), max(t0 - 0.5, 0), pan=(i - 2) * 0.28, gain=0.16)
        # sub: pure sine with slow swell
        n = int((d + 1.5) * SR); tt = np.arange(n) / SR
        s = np.sin(2 * np.pi * hz(root) * tt) * env_adsr(n, 1.2, 0.5, 0.85, 1.6, d - 1.2)
        place(sub, s, t0, 0.0, 0.20)
    # --- felt piano motif (sparse, lands on the cuts)
    motif = [
        (0.50, 78, .50), (2.00, 76, .42), (3.00, 73, .40),
        (4.00, 74, .55), (6.00, 69, .40), (7.00, 73, .38),
        (8.00, 78, .55), (9.50, 76, .40), (11.00, 74, .40),
        (12.00, 73, .52), (14.00, 69, .40), (15.00, 71, .36),
        (16.00, 74, .56), (17.50, 71, .40), (19.00, 69, .40),
        (20.00, 76, .55), (21.50, 73, .42), (23.00, 71, .40),
        (24.00, 78, .62), (24.00, 66, .40), (25.50, 81, .46), (27.00, 74, .40), (28.00, 69, .30),
    ]
    for t0, m, v in motif:
        hum = rng.normal(0, 0.012)                          # human timing
        place(dry_pno, piano_note(m, v), max(t0 + hum, 0), pan=rng.uniform(-0.25, 0.25), gain=0.42)
    # --- glass bell accents on the picture cuts
    for t0, m in ((4.0, 90), (8.0, 93), (12.0, 85), (16.0, 90), (20.0, 88), (24.0, 93), (24.0, 86)):
        place(dry_bell, bell(m), t0, pan=rng.uniform(-0.5, 0.5), gain=0.035)
    # --- air: very quiet filtered noise swell
    air = rng.standard_normal((N, 2))
    air = signal.lfilter(*signal.butter(2, [5000 / (SR / 2), 11000 / (SR / 2)], 'band'), air, axis=0)
    air *= (0.006 * (0.5 + 0.5 * np.sin(2 * np.pi * t / 12.0 - 1.2)))[:, None]

    ir = reverb_ir()
    def rev(x, wet):
        out = np.zeros_like(x)
        for c in range(2):
            out[:, c] = signal.fftconvolve(x[:, c], ir[:, c])[:N]
        return x + wet * out
    mix = rev(dry_pad, 0.55) + rev(dry_pno, 0.95) + rev(dry_bell, 1.6) + sub + air
    # tone: gentle low-pass on the whole bus, high-pass rumble
    mix = signal.lfilter(*signal.butter(1, 9000 / (SR / 2)), mix, axis=0)
    mix = signal.lfilter(*signal.butter(2, 28 / (SR / 2), 'high'), mix, axis=0)
    # fades
    fade = np.ones(N)
    fi = int(0.35 * SR); fade[:fi] = np.linspace(0, 1, fi) ** 2
    fo = int(3.0 * SR); fade[-fo:] = np.cos(np.linspace(0, np.pi / 2, fo)) ** 2
    mix *= fade[:, None]
    # soft saturation + normalise to -1.5 dBFS peak
    mix *= 0.55 / np.abs(mix).max()          # keep the saturator in its gentle range
    mix = np.tanh(mix * 1.15) / 1.15
    mix *= 10 ** (-1.5 / 20) / np.abs(mix).max()
    wavfile.write(out, SR, (mix * 32767).astype(np.int16))
    rms = 20 * np.log10(np.sqrt((mix ** 2).mean()))
    print('wrote', out, 'rms dBFS %.1f' % rms)


if __name__ == '__main__':
    main(sys.argv[1])
