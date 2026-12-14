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
MAX_DEPTH_M = 0.0009
UV_ROT = math.radians(14.0)
UV_OFF = (0.1911, 0.9904)        # chosen so that open pores lie in front of the module

CFG = dict(
    yaw=math.radians(150.0),           # bracelet rotation on the table
    sun_dir=(0.72, -0.50, -0.48),      # direction the sunlight travels
    sun_strength=6.0,
    sun_angle=math.radians(2.4),       # sun through a light diffusion frame
    sun_color=(1.0, 0.90, 0.78),
    sky_power=20.0,
    sky_color=(0.72, 0.86, 1.0),
    silk_power=4.5,
    top_power=5.0,
    strip_power=3.0,
    kicker_power=1.3,
    silk_color=(1.0, 0.97, 0.93),
    wall_albedo=0.42,
    disp_half=0.135, disp_fine_half=0.05, disp_step=0.00011,
    leaf_seed=7,
    dust_seed=21, dust_table_fibres=130, dust_table_specks=380, dust_sil_fibres=42, dust_sil_specks=420,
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
def mat_rose_gold(name, aniso=0.3):
    """Polished rose-gold PVD on steel.  A real piece is never an ideal mirror:
    polishing haze, wipe marks and a handling film modulate the micro-roughness,
    the surface is very slightly wavy (reflections wobble), and it carries
    random hairline scratches that flash inside the highlights."""
    m = bpy.data.materials.new(name)
    nt = nt_clear(m)
    out = N(nt, 'ShaderNodeOutputMaterial')
    b = N(nt, 'ShaderNodeBsdfPrincipled')
    L(nt, b.outputs[0], out.inputs[0])
    tc = N(nt, 'ShaderNodeTexCoord')
    obj = tc.outputs['Object']
    b.inputs['Metallic'].default_value = 1.0
    b.inputs['Specular Tint'].default_value = (1.0, 0.95, 0.91, 1)
    # --- micro-roughness: polish + handling film (blotches) + wipe streaks
    smudge = noise(nt, obj, 150.0, detail=3, rough=0.6, dist=0.8)
    wipe = noise(nt, obj, 1.0, detail=2, rough=0.5, mapping_scale=(70, 1500, 520), rot=(0.2, 0.5, 0.9))
    fine = noise(nt, obj, 5200.0, detail=2, rough=0.6)
    film = math_node(nt, 'ADD', maprange(nt, smudge.outputs['Fac'], 0.44, 0.66, 0.0, 1.0),
                     math_node(nt, 'MULTIPLY', maprange(nt, wipe.outputs['Fac'], 0.52, 0.70, 0.0, 1.0), 0.6))
    r1 = maprange(nt, film, 0.0, 1.6, 0.05, 0.24)
    r2 = math_node(nt, 'MULTIPLY', fine.outputs['Fac'], 0.03)
    L(nt, math_node(nt, 'ADD', r1, r2), b.inputs['Roughness'])
    # --- hairline scratches (random directions) + a few deeper ones
    h = None
    for rot, sc, lo, hi, amp in [((0.3, 0.2, 0.1), (45, 15000, 15000), 0.630, 0.665, 1.0),
                                 ((1.1, 0.7, 2.0), (60, 19000, 19000), 0.640, 0.670, 0.8),
                                 ((2.2, 1.9, 0.6), (30, 12000, 12000), 0.655, 0.680, 1.2),
                                 ((0.9, 2.6, 1.4), (18, 6000, 6000), 0.715, 0.735, 3.5)]:
        nz = noise(nt, obj, 1.0, detail=0.0, rough=0.5, mapping_scale=sc, rot=rot)
        s = maprange(nt, nz.outputs['Fac'], lo, hi, 0.0, amp)
        h = s if h is None else math_node(nt, 'ADD', h, s)
    n_scr = bump(nt, h, 1.0, 8.0e-7)
    # --- polishing waviness ("orange peel", ~0.1 deg) so that reflections are not ideal
    wav = noise(nt, obj, 650.0, detail=1.0, rough=0.5, dist=0.3)
    n_all = bump(nt, wav.outputs['Fac'], 1.0, 4.0e-6, normal=n_scr)
    L(nt, n_all, b.inputs['Normal'])
    b.inputs['Anisotropic'].default_value = aniso
    tg = N(nt, 'ShaderNodeTangent', direction_type='UV_MAP')
    L(nt, tg.outputs[0], b.inputs['Tangent'])
    tint = ramp(nt, film, [(0.0, (0.905, 0.640, 0.540, 1)), (1.0, (0.875, 0.620, 0.530, 1))])
    L(nt, tint.outputs[0], b.inputs['Base Color'])
    return m


def mat_silicone(name):
    """Soft-touch matte liquid-silicone rubber, greige-taupe: SSS, sheen, spark-
    eroded mould grain, hand-trimmed parting line.  (Lint and dust are real
    geometry, see build_dust.)"""
    m = bpy.data.materials.new(name)
    nt = nt_clear(m)
    out = N(nt, 'ShaderNodeOutputMaterial')
    b = N(nt, 'ShaderNodeBsdfPrincipled')
    L(nt, b.outputs[0], out.inputs[0])
    tc = N(nt, 'ShaderNodeTexCoord')
    obj = tc.outputs['Object']
    uv = tc.outputs['UV']
    var = noise(nt, obj, 260.0, detail=3, rough=0.55)
    col = ramp(nt, var.outputs['Fac'], [(0.3, (0.172, 0.148, 0.130, 1)), (0.7, (0.192, 0.166, 0.146, 1))])
    # skin oil picked up in wear: slightly darker, glossier blotches
    oil = noise(nt, obj, 420.0, detail=2, rough=0.6, dist=0.5)
    oilm = maprange(nt, oil.outputs['Fac'], 0.56, 0.72, 0.0, 1.0)
    L(nt, mix_color(nt, math_node(nt, 'MULTIPLY', oilm, 0.10), col.outputs[0], (0.14, 0.12, 0.105, 1)), b.inputs['Base Color'])
    b.inputs['Subsurface Weight'].default_value = 0.22
    b.inputs['Subsurface Radius'].default_value = (1.0, 0.70, 0.52)
    b.inputs['Subsurface Scale'].default_value = 0.0008
    b.inputs['Subsurface Anisotropy'].default_value = 0.2
    b.inputs['IOR'].default_value = 1.41
    b.inputs['Sheen Weight'].default_value = 0.16
    b.inputs['Sheen Roughness'].default_value = 0.42
    b.inputs['Sheen Tint'].default_value = (1.0, 0.97, 0.94, 1)
    rv = noise(nt, obj, 700.0, detail=2)
    rbase = maprange(nt, rv.outputs['Fac'], 0.3, 0.7, 0.46, 0.58)
    L(nt, math_node(nt, 'SUBTRACT', rbase, math_node(nt, 'MULTIPLY', oilm, 0.14)), b.inputs['Roughness'])
    g1 = noise(nt, obj, 42000.0, detail=2, rough=0.7)
    g2 = noise(nt, obj, 9000.0, detail=2, rough=0.6)
    hgt = math_node(nt, 'ADD', g1.outputs['Fac'], math_node(nt, 'MULTIPLY', g2.outputs['Fac'], 1.6))
    sepuv = N(nt, 'ShaderNodeSeparateXYZ')
    L(nt, uv, sepuv.inputs[0])
    v = sepuv.outputs['Y']
    pl = None
    for v0 in (0.25, 0.75):
        d = math_node(nt, 'ABSOLUTE', math_node(nt, 'SUBTRACT', v, v0))
        ridge = maprange(nt, d, 0.0, 0.0040, 1.0, 0.0)
        ridge = math_node(nt, 'POWER', ridge, 2.0)
        pl = ridge if pl is None else math_node(nt, 'ADD', pl, ridge)
    irr = noise(nt, obj, 1500.0, detail=2)
    pl = math_node(nt, 'MULTIPLY', pl, maprange(nt, irr.outputs['Fac'], 0.3, 0.7, 0.35, 1.0))
    n1 = bump(nt, hgt, 0.8, 9.0e-6)
    n2 = bump(nt, pl, 0.9, 3.0e-5, normal=n1)
    L(nt, n2, b.inputs['Normal'])
    return m


def mat_pearl(name):
    """White mother-of-pearl cabochon.
      * the cloudy growth pattern lives in the body (it is the same from every
        angle, like the real shell), with faint pink / blue-green interference
        tints that shift with the viewing angle,
      * a soft, broad lustre from the platelet layer under the surface,
      * a polished, optically flat surface that mirrors the light source crisply."""
    m = bpy.data.materials.new(name)
    nt = nt_clear(m)
    out = N(nt, 'ShaderNodeOutputMaterial')
    tc = N(nt, 'ShaderNodeTexCoord')
    obj = tc.outputs['Object']
    flow = noise(nt, obj, 150.0, detail=2.5, rough=0.55, dist=1.7, mapping_scale=(1.0, 0.2, 1.8), rot=(0, 0.6, 0))
    blot = noise(nt, obj, 300.0, detail=2.0, rough=0.55, dist=1.1, mapping_scale=(1.3, 0.2, 1.0), rot=(0, 2.1, 0))
    hue_n = noise(nt, obj, 95.0, detail=1.0, rough=0.5, dist=0.8, mapping_scale=(1.0, 0.2, 1.3), rot=(0, 1.3, 0))
    tilt = math_node(nt, 'ADD', flow.outputs['Fac'], math_node(nt, 'MULTIPLY', blot.outputs['Fac'], 0.55))
    n_plate = bump(nt, tilt, 1.0, 2.3e-4)
    lw = N(nt, 'ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.5
    ph = math_node(nt, 'FRACT', math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', hue_n.outputs['Fac'], 2.2),
                                          math_node(nt, 'MULTIPLY', lw.outputs['Facing'], 1.6)))
    iri = ramp(nt, ph, [(0.00, (1.00, 0.80, 0.87, 1)), (0.25, (1.00, 0.96, 0.86, 1)), (0.50, (0.80, 1.00, 0.93, 1)),
                        (0.72, (0.82, 0.90, 1.00, 1)), (1.00, (1.00, 0.80, 0.87, 1))])
    cloud_c = ramp(nt, tilt, [(0.30, (0.50, 0.49, 0.475, 1)), (0.52, (0.90, 0.89, 0.87, 1)),
                              (0.74, (0.66, 0.655, 0.65, 1)), (1.00, (0.93, 0.92, 0.905, 1))])
    body_c = mix_color(nt, 0.55, cloud_c.outputs[0], iri.outputs[0], 'MULTIPLY')
    body = N(nt, 'ShaderNodeBsdfPrincipled')
    L(nt, body_c, body.inputs['Base Color'])
    body.inputs['Roughness'].default_value = 0.42
    body.inputs['IOR'].default_value = 1.53
    body.inputs['Subsurface Weight'].default_value = 0.30
    body.inputs['Subsurface Radius'].default_value = (1.0, 0.93, 0.86)
    body.inputs['Subsurface Scale'].default_value = 0.0005
    body.inputs['Coat Weight'].default_value = 1.0
    body.inputs['Coat Roughness'].default_value = 0.03
    body.inputs['Coat IOR'].default_value = 1.60
    lus = N(nt, 'ShaderNodeBsdfPrincipled')
    L(nt, mix_color(nt, 0.85, (0.95, 0.94, 0.93, 1), iri.outputs[0], 'MULTIPLY'), lus.inputs['Base Color'])
    lus.inputs['Metallic'].default_value = 1.0
    lus.inputs['Roughness'].default_value = 0.33
    lus.inputs['Anisotropic'].default_value = 0.4
    L(nt, n_plate, lus.inputs['Normal'])
    lus.inputs['Coat Weight'].default_value = 1.0
    lus.inputs['Coat Roughness'].default_value = 0.03
    lus.inputs['Coat IOR'].default_value = 1.60
    mix = N(nt, 'ShaderNodeMixShader')
    mix.inputs[0].default_value = 0.34
    L(nt, body.outputs[0], mix.inputs[1])
    L(nt, lus.outputs[0], mix.inputs[2])
    L(nt, mix.outputs[0], out.inputs[0])
    return m


def mat_travertine(name, caustic_path=None, caustic_half=0.075):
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
    # micro detail that survives macro magnification (calcite grain)
    mg = noise(nt, obj, 9000.0, detail=2, rough=0.7)
    cr = noise(nt, obj, 30000.0, detail=1, rough=0.5)
    cmul = math_node(nt, 'ADD', 0.90, math_node(nt, 'MULTIPLY', mg.outputs['Fac'], 0.20))
    mulc = N(nt, 'ShaderNodeVectorMath', operation='SCALE')
    L(nt, alb.outputs['Color'], mulc.inputs[0])
    L(nt, cmul, mulc.inputs['Scale'])
    L(nt, mulc.outputs[0], b.inputs['Base Color'])
    # honed finish: semi-gloss with tiny brighter crystal faces
    spark = maprange(nt, cr.outputs['Fac'], 0.68, 0.78, 0.0, 0.16)
    rr = math_node(nt, 'ADD', rgh.outputs['Color'], math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', mg.outputs['Fac'], 0.5), 0.14))
    L(nt, math_node(nt, 'SUBTRACT', rr, spark, clamp=True), b.inputs['Roughness'])
    b.inputs['IOR'].default_value = 1.55
    b.inputs['Specular IOR Level'].default_value = 0.5
    pinh = noise(nt, obj, 5200.0, detail=1.5, rough=0.6)
    pin = maprange(nt, pinh.outputs['Fac'], 0.66, 0.74, 0.0, 1.0)
    hm = math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', hgt.outputs['Color'], MAX_DEPTH_M * 1.05 * 0.6),
                   math_node(nt, 'MULTIPLY', mg.outputs['Fac'], 9.0e-6))
    hm = math_node(nt, 'SUBTRACT', hm, math_node(nt, 'MULTIPLY', pin, 4.5e-5))
    L(nt, bump(nt, hm, 1.0, 1.0), b.inputs['Normal'])
    if caustic_path:
        # sun -> polished metal -> stone (photon-traced, see caustics.py):  L = albedo * E / pi
        im = bpy.data.images.load(caustic_path, check_existing=True)
        im.colorspace_settings.name = 'Non-Color'
        cm = N(nt, 'ShaderNodeMapping')
        s = 1.0 / (2 * caustic_half)
        cm.inputs['Scale'].default_value = (s, s, 1)
        cm.inputs['Location'].default_value = (0.5, 0.5, 0)
        L(nt, obj, cm.inputs['Vector'])
        ct = N(nt, 'ShaderNodeTexImage', image=im, interpolation='Linear', extension='CLIP')
        L(nt, cm.outputs[0], ct.inputs['Vector'])
        k = CFG['sun_strength'] / math.pi
        sc = CFG['sun_color']
        gold = (0.90 * sc[0] * k, 0.62 * sc[1] * k, 0.49 * sc[2] * k, 1)
        e1 = mix_color(nt, 1.0, ct.outputs['Color'], gold, 'MULTIPLY')
        e2 = mix_color(nt, 1.0, e1, mulc.outputs[0], 'MULTIPLY')
        L(nt, e2, b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = 1.0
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
def build_product():
    """Returns (root, W, objs).  W holds the two frames the shots refer to:
    'mod' (rigid module, tilted resting pose) and 'flat' (keepers lying flat)."""
    parts, info = P.assemble()
    yaw = Matrix.Rotation(CFG['yaw'], 4, 'Z')
    root = bpy.data.objects.new('Bracelet', None)
    bpy.context.scene.collection.objects.link(root)
    root.matrix_world = yaw
    gold_plate = mat_rose_gold('RoseGold_Plate', aniso=0.25)
    gold_turned = mat_rose_gold('RoseGold_Turned', aniso=0.45)
    gold_keeper = mat_rose_gold('RoseGold_Keeper', aniso=0.20)
    sil = mat_silicone('Silicone_Taupe')
    pearl = mat_pearl('MotherOfPearl')
    mats = dict(Plate=gold_plate, Saddle=gold_plate, Bezel=gold_turned, Pearl=pearl, StrapR=sil, StrapL=sil,
                KeeperA=gold_keeper, KeeperB=gold_keeper)
    objs = {}
    for k, (V, F, UV) in parts.items():
        ob = make_mesh(k, V, F, UV)
        ob.parent = root
        ob.data.materials.append(mats[k])
        objs[k] = ob
    Mm = Matrix(info['module_matrix'].tolist())
    Mm.translation = Mm.translation * P.MM
    W = dict(mod=yaw @ Mm, flat=yaw @ Matrix.Translation((0, 0, info['keeper_height'] * P.MM)))
    bpy.context.view_layer.update()
    return root, W, objs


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


def stone_axis():
    """Non-uniform grid axis: 0.11 mm cells under and around the product,
    growing to 0.45 mm towards the edge of the displaced patch."""
    fine, h_f, h = CFG['disp_step'], CFG['disp_fine_half'], CFG['disp_half']
    xs = list(np.arange(0.0, h_f + fine / 2, fine))
    st = fine
    while xs[-1] < h:
        st = min(st * 1.012, 0.00045)
        xs.append(xs[-1] + st)
    xs = np.array(xs)
    return np.concatenate([-xs[:0:-1], xs])


def build_table(caustic_path=None):
    stone = mat_travertine('Travertine', caustic_path)
    xs = stone_axis()
    h = float(xs[-1])
    sample = height_sampler()
    centre = grid_mesh('StoneTop_Displaced', xs, xs, zfun=lambda X, Y: sample(X, Y).astype(np.float32))
    centre.data.materials.append(stone)
    print('stone grid %d x %d, half %.3f m' % (len(xs), len(xs), h))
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
    quad([(x0, y0, 0), (x0, y0, -th), (x1, y0, -th), (x1, y0, 0)])
    quad([(x0, y1, 0), (x1, y1, 0), (x1, y1, -th), (x0, y1, -th)])
    quad([(x0, y0, 0), (x0, y1, 0), (x0, y1, -th), (x0, y0, -th)])
    quad([(x1, y0, 0), (x1, y0, -th), (x1, y1, -th), (x1, y1, 0)])
    me = bpy.data.meshes.new('StoneSlab')
    bm.to_mesh(me); bm.free()
    slab = bpy.data.objects.new('StoneSlab', me)
    bpy.context.scene.collection.objects.link(slab)
    slab.data.materials.append(stone)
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
    a = CFG['wall_albedo']
    wall = mat_plaster('Plaster_Wall', (a, a * 0.96, a * 0.89, 1))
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
    cy, cz = (W['y0'] + W['y1']) / 2, (W['z0'] + W['z1']) / 2
    # cool skylight through the window: the fill that makes the shadows bluer than the key
    light_area('Sky_Window', (ROOM['x0'] + 0.03, cy, cz), (0.2, 0.0, 0.0), W['y1'] - W['y0'], CFG['sky_power'],
               CFG['sky_color'], size_y=W['z1'] - W['z0'], soft_edge=False)
    # overhead 1.8 m silk with a hot centre: the gradient the upward-facing metal mirrors
    light_area('Silk_Top', (0.10, -0.12, 1.10), (0, 0, 0), 1.8, CFG['top_power'], (0.93, 0.96, 1.0), size_y=1.8)
    # 1.2 x 0.8 m silk, front-left: lights the shadow side of the product
    light_area('Silk_Key', (-0.62, -0.95, 0.42), (0, 0, 0.02), 1.2, CFG['silk_power'], CFG['silk_color'], size_y=0.8)
    # narrow strip box: draws the long highlight along the polished metal.  In the
    # opening shot a grip slides it along its rail, so the highlight travels.
    strip = light_area('Strip_Key', (-0.50, -0.86, 0.30), (0, 0, 0.01), 0.75, CFG['strip_power'], CFG['silk_color'],
                       size_y=0.07, soft_edge=False)
    p1 = Vector((-0.50, -0.86, 0.30)); p0 = p1 + Vector((0.42, -0.24, 0.0))
    for f in range(-2, 100):
        t = min(max((f - 1) / 80.0, 0.0), 1.0)
        e = 1 - (1 - t) ** 2.2
        strip.location = p0.lerp(p1, e)
        strip.keyframe_insert('location', frame=f)
    # second strip, camera right and a little behind: edge line on the far side
    light_area('Strip_Rim', (0.62, -0.30, 0.22), (0, 0, 0.01), 0.07, CFG['strip_power'] * 0.7, CFG['silk_color'],
               size_y=0.6, soft_edge=False)
    # small bare kicker far up front: pin glints on bevels and on the cabochon
    # (2 % of the key, its shadow is not visible)
    kd = bpy.data.lights.new('Kicker', 'POINT')
    kd.energy = CFG['kicker_power']
    kd.shadow_soft_size = 0.008
    kd.color = (1.0, 0.95, 0.88)
    ko = bpy.data.objects.new('Kicker', kd)
    bpy.context.scene.collection.objects.link(ko)
    ko.location = (-0.38, -0.92, 0.62)
    white = mat_simple('FoamCore_White', (0.86, 0.86, 0.84), 0.75)
    black = mat_simple('Flag_Black', (0.012, 0.012, 0.012), 0.95)
    plane_obj('BounceCard', (0.42, -0.12, 0.21), Vector((0.10, 0.30, 0.0)), Vector((0.05, -0.017, 0.21)), white)
    plane_obj('BlackFlag', (0.30, -0.66, 0.26), Vector((0.30, 0.12, 0.0)), Vector((0.0, 0.0, 0.26)), black)
    # black velvet card and a white card lying on the stone in front of the product
    # (out of frame): the crowned bar mirrors the table, the cards draw a
    # black / white break with crisp edges into that reflection.
    yaw = CFG['yaw']
    em = Vector((-math.sin(yaw), math.cos(yaw), 0.0)); et = Vector((math.cos(yaw), math.sin(yaw), 0.0))
    c = em * 0.265 + et * 0.045
    plane_obj('TableCard_Black', (c.x, c.y, 0.0012), et * 0.075, em * 0.07, black)
    c = em * 0.275 - et * 0.115
    plane_obj('TableCard_White', (c.x, c.y, 0.0012), et * 0.07, em * 0.08, white)
    steel = mat_simple('Stand_Steel', (0.35, 0.35, 0.36), 0.35, 1.0)
    box('Stand_Bounce', (0.50, -0.14, -0.75), (0.52, -0.12, 0.45), steel)
    box('Stand_Flag', (0.60, -0.78, -0.75), (0.62, -0.76, 0.52), steel)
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


def build_caustics(objs):
    path = os.path.join(TEX, 'caustic_sun.exr')
    import caustics as CA
    metal = [objs[k] for k in ('Plate', 'Saddle', 'Bezel', 'KeeperA', 'KeeperB')]
    E = CA.bake(metal, list(objs.values()), CFG['sun_dir'], half=0.075, res=3000)
    res = E.shape[0]
    img = bpy.data.images.new('caustic_sun', res, res, alpha=False, float_buffer=True)
    px = np.empty((res, res, 4), np.float32)
    px[..., 0] = E; px[..., 1] = E; px[..., 2] = E; px[..., 3] = 1.0
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = path
    img.file_format = 'OPEN_EXR'
    img.save()
    bpy.data.images.remove(img)
    return path


def build_dust(objs):
    """Lint fibres and dust specks as real geometry: on the stone, on the
    silicone (which attracts lint) and a few on the metal and the pearl."""
    rng = np.random.default_rng(CFG['dust_seed'])
    sample = height_sampler()
    V, F = [], []

    def add_fibre(c, t, bdir, n, length, rad, curl):
        ns_ = 9
        base = len(V)
        k1, k2 = rng.normal(0, curl), rng.normal(0, curl)
        for i in range(ns_):
            s = (i / (ns_ - 1) - 0.5) * length
            u = s / length
            off = bdir * (k1 * u * u + k2 * u * u * u) * length + n * (rad * 1.05 + abs(u) ** 2 * length * 0.035)
            p = c + t * s + off
            for a, b_ in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                V.append(p + (bdir * a + n * b_) * rad)
        for i in range(ns_ - 1):
            for k in range(4):
                k2_ = (k + 1) % 4
                F.append((base + i * 4 + k, base + i * 4 + k2_, base + (i + 1) * 4 + k2_, base + (i + 1) * 4 + k))
        F.append((base + 3, base + 2, base + 1, base))
        e = base + (ns_ - 1) * 4
        F.append((e, e + 1, e + 2, e + 3))

    def add_speck(c, n, size):
        base = len(V)
        q = rng.normal(size=(4, 3)); q /= np.linalg.norm(q, axis=1, keepdims=True)
        q *= size * rng.uniform(0.6, 1.3, (4, 1))
        for v in q:
            V.append(c + n * size * 0.6 + v)
        F.extend([(base, base + 1, base + 2), (base, base + 2, base + 3), (base, base + 3, base + 1), (base + 1, base + 3, base + 2)])

    up = np.array([0.0, 0.0, 1.0])
    # --- on the stone
    for _ in range(CFG['dust_table_fibres']):
        r = 0.105 * math.sqrt(rng.random()); a = rng.uniform(0, 2 * math.pi)
        x, y = r * math.cos(a), r * math.sin(a)
        z = float(sample(np.array([x]), np.array([y]))[0])
        if z < -0.00004:
            continue
        th = rng.uniform(0, math.pi)
        t = np.array([math.cos(th), math.sin(th), 0.0]); bd = np.array([-t[1], t[0], 0.0])
        add_fibre(np.array([x, y, max(z, 0.0)]), t, bd, up, rng.uniform(0.0004, 0.0024), rng.uniform(5e-6, 9e-6), 0.5)
    for _ in range(CFG['dust_table_specks']):
        r = 0.105 * math.sqrt(rng.random()); a = rng.uniform(0, 2 * math.pi)
        x, y = r * math.cos(a), r * math.sin(a)
        z = float(sample(np.array([x]), np.array([y]))[0])
        add_speck(np.array([x, y, z]), up, rng.uniform(7e-6, 2.2e-5))

    # --- on the product
    def surface_points(ob, count, top_bias):
        me = ob.data
        M = np.array(ob.matrix_world)
        co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        quads = np.array([tuple(p.vertices) for p in me.polygons if len(p.vertices) == 4])
        a, b_, c, d = (co[quads[:, i]] for i in range(4))
        nrm = np.cross(c - a, d - b_)
        area = 0.5 * np.linalg.norm(nrm, axis=1)
        nrm /= (2 * area[:, None] + 1e-20)
        wgt = area * np.clip(nrm[:, 2], 0, 1) ** top_bias + area * 0.04
        idx = rng.choice(len(quads), count, p=wgt / wgt.sum())
        u, v = rng.random((count, 1)), rng.random((count, 1))
        pts = (a[idx] * (1 - u) + b_[idx] * u) * (1 - v) + (d[idx] * (1 - u) + c[idx] * u) * v
        return pts, nrm[idx]

    def tangent(n):
        r = rng.normal(size=3)
        t = r - n * (r @ n)
        t /= np.linalg.norm(t)
        return t, np.cross(n, t)

    for name, nf, nsp in (('StrapR', CFG['dust_sil_fibres'], CFG['dust_sil_specks']), ('StrapL', CFG['dust_sil_fibres'], CFG['dust_sil_specks'])):
        pts, nrm = surface_points(objs[name], nf, 1.0)
        for p, n in zip(pts, nrm):
            t, bd = tangent(n)
            add_fibre(p, t, bd, n, rng.uniform(0.00025, 0.0011), rng.uniform(4e-6, 8e-6), 0.35)
        pts, nrm = surface_points(objs[name], nsp, 1.0)
        for p, n in zip(pts, nrm):
            add_speck(p, n, rng.uniform(8e-6, 2.6e-5))
    for name, nsp in (('Plate', 130), ('Bezel', 40), ('KeeperA', 16), ('KeeperB', 16), ('Pearl', 12)):
        pts, nrm = surface_points(objs[name], nsp, 1.5)
        for p, n in zip(pts, nrm):
            add_speck(p, n, rng.uniform(6e-6, 1.6e-5))
    pts, nrm = surface_points(objs['Plate'], 9, 1.0)
    for p, n in zip(pts, nrm):
        t, bd = tangent(n)
        add_fibre(p, t, bd, n, rng.uniform(0.0003, 0.0008), 4e-6, 0.3)

    V = np.array(V, np.float32)
    me = bpy.data.meshes.new('Dust')
    me.from_pydata(V.tolist(), [], F)
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new('Dust', me)
    bpy.context.scene.collection.objects.link(ob)
    dm = bpy.data.materials.new('Dust_Lint')
    nt = nt_clear(dm)
    out = N(nt, 'ShaderNodeOutputMaterial')
    b = N(nt, 'ShaderNodeBsdfPrincipled')
    L(nt, b.outputs[0], out.inputs[0])
    oi = N(nt, 'ShaderNodeNewGeometry')
    cr = ramp(nt, oi.outputs['Random Per Island'], [(0.0, (0.34, 0.31, 0.27, 1)), (0.6, (0.56, 0.53, 0.48, 1)),
                                                    (0.85, (0.30, 0.33, 0.42, 1)), (1.0, (0.16, 0.14, 0.13, 1))])
    L(nt, cr.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.55
    b.inputs['Subsurface Weight'].default_value = 0.0
    ob.data.materials.append(dm)
    ob.visible_shadow = True
    print('dust: %d verts' % len(V))
    return ob


def build_compositor():
    """Lens glare on scene-referred data: only the genuinely blown speculars
    (many stops over white) bloom a little, before the view transform."""
    sc = bpy.context.scene
    ng = bpy.data.node_groups.new('LensGlare', 'CompositorNodeTree')
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = ng.nodes.new('CompositorNodeRLayers')
    gl = ng.nodes.new('CompositorNodeGlare')
    out = ng.nodes.new('NodeGroupOutput')
    gl.inputs['Type'].default_value = 'Bloom'
    gl.inputs['Quality'].default_value = 'High'
    gl.inputs['Threshold'].default_value = 6.0
    gl.inputs['Smoothness'].default_value = 0.2
    gl.inputs['Clamp'].default_value = True
    gl.inputs['Maximum'].default_value = 80.0
    gl.inputs['Strength'].default_value = 0.35
    gl.inputs['Saturation'].default_value = 0.9
    gl.inputs['Size'].default_value = 0.35
    ng.links.new(rl.outputs['Image'], gl.inputs['Image'])
    ng.links.new(gl.outputs['Image'], out.inputs[0])
    sc.compositing_node_group = ng
    sc.render.use_compositing = True
    sc.render.compositor_device = 'CPU'            # headless render nodes have no GPU
    sc.render.compositor_precision = 'FULL'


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
    c.max_bounces = 6
    c.diffuse_bounces = 3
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
        sc.view_settings.look = 'AgX - High Contrast'
    except Exception:
        pass
    sc.view_settings.exposure = -0.95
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
    root, W, objs = build_product()
    caustic = build_caustics(objs)
    build_table(caustic)
    build_dust(objs)
    build_room()
    build_foliage()
    build_lights()
    build_world()
    build_cameras(W)
    setup_render()
    build_compositor()
    for im in bpy.data.images:
        if im.filepath:
            im.filepath = bpy.path.relpath(im.filepath, start=os.path.dirname(out_path))
    bpy.ops.wm.save_as_mainfile(filepath=out_path, relative_remap=True, compress=True)
    print('saved', out_path)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'blend', 'wellness_bracelet_film.blend')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    main(os.path.abspath(out))
