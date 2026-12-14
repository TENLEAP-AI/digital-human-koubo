"""
Builds the complete Blender scene (product, materials, studio, lights, cameras,
animation, render settings) and saves an editable .blend.

    /opt/bvenv/bin/python src/build_scene.py  [out.blend]
"""
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Matrix, Vector, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import product as P
from bl_util import make_mesh
import shots as SH

TEX = os.path.join(ROOT, 'assets', 'tex')
TILE_M = 0.42
MAX_DEPTH_M = 0.0014
UV_ROT = math.radians(14.0)
UV_OFF = (0.137, 0.303)

CFG = dict(
    yaw=math.radians(150.0),           # bracelet rotation on the table
    sun_dir=(0.72, -0.50, -0.48),      # direction the sunlight travels
    sun_strength=6.0,
    sun_angle=math.radians(1.1),
    sun_color=(1.0, 0.86, 0.70),
    sky_power=42.0,
    sky_color=(0.80, 0.90, 1.0),
    silk_power=11.0,
    top_power=5.0,
    strip_power=16.0,
    silk_color=(1.0, 0.97, 0.93),
    disp_half=0.11, disp_step=0.00025,
    leaf_seed=7,
)


import json
if os.environ.get('CFG_JSON'):
    CFG.update(json.loads(os.environ['CFG_JSON']))

