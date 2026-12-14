"""Clay orthographic previews of the model in the reference-sheet views."""
import bpy, sys, numpy as np, os
sys.path.insert(0, os.path.dirname(__file__))
import product as P
from bl_util import make_mesh, look_at
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
parts = {k: v[:3] for k, v in P.build_all().items()}
cols = dict(Plate=(0.8,0.45,0.35,1), Bezel=(0.8,0.45,0.35,1), KeeperA=(0.8,0.45,0.35,1), KeeperB=(0.8,0.45,0.35,1),
            Pearl=(0.9,0.9,0.9,1), StrapR=(0.4,0.33,0.28,1), StrapL=(0.4,0.33,0.28,1), Saddle=(0.8,0.45,0.35,1))
for k,(V,F,UV) in parts.items():
    ob = make_mesh(k, V, F, UV)
    m = bpy.data.materials.new(k); m.use_nodes=True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = cols[k]
    b.inputs['Roughness'].default_value = 0.35
    if k in ('Plate','Bezel','KeeperA','KeeperB'): b.inputs['Metallic'].default_value=1.0
    ob.data.materials.append(m)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.8,0.8,0.8,1)
w.node_tree.nodes['Background'].inputs[1].default_value=1.0
cam = bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=0.08
co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True
sc.render.resolution_x=640; sc.render.resolution_y=560
out = sys.argv[-1]
views = dict(front=(0,0,1), back=(0,0,-1), top=(0,1,0.0001), bottom=(0,-1,0.0001), side=(1,0,0), persp=(0.5,-0.6,0.7))
for name,d in views.items():
    d = np.array(d,float); d/=np.linalg.norm(d)
    co.location = tuple(d*0.3); look_at(co,(0,0,0))
    if name in ('top','bottom'):
        co.rotation_euler = (np.radians(-90) if name=='top' else np.radians(90), 0, 0)
        co.location = (0, 0.3 if name=='top' else -0.3, 0)
    sc.render.filepath = f'{out}/clay_{name}.png'
    bpy.ops.render.render(write_still=True)
