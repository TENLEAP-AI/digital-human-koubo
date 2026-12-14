"""
Finishing: reads the visually lossless render segments (farm/out/seg_*.mkv) in
order, applies the photographic finishing pass (post.process) to every frame,
encodes the master MP4 and muxes the score.

    python src/finish.py [--segs farm/out] [--out output/smart_wellness_jewelry_30s.mp4]
"""
import os, sys, glob, argparse, subprocess, re
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import post

ap = argparse.ArgumentParser()
ap.add_argument('--segs', default=os.path.join(ROOT, 'farm', 'out'))
ap.add_argument('--out', default=os.path.join(ROOT, 'output', 'smart_wellness_jewelry_30s.mp4'))
ap.add_argument('--score', default=os.path.join(ROOT, 'output', 'score.wav'))
ap.add_argument('--w', type=int, default=1920); ap.add_argument('--h', type=int, default=1080)
ap.add_argument('--crf', type=int, default=13)
ap.add_argument('--stills', default='')          # comma list of frames to also save as PNG
a = ap.parse_args()

segs = []
for p in glob.glob(os.path.join(a.segs, 'seg_*.mkv')):
    m = re.search(r'seg_(\d+)_(\d+)\.mkv$', p)
    segs.append((int(m.group(1)), int(m.group(2)), p))
segs.sort()
exp = 1
for s0, s1, p in segs:
    assert s0 == exp, f'gap before frame {s0} (expected {exp})'
    exp = s1 + 1
assert exp == 721, f'film incomplete, ends at {exp - 1}'

os.makedirs(os.path.dirname(a.out), exist_ok=True)
W, H = a.w, a.h
silent = a.out.replace('.mp4', '_silent.mp4')
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', '24', '-i', '-',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', str(a.crf), '-pix_fmt', 'yuv420p',
                        '-vf', 'scale=out_color_matrix=bt709:out_range=tv',
                        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
                        '-movflags', '+faststart', silent], stdin=subprocess.PIPE)
stills = set(int(x) for x in a.stills.split(',') if x)
n = W * H * 6
for s0, s1, p in segs:
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-'], stdout=subprocess.PIPE)
    for f in range(s0, s1 + 1):
        buf = dec.stdout.read(n)
        assert len(buf) == n, f'short read at frame {f} in {p}'
        img = np.frombuffer(buf, np.uint16).reshape(H, W, 3).astype(np.float32) / 65535.0
        out = post.process(img, f)
        if f in stills:
            post.save(os.path.join(os.path.dirname(a.out), f'still_{f:04d}.png'), out, bits=8)
        enc.stdin.write((out * 65535 + 0.5).astype(np.uint16).tobytes())
        if f % 24 == 0:
            print('finished frame', f, flush=True)
    dec.wait()
enc.stdin.close(); enc.wait()
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', a.score,
                       '-c:v', 'copy', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000',
                       '-shortest', '-movflags', '+faststart', a.out])
os.remove(silent)
print('master written:', a.out)
