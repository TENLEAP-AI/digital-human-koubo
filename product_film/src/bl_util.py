import bpy, bmesh, numpy as np
from mathutils import Matrix

def make_mesh(name, V, F, UV=None, scale=0.001, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata((np.asarray(V) * scale).tolist(), [], [tuple(int(i) for i in f) for f in F])
    me.update()
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    if UV is not None:
        uvl = me.uv_layers.new(name='UVMap')
        li = np.empty(len(me.loops), dtype=np.int32)
        me.loops.foreach_get('vertex_index', li)
        uv = np.asarray(UV, dtype=np.float32)[li]
        # fix the seam: faces spanning the v wrap
        uvl.data.foreach_set('uv', uv.ravel())
    if smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob

def look_at(ob, target, roll=0.0):
    from mathutils import Vector
    d = Vector(target) - ob.location
    q = d.to_track_quat('-Z', 'Y')
    ob.rotation_euler = (q.to_matrix().to_4x4() @ Matrix.Rotation(roll, 4, 'Z')).to_euler()