# =============================================================== node helpers
def nt_clear(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    return nt


def N(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        if k == 'inputs':
            for ik, iv in v.items():
                n.inputs[ik].default_value = iv
        else:
            setattr(n, k, v)
    return n


def L(nt, a, b):
    nt.links.new(a, b)


def math_node(nt, op, a=None, b=None, c=None, clamp=False):
    n = nt.nodes.new('ShaderNodeMath')
    n.operation = op
    n.use_clamp = clamp
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def noise(nt, vec, scale, detail=2.0, rough=0.5, dist=0.0, dim='3D', mapping_scale=None, rot=None):
    if mapping_scale is not None or rot is not None:
        m = nt.nodes.new('ShaderNodeMapping')
        if mapping_scale is not None:
            m.inputs['Scale'].default_value = mapping_scale
        if rot is not None:
            m.inputs['Rotation'].default_value = rot
        nt.links.new(vec, m.inputs['Vector'])
        vec = m.outputs['Vector']
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.noise_dimensions = dim
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail
    n.inputs['Roughness'].default_value = rough
    n.inputs['Distortion'].default_value = dist
    nt.links.new(vec, n.inputs['Vector'])
    return n


def ramp(nt, fac, stops, interp='LINEAR'):
    r = nt.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.interpolation = interp
    el = r.color_ramp.elements
    el[0].position, el[0].color = stops[0]
    el[1].position, el[1].color = stops[-1]
    for pos, col in stops[1:-1]:
        e = el.new(pos)
        e.color = col
    nt.links.new(fac, r.inputs['Fac'])
    return r


def maprange(nt, val, a, b, c, d, clamp=True):
    n = nt.nodes.new('ShaderNodeMapRange')
    n.clamp = clamp
    nt.links.new(val, n.inputs['Value'])
    n.inputs['From Min'].default_value = a
    n.inputs['From Max'].default_value = b
    n.inputs['To Min'].default_value = c
    n.inputs['To Max'].default_value = d
    return n.outputs['Result']


def mix_color(nt, fac, a, b, blend='MIX'):
    """Colour mix with explicit colour sockets (ShaderNodeMix has float, vector
    and colour sockets that share the names A / B / Result)."""
    n = nt.nodes.new('ShaderNodeMix')
    n.data_type = 'RGBA'
    n.blend_type = blend
    def setin(idx, v):
        if isinstance(v, (int, float)):
            n.inputs[idx].default_value = v
        elif isinstance(v, tuple):
            n.inputs[idx].default_value = v
        else:
            nt.links.new(v, n.inputs[idx])
    setin(0, fac); setin(6, a); setin(7, b)
    return n.outputs[2]


def bump(nt, height, strength, distance, normal=None):
    b = nt.nodes.new('ShaderNodeBump')
    b.inputs['Strength'].default_value = strength
    b.inputs['Distance'].default_value = distance
    nt.links.new(height, b.inputs['Height'])
    if normal is not None:
        nt.links.new(normal, b.inputs['Normal'])
    return b.outputs['Normal']


# ================================================================== materials
def mat_rose_gold(name, aniso=0.3, scratch_dir_scale=(1, 1, 1)):
    """Polished 18k rose-gold PVD: mirror polish with micro-scratch hairlines,
    faint polishing-direction anisotropy and uneven roughness (handling film)."""
    m = bpy.data.materials.new(name)
    nt = nt_clear(m)
    out = N(nt, 'ShaderNodeOutputMaterial')
    b = N(nt, 'ShaderNodeBsdfPrincipled')
    L(nt, b.outputs[0], out.inputs[0])
    tc = N(nt, 'ShaderNodeTexCoord')
    obj = tc.outputs['Object']
    b.inputs['Base Color'].default_value = (0.905, 0.560, 0.435, 1)
    b.inputs['Metallic'].default_value = 1.0
    b.inputs['Specular Tint'].default_value = (1.0, 0.93, 0.88, 1)
    # roughness: base polish + low-frequency handling film + fine variation
    smudge = noise(nt, obj, 140.0, detail=2, rough=0.6, dist=0.6)
    fine = noise(nt, obj, 5200.0, detail=2, rough=0.6)
    r1 = maprange(nt, smudge.outputs['Fac'], 0.35, 0.75, 0.05, 0.17)
    r2 = math_node(nt, 'MULTIPLY', fine.outputs['Fac'], 0.035)
    L(nt, math_node(nt, 'ADD', r1, r2), b.inputs['Roughness'])
    # hairline micro scratches in a few random orientations (very shallow)
    h = None
    for i, (rot, sc, amp) in enumerate([((0.3, 0.2, 0.1), (60, 9000, 9000), 1.0),
                                        ((1.1, 0.7, 2.0), (90, 14000, 14000), 0.7),
                                        ]):
        nz = noise(nt, obj, 1.0, detail=1.0, rough=0.5, mapping_scale=sc, rot=rot)
        s = maprange(nt, nz.outputs['Fac'], 0.60, 0.72, 0.0, amp)
        h = s if h is None else math_node(nt, 'ADD', h, s)
    orange = noise(nt, obj, 900.0, detail=1.0)
    h = math_node(nt, 'ADD', h, math_node(nt, 'MULTIPLY', orange.outputs['Fac'], 1.5))
    nrm = bump(nt, h, 0.55, 1.6e-7)
    L(nt, nrm, b.inputs['Normal'])
    b.inputs['Anisotropic'].default_value = aniso
    tg = N(nt, 'ShaderNodeTangent', direction_type='UV_MAP')
    L(nt, tg.outputs[0], b.inputs['Tangent'])
    # faint warm oxide/soil tint in the film areas
    tint = ramp(nt, smudge.outputs['Fac'], [(0.3, (0.905, 0.560, 0.435, 1)), (0.8, (0.885, 0.545, 0.430, 1))])
    L(nt, tint.outputs[0], b.inputs['Base Color'])
    return m


def mat_silicone(name):
    """Soft-touch matte liquid-silicone rubber, taupe: SSS, sheen, micro grain,
    mould parting line and a little dust (silicone always attracts lint)."""
    m = bpy.data.materials.new(name)
    nt = nt_clear(m)
    out = N(nt, 'ShaderNodeOutputMaterial')
    b = N(nt, 'ShaderNodeBsdfPrincipled')
    L(nt, b.outputs[0], out.inputs[0])
    tc = N(nt, 'ShaderNodeTexCoord')
    obj = tc.outputs['Object']
    uv = tc.outputs['UV']
    base = (0.405, 0.325, 0.272, 1)
    var = noise(nt, obj, 260.0, detail=3, rough=0.55)
    col = ramp(nt, var.outputs['Fac'], [(0.3, (0.232, 0.188, 0.158, 1)), (0.7, (0.255, 0.208, 0.176, 1))])
    # dust specks: sparse voronoi cells
    vor = N(nt, 'ShaderNodeTexVoronoi', feature='F1')
    vor.inputs['Scale'].default_value = 3300.0
    vor.inputs['Randomness'].default_value = 1.0
    L(nt, obj, vor.inputs['Vector'])
    sep = N(nt, 'ShaderNodeSeparateColor')
    L(nt, vor.outputs['Color'], sep.inputs[0])
    sel = math_node(nt, 'GREATER_THAN', sep.outputs[0], 0.955)
    sizev = maprange(nt, sep.outputs[1], 0, 1, 0.000018, 0.00006)
    near = math_node(nt, 'LESS_THAN', vor.outputs['Distance'], sizev)
    speck = math_node(nt, 'MULTIPLY', sel, near)
    L(nt, mix_color(nt, math_node(nt, 'MULTIPLY', speck, 0.55), col.outputs[0], (0.78, 0.76, 0.72, 1)), b.inputs['Base Color'])
    b.inputs['Subsurface Weight'].default_value = 0.18
    b.inputs['Subsurface Radius'].default_value = (1.0, 0.62, 0.42)
    b.inputs['Subsurface Scale'].default_value = 0.0007
    b.inputs['Subsurface Anisotropy'].default_value = 0.2
    b.inputs['IOR'].default_value = 1.41
    b.inputs['Sheen Weight'].default_value = 0.07
    b.inputs['Sheen Roughness'].default_value = 0.45
    b.inputs['Sheen Tint'].default_value = (1.0, 0.95, 0.9, 1)
    rv = noise(nt, obj, 700.0, detail=2)
    L(nt, maprange(nt, rv.outputs['Fac'], 0.3, 0.7, 0.56, 0.68), b.inputs['Roughness'])
    # micro grain (spark-eroded mould texture, VDI ~ 21)
    g1 = noise(nt, obj, 42000.0, detail=2, rough=0.7)
    g2 = noise(nt, obj, 9000.0, detail=2, rough=0.6)
    hgt = math_node(nt, 'ADD', g1.outputs['Fac'], math_node(nt, 'MULTIPLY', g2.outputs['Fac'], 1.6))
    # parting line: thin ridge at v = 0.25 / 0.75  (mould split plane)
    sepuv = N(nt, 'ShaderNodeSeparateXYZ')
    L(nt, uv, sepuv.inputs[0])
    v = sepuv.outputs['Y']
    pl = None
    for v0 in (0.25, 0.75):
        d = math_node(nt, 'ABSOLUTE', math_node(nt, 'SUBTRACT', v, v0))
        ridge = maprange(nt, d, 0.0, 0.0035, 1.0, 0.0)
        ridge = math_node(nt, 'POWER', ridge, 2.0)
        pl = ridge if pl is None else math_node(nt, 'ADD', pl, ridge)
    # the ridge is irregular (flash trimmed by hand)
    irr = noise(nt, obj, 1500.0, detail=2)
    pl = math_node(nt, 'MULTIPLY', pl, maprange(nt, irr.outputs['Fac'], 0.3, 0.7, 0.35, 1.0))
    n1 = bump(nt, hgt, 0.5, 4.0e-6)
    n2 = bump(nt, pl, 0.8, 2.2e-5, normal=n1)
    n3 = bump(nt, speck, 0.6, 1.5e-5, normal=n2)
    L(nt, n3, b.inputs['Normal'])
    return m


def mat_pearl(name):
    """Mother-of-pearl cabochon: a polished, highly lustrous surface over a
    platelet layer whose orientation wanders slowly (silky chatoyant bands),
    sub-surface glow and a very weak thin-film iridescence."""
    m = bpy.data.materials.new(name)
    nt = nt_clear(m)
    out = N(nt, 'ShaderNodeOutputMaterial')
    tc = N(nt, 'ShaderNodeTexCoord')
    obj = tc.outputs['Object']
    # soft nacre bands in the disc plane (local XZ), slightly flowing
    cloud = noise(nt, obj, 115.0, detail=2.5, rough=0.5, dist=0.9, mapping_scale=(1.0, 0.25, 2.3), rot=(0, 0.5, 0))
    band = noise(nt, obj, 70.0, detail=1.5, rough=0.5, dist=1.4, mapping_scale=(1.0, 0.25, 2.8), rot=(0, 0.35, 0))
    silk = noise(nt, obj, 900.0, detail=2.0, rough=0.6, mapping_scale=(0.25, 0.25, 6.0), rot=(0, 0.5, 0))   # fine fibrous lustre
    colr = ramp(nt, cloud.outputs['Fac'], [(0.28, (0.835, 0.81, 0.78, 1)),
                                            (0.45, (0.925, 0.895, 0.865, 1)),
                                            (0.60, (0.885, 0.89, 0.865, 1)),
                                            (0.76, (0.955, 0.93, 0.915, 1))])
    hue = ramp(nt, band.outputs['Fac'], [(0.3, (1.0, 0.955, 0.965, 1)), (0.5, (1, 1, 1, 1)), (0.7, (0.955, 1.0, 0.98, 1))])
    base_col = mix_color(nt, 1.0, colr.outputs[0], hue.outputs[0], 'MULTIPLY')
    # platelet orientation -> gentle bump on the base layer only (coat stays optically flat)
    hgt = math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', cloud.outputs['Fac'], 1.0),
                    math_node(nt, 'MULTIPLY', silk.outputs['Fac'], 0.05))
    base_n = bump(nt, hgt, 1.0, 1.1e-4)
    rough_v = maprange(nt, silk.outputs['Fac'], 0.3, 0.7, 0.16, 0.26)

    def layer(thin):
        b = N(nt, 'ShaderNodeBsdfPrincipled')
        L(nt, base_col, b.inputs['Base Color'])
        L(nt, rough_v, b.inputs['Roughness'])
        b.inputs['IOR'].default_value = 1.65
        b.inputs['Specular IOR Level'].default_value = 1.0
        b.inputs['Subsurface Weight'].default_value = 0.55
        b.inputs['Subsurface Radius'].default_value = (1.0, 0.9, 0.8)
        b.inputs['Subsurface Scale'].default_value = 0.0008
        b.inputs['Coat Weight'].default_value = 1.0
        b.inputs['Coat Roughness'].default_value = 0.03
        b.inputs['Coat IOR'].default_value = 1.72
        b.inputs['Anisotropic'].default_value = 0.5
        L(nt, base_n, b.inputs['Normal'])
        if thin:
            th = maprange(nt, band.outputs['Fac'], 0.25, 0.75, 330.0, 560.0)
            L(nt, th, b.inputs['Thin Film Thickness'])
            b.inputs['Thin Film IOR'].default_value = 1.45
        return b

    a = layer(False)
    t = layer(True)
    mix = N(nt, 'ShaderNodeMixShader')
    mix.inputs[0].default_value = 0.35
    L(nt, a.outputs[0], mix.inputs[1])
    L(nt, t.outputs[0], mix.inputs[2])
    L(nt, mix.outputs[0], out.inputs[0])
    return m


def mat_travertine(name):
    m = bpy.data.materials.new(name)
    nt = nt_clear(m)
    out = N(nt, 'ShaderNodeOutputMaterial')
    b = N(nt, 'ShaderNodeBsdfPrincipled')
    L(nt, b.outputs[0], out.inputs[0])
    tc = N(nt, 'ShaderNodeTexCoord')
    obj = tc.outputs['Object']
    mp = N(nt, 'ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / TILE_M, 1 / TILE_M, 1)
    mp.inputs['Rotation'].default_value = (0, 0, UV_ROT)
    mp.inputs['Location'].default_value = (UV_OFF[0], UV_OFF[1], 0)
    L(nt, obj, mp.inputs['Vector'])

    def img(fn, cs):
        im = bpy.data.images.load(os.path.join(TEX, fn), check_existing=True)
        im.colorspace_settings.name = cs
        t = N(nt, 'ShaderNodeTexImage', image=im, interpolation='Linear')
        L(nt, mp.outputs[0], t.inputs['Vector'])
        return t

    alb = img('trav_albedo.png', 'sRGB')
    rgh = img('trav_rough.png', 'Non-Color')
    hgt = img('trav_height.png', 'Non-Color')
    # micro detail that survives macro magnification (one noise, reused)
    mg = noise(nt, obj, 9000.0, detail=2, rough=0.7)
    cmul = math_node(nt, 'ADD', 0.93, math_node(nt, 'MULTIPLY', mg.outputs['Fac'], 0.14))
    mulc = N(nt, 'ShaderNodeVectorMath', operation='SCALE')
    L(nt, alb.outputs['Color'], mulc.inputs[0])
    L(nt, cmul, mulc.inputs['Scale'])
    L(nt, mulc.outputs[0], b.inputs['Base Color'])
    rr = math_node(nt, 'ADD', rgh.outputs['Color'], math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', mg.outputs['Fac'], 0.5), 0.16))
    L(nt, rr, b.inputs['Roughness'])
    b.inputs['IOR'].default_value = 1.55
    b.inputs['Specular IOR Level'].default_value = 0.42
    # heights in metres, single bump node
    hm = math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', hgt.outputs['Color'], MAX_DEPTH_M * 1.05 * 0.6),
                   math_node(nt, 'MULTIPLY', mg.outputs['Fac'], 5.0e-6))
    L(nt, bump(nt, hm, 1.0, 1.0), b.inputs['Normal'])
    return m


def mat_plaster(name, col=(0.78, 0.74, 0.68, 1), rough=0.9, bump_s=0.4):
    # never in focus: keep the shader trivial (render time)
    return mat_simple(name, col[:3], rough)


def mat_simple(name, col, rough=0.8, metallic=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = tuple(col) + (1,)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metallic
    return m


# ==================================================================== product
def bracelet_matrix(parts):
    Mrest, tilt = P.resting_transform(parts)
    Mr = Matrix(Mrest.tolist())
    Mr.translation = Mr.translation * P.MM
    W = Matrix.Rotation(CFG['yaw'], 4, 'Z') @ Mr
    return W, tilt


def build_product():
    parts = P.build_all()
    W, tilt = bracelet_matrix(parts)
    root = bpy.data.objects.new('Bracelet', None)
    bpy.context.scene.collection.objects.link(root)
    root.matrix_world = W
    gold_plate = mat_rose_gold('RoseGold_Plate', aniso=0.28)
    gold_turned = mat_rose_gold('RoseGold_Turned', aniso=0.40)
    gold_keeper = mat_rose_gold('RoseGold_Keeper', aniso=0.22)
    sil = mat_silicone('Silicone_Taupe')
    pearl = mat_pearl('MotherOfPearl')
    mats = dict(Plate=gold_plate, Bezel=gold_turned, Pearl=pearl, StrapR=sil, StrapL=sil,
                KeeperA=gold_keeper, KeeperB=gold_keeper)
    for k, (V, F, UV) in parts.items():
        ob = make_mesh(k, V, F, UV)
        ob.parent = root
        ob.data.materials.append(mats[k])
    return root, W, tilt


# ====================================================================== stone
def height_sampler():
    h = np.load(os.path.join(TEX, 'trav_height.npy'), mmap_mode='r')   # mm, <=0 in pits
    res = h.shape[0]

    def sample(x, y):
        c, s = math.cos(UV_ROT), math.sin(UV_ROT)
        # Blender mapping node (POINT): scale, then rotate, then translate
        us, vs = x / TILE_M, y / TILE_M
        u = c * us - s * vs + UV_OFF[0]
        v = s * us + c * vs + UV_OFF[1]
        fx = (u % 1.0) * res - 0.5
        fy = ((1.0 - v) % 1.0) * res - 0.5     # image row 0 is the top
        x0 = np.floor(fx).astype(np.int64)
        y0 = np.floor(fy).astype(np.int64)
        tx = (fx - x0).astype(np.float32)
        ty = (fy - y0).astype(np.float32)
        x1 = (x0 + 1) % res; y1 = (y0 + 1) % res
        x0 %= res; y0 %= res
        a = h[y0, x0]; b_ = h[y0, x1]; c_ = h[y1, x0]; d = h[y1, x1]
        return ((a * (1 - tx) + b_ * tx) * (1 - ty) + (c_ * (1 - tx) + d * tx) * ty) * 0.001
    return sample


def grid_mesh(name, xs, ys, zfun=None):
    nx, ny = len(xs), len(ys)
    X, Y = np.meshgrid(xs, ys)
    Z = zfun(X, Y) if zfun is not None else np.zeros_like(X)
    co = np.stack([X, Y, Z], -1).reshape(-1, 3).astype(np.float32)
    idx = np.arange(nx * ny).reshape(ny, nx)
    q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(co))
    me.vertices.foreach_set('co', co.ravel())
    me.loops.add(q.size)
    me.loops.foreach_set('vertex_index', q.ravel().astype(np.int32))
    me.polygons.add(len(q))
    me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype=np.int32))
    me.polygons.foreach_set('loop_total', np.full(len(q), 4, dtype=np.int32))
    me.polygons.foreach_set('use_smooth', np.ones(len(q), dtype=bool))
    me.update(calc_edges=True)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def build_table():
    stone = mat_travertine('Travertine')
    h = CFG['disp_half']
    st = CFG['disp_step']
    xs = np.arange(-h, h + st / 2, st)
    sample = height_sampler()
    centre = grid_mesh('StoneTop_Displaced', xs, xs, zfun=lambda X, Y: sample(X, Y).astype(np.float32))
    centre.data.materials.append(stone)
    # surrounding slab: a frame of 4 big quads + sides
    x0, x1, y0, y1 = -1.0, 1.0, -0.6, 1.1
    th = 0.04
    bm = bmesh.new()

    def quad(pts):
        bm.faces.new([bm.verts.new(p) for p in pts])
    quad([(x0, y0, 0), (x1, y0, 0), (x1, -h, 0), (x0, -h, 0)])
    quad([(x0, h, 0), (x1, h, 0), (x1, y1, 0), (x0, y1, 0)])
    quad([(x0, -h, 0), (-h, -h, 0), (-h, h, 0), (x0, h, 0)])
    quad([(h, -h, 0), (x1, -h, 0), (x1, h, 0), (h, h, 0)])
    # sides
    quad([(x0, y0, 0), (x0, y0, -th), (x1, y0, -th), (x1, y0, 0)])
    quad([(x0, y1, 0), (x1, y1, 0), (x1, y1, -th), (x0, y1, -th)])
    quad([(x0, y0, 0), (x0, y1, 0), (x0, y1, -th), (x0, y0, -th)])
    quad([(x1, y0, 0), (x1, y0, -th), (x1, y1, -th), (x1, y1, 0)])
    me = bpy.data.meshes.new('StoneSlab')
    bm.to_mesh(me); bm.free()
    slab = bpy.data.objects.new('StoneSlab', me)
    bpy.context.scene.collection.objects.link(slab)
    slab.data.materials.append(stone)
    # table carcass below the slab
    wood = mat_simple('TableBase', (0.11, 0.085, 0.065), 0.6)
    box('TableBase', (x0 + 0.05, y0 + 0.05, -0.75), (x1 - 0.05, y1 - 0.05, -th), wood)
    return centre, slab


