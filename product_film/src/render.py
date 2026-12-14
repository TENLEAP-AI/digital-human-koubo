"""Render frames of the film.
   python render.py <blend> <outdir> --frames 1-96 [--step N] [--scale 50] [--samples 64] [--list 1,40,96]
"""
import bpy, sys, os, argparse, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shots as SH
ap = argparse.ArgumentParser()
ap.add_argument('blend'); ap.add_argument('out')
ap.add_argument('--frames', default='1-720'); ap.add_argument('--step', type=int, default=1)
ap.add_argument('--list', default=''); ap.add_argument('--scale', type=int, default=100)
ap.add_argument('--samples', type=int, default=0); ap.add_argument('--threads', type=int, default=0)
ap.add_argument('--fmt', default='PNG'); ap.add_argument('--noise', type=float, default=0)
ap.add_argument('--skip-existing', action='store_true')
a = ap.parse_args()
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.blend))
sc = bpy.context.scene
sc.render.resolution_percentage = a.scale
if a.samples: sc.cycles.samples = a.samples
if a.noise: sc.cycles.adaptive_threshold = a.noise
if a.threads:
    sc.render.threads_mode = 'FIXED'; sc.render.threads = a.threads
if a.fmt == 'JPEG':
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 98
if a.list:
    frames = [int(x) for x in a.list.split(',')]
else:
    lo, hi = [int(x) for x in a.frames.split('-')]
    frames = list(range(lo, hi + 1, a.step))
os.makedirs(a.out, exist_ok=True)
ext = 'jpg' if a.fmt == 'JPEG' else 'png'
cams = {s['name']: bpy.data.objects['Cam_' + s['name']] for s in SH.SHOTS}
for f in frames:
    fp = os.path.join(a.out, f'f{f:04d}.{ext}')
    if a.skip_existing and os.path.exists(fp) and os.path.getsize(fp) > 1000:
        continue
    shot = SH.shot_of_frame(f)
    sc.camera = cams[shot['name']]
    sc.frame_set(f)
    sc.camera = cams[shot['name']]
    sc.render.filepath = fp
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f'FRAME {f} {shot["name"]} {time.time()-t0:.1f}s', flush=True)
