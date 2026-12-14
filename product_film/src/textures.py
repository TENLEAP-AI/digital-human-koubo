"""
Procedural travertine (vein-cut, honed, partly filled) texture set, synthesised
with FFT-filtered noise so every map tiles seamlessly.

Outputs (in <out>/):
    trav_albedo.png   8-bit sRGB
    trav_height.exr / trav_height.png (16 bit)  0 = honed surface, negative = pits (mm stored as 0..1 of MAX_DEPTH)
    trav_rough.png    8-bit linear

TILE_M metres of stone are covered by one tile.
"""
import sys, os
import numpy as np
import scipy.fft as sfft
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

TILE_M = 0.42
RES = 8192
MAX_DEPTH_MM = 0.9
PX_MM = TILE_M * 1000 / RES       # ~0.051 mm / px


def fnoise(seed, sx_mm, sy_mm, octaves=1, lac=2.0, gain=0.5, res=RES):
    """Tileable band-limited noise.  sx/sy: feature size in mm along x / y."""
    rng = np.random.default_rng(seed)
    ky = np.fft.fftfreq(res)[:, None].astype(np.float32)
    kx = np.fft.rfftfreq(res)[None, :].astype(np.float32)
    out = np.zeros((res, res), np.float32)
    amp = 1.0
    for o in range(octaves):
        fx = (sx_mm / PX_MM) / (lac ** o)
        fy = (sy_mm / PX_MM) / (lac ** o)
        r2 = (kx * fx) ** 2 + (ky * fy) ** 2
        filt = r2 * np.exp(-r2 * 2.0)                    # band pass around 1/feature
        ph = rng.random((res, res // 2 + 1), dtype=np.float32) * np.float32(2 * np.pi)
        spec = np.empty((res, res // 2 + 1), np.complex64)
        spec.real = filt * np.cos(ph)
        spec.imag = filt * np.sin(ph)
        del ph, filt, r2
        n = sfft.irfft2(spec, s=(res, res), workers=4, overwrite_x=True)
        del spec
        n /= n.std() + 1e-12
        out += amp * n
        del n
        amp *= gain
    out /= out.std()
    return out


def sstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def band_profile(seed, n=4096, octs=((6, 1.0), (14, 0.7), (40, 0.5), (110, 0.3), (300, 0.18))):
    """Periodic 1D profile (value along the bedding direction)."""
    rng = np.random.default_rng(seed)
    x = np.arange(n) / n
    p = np.zeros(n)
    for f, a in octs:
        p += a * np.sin(2 * np.pi * (f * x + rng.random()))
        p += a * 0.6 * np.sin(2 * np.pi * ((f + 1) * x + rng.random()))
    p /= np.abs(p).max()
    return p


def sample_profile(prof, v):
    n = len(prof)
    f = (v % 1.0) * n
    i = np.floor(f).astype(np.int64) % n
    t = (f - np.floor(f)).astype(np.float32)
    return (prof[i] * (1 - t) + prof[(i + 1) % n] * t).astype(np.float32)


def generate(out):
    os.makedirs(out, exist_ok=True)
    yy = (np.arange(RES, dtype=np.float32) / RES)[:, None]
    # ---- bedding coordinate: y warped by elongated noise (layers run along x)
    warp = fnoise(1, 220, 60, octaves=3) * 0.0075 + fnoise(2, 34, 9, octaves=2) * 0.0022
    v = yy + warp
    bands = sample_profile(band_profile(11), v)                    # -1..1 colour layering
    bands2 = sample_profile(band_profile(12, octs=((9, 1), (23, .8), (61, .6), (170, .4))), v + 0.31)
    dens = sample_profile(band_profile(13, octs=((5, 1), (11, .9), (27, .6))), v + 0.57)  # pore density layers
    cloud = fnoise(3, 55, 40, octaves=3)
    grain = fnoise(4, 0.9, 0.7, octaves=3)
    micro = fnoise(5, 0.22, 0.2, octaves=2)

    # ---- pores -----------------------------------------------------------
    pn = fnoise(6, 8.0, 1.5, octaves=3, gain=0.6)                   # elongated cavities
    pn2 = fnoise(7, 1.6, 0.75, octaves=2, gain=0.6)                 # small pits
    pin = fnoise(8, 0.42, 0.36, octaves=1)                          # pin holes
    dmod = sstep(dens + 0.25 * cloud, 0.05, 0.9) ** 1.5                     # 0..1 where pores concentrate
    thr1 = 2.30 - 0.95 * dmod
    thr2 = 2.55 - 1.05 * dmod
    thr3 = 2.95 - 0.75 * dmod
    c1 = np.clip((pn - thr1) / 0.35, 0, 1)
    c2 = np.clip((pn2 - thr2) / 0.3, 0, 1)
    c3 = np.clip((pin - thr3) / 0.25, 0, 1)
    del pn, pn2, pin, thr1, thr2, thr3, dmod, dens, warp, v
    # some cavities were filled with cement at the factory (flat, slightly different colour)
    fillsel = fnoise(9, 26, 14, octaves=2)
    filled = sstep(fillsel, 0.25, 0.6)                               # ~35 % of area is "filled" zone
    # a few large irregular cavities (vugs) along the bedding
    big = fnoise(14, 22.0, 4.0, octaves=3, gain=0.65)
    c0 = np.clip((big - 2.75) / 0.9, 0, 1)
    c1 = np.maximum(c1, c0)
    del big, c0
    # bowl-shaped floors with steeper rims: walls that catch or lose the light
    pit = np.maximum(np.maximum(c1 ** 0.80, 0.6 * c2 ** 0.85), 0.28 * c3 ** 0.9)
    fill_mask = np.maximum(c1, c2) > 0
    fill_mask = fill_mask & (filled > 0.5)
    depth = (pit * (1 - 0.93 * (filled > 0.5) * (np.maximum(c1, c2) > 0))).astype(np.float32)
    pitcov = float((pit > 0.05).mean())
    del c1, c2, c3, filled, fillsel, pit
    # honed surface relief: very gentle waviness + grain (fractions of the max depth)
    relief = 0.010 * cloud + 0.006 * grain + 0.004 * micro
    height = -depth + relief * 0.3                                    # in units of MAX_DEPTH
    h01 = np.clip(1.0 + height, 0, 1.05) / 1.05                       # 1/1.05 == honed plane
    Image.fromarray((h01 * 65535 + 0.5).astype(np.uint16)).save(f'{out}/trav_height.png')
    np.save(f'{out}/trav_height.npy', (height * MAX_DEPTH_MM).astype(np.float32))
    del h01, height, relief

    # ---- albedo ----------------------------------------------------------
    ivory = np.array([0.70, 0.640, 0.550], np.float32)               # linear-ish reflectance
    cream = np.array([0.63, 0.560, 0.460], np.float32)
    tan = np.array([0.50, 0.415, 0.320], np.float32)
    white = np.array([0.78, 0.740, 0.675], np.float32)
    t1 = sstep(bands, -0.7, 0.8)[..., None]
    col = ivory * (1 - t1) + cream * t1
    t2 = (sstep(bands2, 0.52, 0.78) * 0.80)[..., None]
    col = col * (1 - t2) + tan * t2
    t3 = (sstep(-bands2 + 0.25 * cloud, 0.55, 0.85) * 0.55)[..., None]
    col = col * (1 - t3) + white * t3
    del t1, t2, t3, bands, bands2
    col *= (1 + 0.025 * cloud + 0.035 * grain + 0.025 * micro)[..., None]
    # crystalline flecks (calcite) – sparse lighter specks
    fleck = np.clip((fnoise(10, 0.6, 0.5) - 2.2) / 0.6, 0, 1)[..., None]
    col = col * (1 - 0.25 * fleck) + white * 0.25 * fleck
    # cement fill: flatter, slightly greyer/lighter with fine speckle
    fm = fill_mask[..., None].astype(np.float32)
    fillcol = np.array([0.61, 0.56, 0.485], np.float32) * (1 + 0.05 * micro)[..., None]
    col = col * (1 - fm) + fillcol * fm
    # open pits: darker, warmer (dust in the cavity) – geometric shading adds on top
    dk = np.clip(depth * 1.4, 0, 1)[..., None]
    col = col * (1 - 0.05 * dk) * (1 - dk * np.array([0.0, 0.02, 0.05], np.float32))
    col = np.clip(col, 0, 1)
    np.power(col, 1 / 2.4, out=col)   # gamma approx of sRGB, in place
    col *= 1.055; col -= 0.055; np.clip(col, 0, 1, out=col)
    srgb8 = (col * 255 + 0.5).astype(np.uint8)
    del col, dk, fm, fillcol

    # ---- roughness -------------------------------------------------------
    rough = 0.40 + 0.05 * cloud + 0.06 * grain + 0.03 * micro + 0.35 * np.clip(depth * 2, 0, 1) - 0.05 * fill_mask
    rough -= 0.12 * fleck[..., 0]
    rough = np.clip(rough, 0.2, 0.95)

    Image.fromarray(srgb8).save(f'{out}/trav_albedo.png')
    Image.fromarray((rough * 255 + 0.5).astype(np.uint8)).save(f'{out}/trav_rough.png')
    # small preview
    Image.fromarray(srgb8).resize((1024, 1024), Image.LANCZOS).save(f'{out}/trav_preview.jpg', quality=92)
    c = RES // 2
    Image.fromarray(srgb8[c:c + 1024, c:c + 1024]).save(f'{out}/trav_crop.jpg', quality=92)
    print('pit coverage %.2f%%  open %.2f%%' % (100 * pitcov, 100 * (depth > 0.05).mean()))


if __name__ == '__main__':
    generate(sys.argv[1])