def box(name, lo, hi, mat, inward=False):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    lo = Vector(lo); hi = Vector(hi)
    for v in bm.verts:
        v.co = Vector(((v.co.x + 0.5) * (hi.x - lo.x) + lo.x,
                       (v.co.y + 0.5) * (hi.y - lo.y) + lo.y,
                       (v.co.z + 0.5) * (hi.z - lo.z) + lo.z))
    if inward:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if mat:
        ob.data.materials.append(mat)
    return ob


def plane_obj(name, centre, u, v, mat):
    """Rectangle spanned by half-vectors u, v around centre."""
    c = Vector(centre); u = Vector(u); v = Vector(v)
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(c - u - v), bm.verts.new(c + u - v), bm.verts.new(c + u + v), bm.verts.new(c - u + v)])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if mat:
        ob.data.materials.append(mat)
    return ob


# ===================================================================== studio
ROOM = dict(x0=-2.2, x1=2.8, y0=-3.4, y1=2.7, z0=-0.75, z1=2.45)
WIN = dict(y0=0.85, y1=2.25, z0=0.55, z1=2.15)       # opening in the left wall (x = x0)


def build_room():
    wall = mat_plaster('Plaster_Wall', (0.80, 0.765, 0.71, 1))
    ceil = mat_plaster('Ceiling', (0.84, 0.83, 0.80, 1), bump_s=0.1)
    floor = mat_simple('Floor_Oak', (0.23, 0.15, 0.09), 0.45)
    R = ROOM
    t = 0.18
    # floor / ceiling / back / front / right walls as thick boxes
    box('Floor', (R['x0'] - t, R['y0'] - t, R['z0'] - t), (R['x1'] + t, R['y1'] + t, R['z0']), floor)
    box('Ceiling', (R['x0'] - t, R['y0'] - t, R['z1']), (R['x1'] + t, R['y1'] + t, R['z1'] + t), ceil)
    box('Wall_Back', (R['x0'] - t, R['y1'], R['z0']), (R['x1'] + t, R['y1'] + t, R['z1']), wall)
    box('Wall_Front', (R['x0'] - t, R['y0'] - t, R['z0']), (R['x1'] + t, R['y0'], R['z1']), wall)
    box('Wall_Right', (R['x1'], R['y0'], R['z0']), (R['x1'] + t, R['y1'], R['z1']), wall)
    # left wall with the window opening: four boxes around the hole
    W = WIN
    box('Wall_Left_a', (R['x0'] - t, R['y0'], R['z0']), (R['x0'], W['y0'], R['z1']), wall)
    box('Wall_Left_b', (R['x0'] - t, W['y1'], R['z0']), (R['x0'], R['y1'], R['z1']), wall)
    box('Wall_Left_c', (R['x0'] - t, W['y0'], R['z0']), (R['x0'], W['y1'], W['z0']), wall)
    box('Wall_Left_d', (R['x0'] - t, W['y0'], W['z1']), (R['x0'], W['y1'], R['z1']), wall)
    # window frame + muntins (painted wood)
    fr = mat_simple('WindowFrame', (0.72, 0.70, 0.66), 0.5)
    xf0, xf1 = R['x0'] - 0.11, R['x0'] - 0.06
    bw = 0.032
    box('Win_frame_b', (xf0, W['y0'], W['z0']), (xf1, W['y1'], W['z0'] + 0.05), fr)
    box('Win_frame_t', (xf0, W['y0'], W['z1'] - 0.05), (xf1, W['y1'], W['z1']), fr)
    box('Win_frame_l', (xf0, W['y0'], W['z0']), (xf1, W['y0'] + 0.05, W['z1']), fr)
    box('Win_frame_r', (xf0, W['y1'] - 0.05, W['z0']), (xf1, W['y1'], W['z1']), fr)
    for i, yy in enumerate(np.linspace(W['y0'], W['y1'], 4)[1:-1]):
        box(f'Win_muntin_v{i}', (xf0, yy - bw / 2, W['z0']), (xf1, yy + bw / 2, W['z1']), fr)
    for i, zz in enumerate(np.linspace(W['z0'], W['z1'], 5)[1:-1]):
        box(f'Win_muntin_h{i}', (xf0, W['y0'], zz - bw / 2), (xf1, W['y1'], zz + bw / 2), fr)


