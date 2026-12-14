"""
Photographic finishing pass (display-referred), applied to every rendered frame:
  * print grade: fixed levels with a soft highlight shoulder (same for all frames)
  * faint highlight halation (lens/sensor glow)
  * lateral chromatic aberration (sub-pixel)
  * optical vignette
  * fine luminance-weighted film grain (new seed per frame)
  * end title "Smart Wellness Jewelry" on the hero shot
None of these hide render problems; they model what a real lens + sensor adds.

    python post.py <in_dir> <out_dir> [--frames 1-720] [--ext png]
"""
import os, sys, argparse, glob
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(os.path.dirname(HERE), 'assets', 'fonts', 'CormorantGaramond[wght].ttf')
TITLE = 'Smart Wellness Jewelry'
TITLE_IN, TITLE_FULL = 626, 674          # frames: fade starts / fully in
FADE_OUT = (712, 720)

_cache = {}


def title_layer(w, h):
    key = ('title', w, h)
    if key in _cache:
        return _cache[key]
    ss = 2
    W, H = w * ss, h * ss
    size = int(h * 0.058 * ss)
    font = ImageFont.truetype(FONT, size)
    try:
        font.set_variation_by_axes([400])
    except Exception:
        pass
    track = 0.085 * size
    # measure
    widths = [font.getlength(ch) for ch in TITLE]
    total = sum(widths) + track * (len(TITLE) - 1)
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    cx = 0.705 * W
    y = 0.455 * H
    x = cx - total / 2
    for ch, wd in zip(TITLE, widths):
        d.text((x, y), ch, font=font, fill=255, anchor='ls')
        x += wd + track
    # hairline rule under the title
    rl = 0.030 * W
    ry = y + 0.034 * H
    d.line([(cx - rl, ry), (cx + rl, ry)], fill=150, width=max(1, int(0.0011 * H)))
    im = im.resize((w, h), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255.0
    _cache[key] = a
    return a


def vignette(w, h):
    key = ('vig', w, h)
    if key in _cache:
        return _cache[key]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (w / 2)) ** 2) / np.sqrt(1 + (h / w) ** 2)
    v = 1.0 - 0.22 * r ** 2.6
    _cache[key] = v[..., None]
    return _cache[key]


def ca_maps(w, h, k):
    key = ('ca', w, h, k)
    if key in _cache:
        return _cache[key]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    mx = (xx - w / 2) * k + w / 2
    my = (yy - h / 2) * k + h / 2
    _cache[key] = (mx, my)
    return _cache[key]


def process(img, frame, text=True):
    """img: float32 HxWx3 RGB display-referred 0..1"""
    h, w, _ = img.shape
    s = h / 1080.0
    # 0. grade (constant for the whole film): set black point, lift the stone to
    #    a bright key, roll the speculars off instead of clipping them hard
    trim = 0.93 if 481 <= frame <= 576 else 1.0     # top-down set-up printed a third of a stop down
    y = (img - 0.010) * 1.24 * trim
    sh = 0.80
    img = np.where(y > sh, sh + (1 - sh) * (1 - np.exp(-(np.maximum(y, sh) - sh) / (1 - sh))), y)
    img = np.clip(img, 0, 1).astype(np.float32)
    # 1. halation: only the brightest speculars bleed a little, warm tinted
    lum = img.max(axis=2)
    hi = np.clip((lum - 0.86) / 0.14, 0, 1)[..., None] * img
    g1 = cv2.GaussianBlur(hi, (0, 0), 5 * s)
    g2 = cv2.GaussianBlur(hi, (0, 0), 18 * s)
    img = img + (0.10 * g1 + 0.10 * g2) * np.array([1.0, 0.86, 0.74], np.float32)
    # 2. lateral chromatic aberration (about half a pixel at the corners)
    k = 0.00075
    r = cv2.remap(img[..., 0], *ca_maps(w, h, 1 - k), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    b = cv2.remap(img[..., 2], *ca_maps(w, h, 1 + k), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    img = np.stack([r, img[..., 1], b], -1)
    # 3. vignette
    img = img * vignette(w, h)
    # 4. grain: luminance weighted, slightly soft, mostly monochrome
    rng = np.random.default_rng(1000 + frame)
    gm = rng.standard_normal((h, w, 1)).astype(np.float32)
    gc = rng.standard_normal((h, w, 3)).astype(np.float32)
    # sensor-like noise: fine (about one photosite), stronger in the shadows than
    # in the highlights, mostly luminance with a little chroma
    g = cv2.GaussianBlur(gm[..., 0], (0, 0), max(0.38 * s, 0.3))[..., None] * 1.25 \
        + cv2.GaussianBlur(gc, (0, 0), max(0.5 * s, 0.3)) * 0.42
    L = np.clip(img.mean(axis=2, keepdims=True), 0, 1)
    amp = 0.0150 * (0.30 + 0.70 * (1 - L) ** 1.3)
    img = img + g * amp
    # 5. end title
    if text and frame >= TITLE_IN:
        t = np.clip((frame - TITLE_IN) / (TITLE_FULL - TITLE_IN), 0, 1)
        t = t * t * (3 - 2 * t)
        a = title_layer(w, h)[..., None] * 0.90 * t
        col = np.array([0.215, 0.165, 0.140], np.float32)
        img = img * (1 - a) + col * a
    if frame >= FADE_OUT[0]:
        t = np.clip((frame - FADE_OUT[0]) / (FADE_OUT[1] - FADE_OUT[0]), 0, 1)
        img = img * (1 - t * t)
    return np.clip(img, 0, 1)


def load(fp):
    im = cv2.imread(fp, cv2.IMREAD_UNCHANGED)
    im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
    return im.astype(np.float32) / (65535.0 if im.dtype == np.uint16 else 255.0)


def save(fp, img, bits=8):
    if bits == 16:
        out = (img * 65535 + 0.5).astype(np.uint16)
    else:
        # dither to 8 bit to avoid banding in the soft stone gradients
        rng = np.random.default_rng(7)
        out = np.clip(img * 255 + rng.random(img.shape, dtype=np.float32) - 0.5 + 0.5, 0, 255).astype(np.uint8)
    params = [cv2.IMWRITE_JPEG_QUALITY, 96] if fp.endswith('.jpg') else [cv2.IMWRITE_PNG_COMPRESSION, 1]
    cv2.imwrite(fp, cv2.cvtColor(out, cv2.COLOR_RGB2BGR), params)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('dst')
    ap.add_argument('--frames', default='1-720'); ap.add_argument('--ext', default='png')
    ap.add_argument('--bits', type=int, default=16)
    a = ap.parse_args()
    os.makedirs(a.dst, exist_ok=True)
    lo, hi = [int(x) for x in a.frames.split('-')]
    for f in range(lo, hi + 1):
        src = None
        for e in ('png', 'jpg'):
            p = os.path.join(a.src, f'f{f:04d}.{e}')
            if os.path.exists(p):
                src = p
        if not src:
            continue
        out = process(load(src), f)
        save(os.path.join(a.dst, f'f{f:04d}.{a.ext}'), out, bits=a.bits if a.ext == 'png' else 8)
    print('post done')
