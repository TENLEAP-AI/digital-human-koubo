"""Quick diagnostic renders: python debug_view.py blend out.jpg [--only Sun] [--view top|room] [--spp 16]"""
import bpy, sys, os, argparse, time, math
ap = argparse.ArgumentParser(); ap.add_argument('blend'); ap.add_argument('out')
ap.add_argument('--only', default=''); ap.add_argument('--view', default='top'); ap.add_argument('--spp', type=int, default=16)
ap.add_argument('--exposure', type=float, default=0.0)
a = ap.parse_args()
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.blend))
sc = bpy.context.scene
if a.only:
    keep = a.only.split(',')
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.name not in keep: o.hide_render = True
    if 'World' not in keep: sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0
cd = bpy.data.cameras.new('dbg'); co = bpy.data.objects.new('dbg', cd); sc.collection.objects.link(co)
if a.view == 'top':
    cd.type = 'ORTHO'; cd.ortho_scale = 1.2; co.location = (0, 0, 1.5); co.rotation_euler = (0, 0, 0)
elif a.view == 'room':
    cd.lens = 18; co.location = (2.2, -2.8, 1.3); co.rotation_euler = (math.radians(72), 0, math.radians(38))
[sc.timeline_markers.remove(m) for m in list(sc.timeline_markers)]
sc.camera = co; sc.frame_set(600); sc.camera = co
sc.render.resolution_x = 960; sc.render.resolution_y = 720; sc.render.resolution_percentage = 100
sc.cycles.samples = a.spp; sc.render.use_motion_blur = False; sc.view_settings.exposure = a.exposure
sc.render.image_settings.file_format = 'JPEG'; sc.render.filepath = a.out
t = time.time(); bpy.ops.render.render(write_still=True); print('time', time.time() - t)