def build_foliage():
    """A few branches of leaves outside the window: sunlight reaches the table
    dappled.  Leaves hang from 4 'branch' empties that sway a little."""
    rng = np.random.default_rng(CFG['leaf_seed'])
    leaf_mat = mat_simple('Leaf', (0.05, 0.09, 0.03), 0.6)
    # translucency of real leaves: let some green light through
    nt = leaf_mat.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Transmission Weight'].default_value = 0.0
    W = WIN
    branches = []
    for bi in range(5):
        e = bpy.data.objects.new(f'Branch{bi}', None)
        bpy.context.scene.collection.objects.link(e)
        e.location = (ROOM['x0'] - rng.uniform(0.5, 1.2), rng.uniform(W['y0'], W['y1']), rng.uniform(W['z0'] + 0.2, W['z1'] + 0.2))
        branches.append(e)
    bm_all = {i: bmesh.new() for i in range(len(branches))}
    nleaf = 170
    for k in range(nleaf):
        bi = int(rng.integers(len(branches)))
        e = branches[bi]
        # leaf centre relative to its branch
        c = Vector((rng.normal(0, 0.16), rng.normal(0, 0.42), rng.normal(0, 0.38)))
        ln = rng.uniform(0.07, 0.13)
        wd = ln * rng.uniform(0.38, 0.55)
        # random orientation
        q = Quaternion(Vector(rng.normal(size=3)).normalized(), rng.uniform(0, math.pi))
        pts = []
        nseg = 10
        for j in range(nseg):
            a = 2 * math.pi * j / nseg
            x = math.cos(a) * ln / 2
            y = math.sin(a) * wd / 2 * (1 - 0.35 * math.cos(a))     # pointed tip
            pts.append(c + q @ Vector((x, y, 0)))
        bm = bm_all[bi]
        bm.faces.new([bm.verts.new(p) for p in pts])
    for bi, e in enumerate(branches):
        me = bpy.data.meshes.new(f'Leaves{bi}')
        bm_all[bi].to_mesh(me); bm_all[bi].free()
        ob = bpy.data.objects.new(f'Leaves{bi}', me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = e
        ob.data.materials.append(leaf_mat)
        # sway: slow rotation of the branch, baked as sparse bezier keys
        ph = rng.uniform(0, 6.28, 3)
        fr = rng.uniform(0.11, 0.19, 3)          # Hz
        amp = np.radians(rng.uniform(0.5, 1.2, 3))
        e.rotation_mode = 'XYZ'
        for f in range(-8, SH.TOTAL_FRAMES + 12, 4):
            tt = f / SH.FPS
            e.rotation_euler = tuple(float(amp[i] * math.sin(2 * math.pi * fr[i] * tt + ph[i])
                                           + 0.4 * amp[i] * math.sin(2 * math.pi * fr[i] * 2.3 * tt + 2 * ph[i])) for i in range(3))
            e.keyframe_insert('rotation_euler', frame=f)
    return branches


def light_area(name, loc, target, size, power, color, size_y=None, spread=math.pi, soft_edge=True):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = power
    ld.color = color
    ld.size = size
    if size_y:
        ld.shape = 'RECTANGLE'
        ld.size_y = size_y
    ld.spread = spread
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if soft_edge:
        # silk lit from behind: hot centre, soft fall-off to the frame
        ld.use_nodes = True
        nt = ld.node_tree
        em = nt.nodes.get('Emission')
        geo = nt.nodes.new('ShaderNodeNewGeometry')
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(geo.outputs['Parametric'], sep.inputs[0])
        fx = math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', 1.0, sep.outputs['X']), sep.outputs['X'])
        fy = math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', 1.0, sep.outputs['Y']), sep.outputs['Y'])
        f = math_node(nt, 'MULTIPLY', fx, fy)             # 0..1/16
        f = math_node(nt, 'POWER', math_node(nt, 'MULTIPLY', f, 16.0), 0.55)
        f = math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', f, 1.25), 0.12)
        nt.links.new(f, em.inputs['Strength'])
    return ob


def build_lights():
    d = Vector(CFG['sun_dir']).normalized()
    sun = bpy.data.lights.new('Sun', 'SUN')
    sun.energy = CFG['sun_strength']
    sun.angle = CFG['sun_angle']
    sun.color = CFG['sun_color']
    so = bpy.data.objects.new('Sun', sun)
    bpy.context.scene.collection.objects.link(so)
    so.location = -d * 6
    so.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    W = WIN
    # sky light entering through the same window
    cy, cz = (W['y0'] + W['y1']) / 2, (W['z0'] + W['z1']) / 2
    light_area('Sky_Window', (ROOM['x0'] + 0.03, cy, cz), (0.2, 0.0, 0.0), W['y1'] - W['y0'], CFG['sky_power'],
               CFG['sky_color'], size_y=W['z1'] - W['z0'], soft_edge=False)
    # large silk overhead / front-left: the classic jewellery "tent" source
    light_area('Silk_Key', (-0.62, -0.95, 0.42), (0, 0, 0.02), 1.3, CFG['silk_power'], CFG['silk_color'], size_y=0.8)
    light_area('Strip_Key', (-0.787, -0.787, 0.45), (0, 0, 0.01), 0.4, CFG['strip_power'], CFG['silk_color'], size_y=0.8)
    light_area('Silk_Top', (0.05, -0.05, 1.15), (0, 0, 0), 1.3, CFG['top_power'], CFG['silk_color'], size_y=1.3)
    # physical bounce card (white foam core) and black flag
    white = mat_simple('FoamCore_White', (0.86, 0.86, 0.84), 0.75)
    black = mat_simple('Flag_Black', (0.012, 0.012, 0.012), 0.95)
    plane_obj('BounceCard', (0.42, -0.12, 0.21), Vector((0.10, 0.30, 0.0)), Vector((0.05, -0.017, 0.21)), white)
    plane_obj('BlackFlag', (0.20, -0.62, 0.22), Vector((0.26, 0.10, 0.0)), Vector((0.0, 0.0, 0.2)), black)
    # stands that hold them (so reflections contain believable studio clutter)
    steel = mat_simple('Stand_Steel', (0.35, 0.35, 0.36), 0.35, 1.0)
    box('Stand_Bounce', (0.50, -0.14, -0.75), (0.52, -0.12, 0.45), steel)
    box('Stand_Flag', (0.46, -0.74, -0.75), (0.48, -0.72, 0.45), steel)
    return so


def build_world():
    w = bpy.data.worlds.new('World')
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = (0.55, 0.70, 1.0, 1)      # blue sky seen through the window
    bg.inputs[1].default_value = 2.2


# ==================================================================== cameras
def build_cameras(W):
    sc = bpy.context.scene
    cams = {}
    body_mat = mat_simple('CameraBody', (0.02, 0.02, 0.022), 0.5)
    for shot in SH.SHOTS:
        cd = bpy.data.cameras.new(f"Cam_{shot['name']}")
        cd.sensor_fit = 'HORIZONTAL'
        cd.sensor_width = 36.0
        cd.clip_start = 0.01
        cd.clip_end = 30
        cd.dof.use_dof = True
        cd.dof.aperture_blades = 9
        cd.dof.aperture_rotation = 0.3
        cd.dof.aperture_ratio = 1.0
        co = bpy.data.objects.new(f"Cam_{shot['name']}", cd)
        sc.collection.objects.link(co)
        co.rotation_mode = 'QUATERNION'
        cams[shot['name']] = co
        # the camera itself (matte-box + body) so the mirror surfaces can see it
        cb = box(f"CamBody_{shot['name']}", (-0.065, -0.05, 0.02), (0.065, 0.05, 0.16), body_mat)
        cb.parent = co
        cb.visible_camera = False
        cb.visible_shadow = False
        ln = box(f"CamLens_{shot['name']}", (-0.038, -0.038, 0.002), (0.038, 0.038, 0.02), body_mat)
        ln.parent = co
        ln.visible_camera = False
        ln.visible_shadow = False
        prev_q = None
        for f in range(shot['start'] - 2, shot['end'] + 3):
            st = SH.camera_state(shot, f, W)
            co.location = st['loc']
            q = st['quat']
            if prev_q is not None and q.dot(prev_q) < 0:
                q = -q
            prev_q = q.copy()
            co.rotation_quaternion = q
            cd.lens = st['lens']
            cd.dof.focus_distance = st['focus']
            cd.dof.aperture_fstop = st['fstop']
            co.keyframe_insert('location', frame=f)
            co.keyframe_insert('rotation_quaternion', frame=f)
            cd.keyframe_insert('lens', frame=f)
            cd.dof.keyframe_insert('focus_distance', frame=f)
            cd.dof.keyframe_insert('aperture_fstop', frame=f)
        mk = sc.timeline_markers.new(shot['name'], frame=shot['start'])
        mk.camera = co
    # linear interpolation between the baked per-frame keys
    for ob in list(bpy.data.objects) + list(bpy.data.cameras):
        ad = ob.animation_data
        if not ad or not ad.action:
            continue
        try:
            fcs = []
            act = ad.action
            if hasattr(act, 'layers') and len(act.layers):
                for layer in act.layers:
                    for strip in layer.strips:
                        for bag in strip.channelbags:
                            fcs += list(bag.fcurves)
            else:
                fcs = list(act.fcurves)
            if ob.name.startswith('Cam_'):
                for fc in fcs:
                    for kp in fc.keyframe_points:
                        kp.interpolation = 'LINEAR'
        except Exception as ex:
            print('fcurve interp warn', ex)
    sc.camera = cams[SH.SHOTS[0]['name']]
    return cams


# ============================================================ render settings
def setup_render():
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.render.fps = SH.FPS
    sc.frame_start = 1
    sc.frame_end = SH.TOTAL_FRAMES
    sc.render.resolution_x = 1920
    sc.render.resolution_y = 1080
    sc.render.resolution_percentage = 100
    c = sc.cycles
    c.device = 'CPU'
    c.samples = 96
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.03
    c.adaptive_min_samples = 16
    c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.denoising_prefilter = 'ACCURATE'
    c.max_bounces = 5
    c.diffuse_bounces = 2
    c.glossy_bounces = 4
    c.transmission_bounces = 2
    c.transparent_max_bounces = 8
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.sample_clamp_indirect = 6.0
    c.sample_clamp_direct = 0.0
    c.blur_glossy = 0.3
    c.pixel_filter_type = 'BLACKMAN_HARRIS'
    c.filter_width = 1.5
    c.seed = 0
    c.use_animated_seed = True
    sc.render.use_persistent_data = True
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5          # 180 degree shutter
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    sc.view_settings.exposure = -0.5
    sc.display_settings.display_device = 'sRGB'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.color_depth = '16'
    sc.render.image_settings.compression = 15
    sc.render.film_transparent = False
    sc.render.threads_mode = 'AUTO'


def main(out_path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    root, W, tilt = build_product()
    print('resting tilt (deg):', math.degrees(tilt))
    build_table()
    build_room()
    build_foliage()
    build_lights()
    build_world()
    build_cameras(W)
    setup_render()
    for im in bpy.data.images:
        if im.filepath:
            im.filepath = bpy.path.relpath(im.filepath, start=os.path.dirname(out_path))
    bpy.ops.wm.save_as_mainfile(filepath=out_path, relative_remap=True)
    print('saved', out_path)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'blend', 'wellness_bracelet_film.blend')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    main(os.path.abspath(out))
