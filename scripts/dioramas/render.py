"""Build and render one country's miniature in Blender (bpy) from prep.py output.

Usage: python3 render.py SCENE_DIR OUT.png [samples]
"""
import bpy, bmesh, json, math, os, sys
import numpy as np
from mathutils import Vector, Euler

D = sys.argv[1]; OUT = sys.argv[2]
SAMPLES = int(sys.argv[3]) if len(sys.argv) > 3 else 64
INSET = sys.argv[4] if len(sys.argv) > 4 else None   # model id for a close-up inset render
S = json.load(open(f'{D}/scene.json'))
rng = np.random.default_rng(11)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene

gx0, gy0, gx1, gy1 = S['grid']
E = S['exag']; FR = S['frame_km']; U = S['unit']
LIP = FR * 0.0007

# ------------------------------------------------------------------ terrain
hk = np.load(f'{D}/height_km.npy'); oc = np.load(f'{D}/ocean.npy')
TH, TW = hk.shape
MW = 1500
MH = int(round(MW * TH / TW))
def down(a, w, h):
    from PIL import Image
    return np.asarray(Image.fromarray(a.astype(np.float32), mode='F').resize((w, h), Image.BOX), np.float32)
hm = down(hk, MW, MH); om = down(oc, MW, MH)
from scipy.ndimage import gaussian_filter
hm = gaussian_filter(hm, 1.2)
land = 1 - om
Z = (hm * E + LIP) * np.clip(land * 1.6, 0, 1) - LIP * 0.6 * np.clip(om, 0, 1)
xs = np.linspace(gx0, gx1, MW); ys = np.linspace(gy1, gy0, MH)

def zat(x, y):
    """Bilinear terrain height (scene units) at scene x, y."""
    fx = (np.asarray(x) - gx0) / (gx1 - gx0) * (MW - 1)
    fy = (gy1 - np.asarray(y)) / (gy1 - gy0) * (MH - 1)
    fx = np.clip(fx, 0, MW - 1.001); fy = np.clip(fy, 0, MH - 1.001)
    ix = fx.astype(int); iy = fy.astype(int); tx = fx - ix; ty = fy - iy
    return (Z[iy, ix] * (1 - tx) * (1 - ty) + Z[iy, ix + 1] * tx * (1 - ty) +
            Z[iy + 1, ix] * (1 - tx) * ty + Z[iy + 1, ix + 1] * tx * ty)

def make_grid(name):
    XX, YY = np.meshgrid(xs, ys)
    co = np.stack([XX, YY, Z], -1).reshape(-1, 3).astype(np.float32)
    idx = np.arange(MW * MH).reshape(MH, MW)
    q = np.stack([idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:], idx[:-1, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(co)); me.vertices.foreach_set('co', co.ravel())
    me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel().astype(np.int32))
    me.polygons.add(len(q))
    me.polygons.foreach_set('loop_start', (np.arange(len(q)) * 4).astype(np.int32))
    uv = me.uv_layers.new(name='UVMap')
    u = (co[:, 0] - gx0) / (gx1 - gx0); v = (co[:, 1] - gy0) / (gy1 - gy0)
    uvs = np.stack([u, v], -1)[q.ravel()]
    uv.data.foreach_set('uv', uvs.ravel())
    me.update(); me.validate()
    me.polygons.foreach_set('use_smooth', np.ones(len(q), bool))
    ob = bpy.data.objects.new(name, me); scn.collection.objects.link(ob)
    return ob

terrain = make_grid('terrain')

def node(nt, kind, loc=(0, 0), **kw):
    n = nt.nodes.new(kind); n.location = loc
    for k, v in kw.items(): setattr(n, k, v)
    return n

def principled(nt):
    return nt.nodes.get('Principled BSDF') or node(nt, 'ShaderNodeBsdfPrincipled')

def img(path, colorspace='sRGB'):
    im = bpy.data.images.load(path); im.colorspace_settings.name = colorspace
    return im

# terrain material: mapped colour, satellite land surface, glossy rippled water
mat = bpy.data.materials.new('terrain'); mat.use_nodes = True
nt = mat.node_tree; nt.nodes.clear()
out = node(nt, 'ShaderNodeOutputMaterial', (900, 0))
tc = node(nt, 'ShaderNodeTexCoord', (-1200, 0))
col = node(nt, 'ShaderNodeTexImage', (-900, 200)); col.image = img(f'{D}/color.png'); col.interpolation = 'Cubic'
wat = node(nt, 'ShaderNodeTexImage', (-900, -100)); wat.image = img(f'{D}/water.png', 'Non-Color')
hgt = node(nt, 'ShaderNodeTexImage', (-900, -400)); hgt.image = img(f'{D}/height16.png', 'Non-Color'); hgt.interpolation = 'Cubic'
for n in (col, wat, hgt): nt.links.new(tc.outputs['UV'], n.inputs['Vector'])
# land
pl = node(nt, 'ShaderNodeBsdfPrincipled', (200, 300))
pl.inputs['Roughness'].default_value = 0.88
pl.inputs['Specular IOR Level'].default_value = 0.25
# gentle grain so the surface reads like a painted model, not a flat photo
nz = node(nt, 'ShaderNodeTexNoise', (-600, 500)); nz.inputs['Scale'].default_value = 9000.0 / FR * 60
nz.inputs['Detail'].default_value = 8
nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
mixc = node(nt, 'ShaderNodeMix', (-300, 300)); mixc.data_type = 'RGBA'; mixc.blend_type = 'OVERLAY'
mixc.inputs['Factor'].default_value = 0.10
nt.links.new(col.outputs['Color'], mixc.inputs['A']); nt.links.new(nz.outputs['Color'], mixc.inputs['B'])
nt.links.new(mixc.outputs['Result'], pl.inputs['Base Color'])
b1 = node(nt, 'ShaderNodeBump', (-200, -300)); b1.inputs['Strength'].default_value = 0.9
b1.inputs['Distance'].default_value = S['hmax'] * E * 0.6
nt.links.new(hgt.outputs['Color'], b1.inputs['Height'])
b2 = node(nt, 'ShaderNodeBump', (0, -300)); b2.inputs['Strength'].default_value = 0.25
b2.inputs['Distance'].default_value = FR * 0.0004
nt.links.new(nz.outputs['Fac'], b2.inputs['Height']); nt.links.new(b1.outputs['Normal'], b2.inputs['Normal'])
nt.links.new(b2.outputs['Normal'], pl.inputs['Normal'])
# water
pw = node(nt, 'ShaderNodeBsdfPrincipled', (200, -100))
pw.inputs['Roughness'].default_value = 0.12
pw.inputs['IOR'].default_value = 1.33
nt.links.new(col.outputs['Color'], pw.inputs['Base Color'])
wv = node(nt, 'ShaderNodeTexWave', (-600, -700)); wv.inputs['Scale'].default_value = 9000.0 / FR * 220
wv.inputs['Distortion'].default_value = 6; wv.inputs['Detail'].default_value = 4
nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
nz2 = node(nt, 'ShaderNodeTexNoise', (-600, -950)); nz2.inputs['Scale'].default_value = 9000.0 / FR * 400
nt.links.new(tc.outputs['Object'], nz2.inputs['Vector'])
wm = node(nt, 'ShaderNodeMath', (-300, -800)); wm.operation = 'ADD'
nt.links.new(wv.outputs['Fac'], wm.inputs[0]); nt.links.new(nz2.outputs['Fac'], wm.inputs[1])
bw = node(nt, 'ShaderNodeBump', (0, -700)); bw.inputs['Strength'].default_value = 0.12
bw.inputs['Distance'].default_value = FR * 0.0002
nt.links.new(wm.outputs['Value'], bw.inputs['Height']); nt.links.new(bw.outputs['Normal'], pw.inputs['Normal'])
mix = node(nt, 'ShaderNodeMixShader', (600, 0))
nt.links.new(wat.outputs['Color'], mix.inputs['Fac'])
nt.links.new(pl.outputs['BSDF'], mix.inputs[1]); nt.links.new(pw.outputs['BSDF'], mix.inputs[2])
nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])
terrain.data.materials.append(mat)

# ------------------------------------------------------------------ simple material helper
_mats = {}
def M(name, rgb, rough=0.6, metal=0.0, emit=0.0):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*rgb, 1)
    p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if emit:
        p.inputs['Emission Color'].default_value = (*rgb, 1); p.inputs['Emission Strength'].default_value = emit
    _mats[name] = m
    return m

def lin(c):  # sRGB -> linear
    c = np.asarray(c, float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

# ------------------------------------------------------------------ instanced scatter (trees, buildings)
def instancer(name, pts, cols, scales, kinds, protos, rough=0.8):
    me = bpy.data.meshes.new(name + '_pts')
    me.vertices.add(len(pts)); me.vertices.foreach_set('co', pts.astype(np.float32).ravel())
    a = me.attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[cols, np.ones(len(cols))].astype(np.float32).ravel())
    s = me.attributes.new('sc', 'FLOAT_VECTOR', 'POINT'); s.data.foreach_set('vector', scales.astype(np.float32).ravel())
    k = me.attributes.new('kind', 'INT', 'POINT'); k.data.foreach_set('value', kinds.astype(np.int32))
    r = me.attributes.new('rz', 'FLOAT', 'POINT'); r.data.foreach_set('value', (rng.random(len(pts)) * 6.283).astype(np.float32))
    ob = bpy.data.objects.new(name, me); scn.collection.objects.link(ob)
    coll = bpy.data.collections.new(name + '_protos')
    for p in protos: coll.objects.link(p)
    gn = bpy.data.node_groups.new(name + '_gn', 'GeometryNodeTree')
    gn.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    gn.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    gi = gn.nodes.new('NodeGroupInput'); go = gn.nodes.new('NodeGroupOutput')
    m2p = gn.nodes.new('GeometryNodeMeshToPoints')
    iop = gn.nodes.new('GeometryNodeInstanceOnPoints')
    ci = gn.nodes.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = coll
    ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    na_k = gn.nodes.new('GeometryNodeInputNamedAttribute'); na_k.data_type = 'INT'; na_k.inputs['Name'].default_value = 'kind'
    na_s = gn.nodes.new('GeometryNodeInputNamedAttribute'); na_s.data_type = 'FLOAT_VECTOR'; na_s.inputs['Name'].default_value = 'sc'
    na_r = gn.nodes.new('GeometryNodeInputNamedAttribute'); na_r.data_type = 'FLOAT'; na_r.inputs['Name'].default_value = 'rz'
    cxyz = gn.nodes.new('ShaderNodeCombineXYZ')
    L = gn.links.new
    L(gi.outputs[0], m2p.inputs['Mesh']); L(m2p.outputs['Points'], iop.inputs['Points'])
    L(ci.outputs['Instances'], iop.inputs['Instance'])
    iop.inputs['Pick Instance'].default_value = True
    L(na_k.outputs['Attribute'], iop.inputs['Instance Index'])
    L(na_s.outputs['Attribute'], iop.inputs['Scale'])
    L(na_r.outputs['Attribute'], cxyz.inputs['Z']); L(cxyz.outputs['Vector'], iop.inputs['Rotation'])
    L(iop.outputs['Instances'], go.inputs[0])
    mod = ob.modifiers.new('scatter', 'NODES'); mod.node_group = gn
    # material reading the per-point colour
    m = bpy.data.materials.new(name + '_mat'); m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = rough
    at = m.node_tree.nodes.new('ShaderNodeAttribute'); at.attribute_type = 'INSTANCER'; at.attribute_name = 'col'
    m.node_tree.links.new(at.outputs['Color'], p.inputs['Base Color'])
    for pr in protos:
        if not pr.data.materials: pr.data.materials.append(m)
    return ob

hidden = bpy.data.collections.new('protos_hidden'); scn.collection.children.link(hidden)
hidden.hide_render = True; hidden.hide_viewport = True

def proto_tree(kind):
    bm = bmesh.new()
    if kind == 0:   # broadleaf: lumpy crown and trunk
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        for v in bm.verts:
            n = 1 + 0.18 * math.sin(v.co.x * 5.1) * math.cos(v.co.y * 4.3 + v.co.z * 3.7)
            v.co.x *= n; v.co.y *= n; v.co.z = v.co.z * 0.8 * n + 1.25
    else:           # conifer: stacked cones
        for i, (r, z) in enumerate([(0.9, 0.3), (0.7, 1.0), (0.45, 1.6)]):
            bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=r, radius2=0.0, depth=1.2, matrix=__import__('mathutils').Matrix.Translation((0, 0, z + 0.6)))
    me = bpy.data.meshes.new(f'tree{kind}'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = kind == 0
    ob = bpy.data.objects.new(f'tree{kind}', me); hidden.objects.link(ob)
    return ob

def proto_building(kind):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co.z += 0.5
    me = bpy.data.meshes.new(f'bld{kind}'); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(f'bld{kind}', me); hidden.objects.link(ob)
    return ob

sc = np.load(f'{D}/scatter.npz')
def clear_of_models(p):
    keep = np.ones(len(p), bool)
    for m in S['models'] + S.get('context_models', []):
        dx = p[:, 0] - m['x']; dy = p[:, 1] - m['y']; mu = m.get('u', U)
        if m['kind'] in ('rail', 'road', 'metro', 'tunnel'):
            ca, sa = math.cos(m['rot']), math.sin(m['rot'])
            along = dx * ca + dy * sa; across = -dx * sa + dy * ca
            keep &= ~((np.abs(along) < 0.75 * mu) & (np.abs(across) < 0.06 * mu))
        else:
            keep &= np.hypot(dx, dy) > 0.62 * mu
    for c in S.get('cities', []):
        keep &= np.hypot(p[:, 0] - c['x'], p[:, 1] - c['y']) > c['r'] * 0.9
    # keep mapped roads and railways visible: clear a narrow corridor of trees along them
    lines = S.get('context_lines', [])
    if lines and len(p):
        from scipy.spatial import cKDTree
        pts_ = []
        for ln in lines:
            xy = np.asarray(ln['xy'], float)
            seg = np.hypot(*np.diff(xy, axis=0).T); L = np.r_[0, np.cumsum(seg)]
            t = np.linspace(0, L[-1], max(2, int(L[-1] / (FR * 0.001)) + 1))
            pts_.append(np.c_[np.interp(t, L, xy[:, 0]), np.interp(t, L, xy[:, 1])])
        d, _ = cKDTree(np.vstack(pts_)).query(p[:, :2])
        keep &= d > S['tree_r'] * 1.3 + FR * 0.001
    return keep
tk = clear_of_models(sc['trees']) if len(sc['trees']) else np.zeros(0, bool)
tp = sc['trees'][tk]
tree_col = sc['tree_col'][tk]; conifer = sc['conifer'][tk]
bk = clear_of_models(sc['buildings']) if len(sc['buildings']) else np.zeros(0, bool)

if len(tp):
    tz = zat(tp[:, 0], tp[:, 1])
    pts = np.c_[tp, tz - S['tree_r'] * 0.15]
    tc_ = lin(np.clip((tree_col * 0.45 + np.array([0.22, 0.33, 0.16]) * 0.55) * np.array([0.95, 1.05, 0.85]), 0, 1))
    tc_ = tc_ * (0.8 + 0.4 * rng.random((len(tp), 1)))
    r = S['tree_r'] * (0.7 + 0.6 * rng.random(len(tp)))
    scales = np.c_[r, r, r * (1.0 + 0.3 * rng.random(len(tp)))]
    kinds = conifer.astype(int)
    instancer('trees', pts, tc_, scales, kinds, [proto_tree(0), proto_tree(1)])
bp = sc['buildings'][bk]
bld_col = sc['bld_col'][bk]
if len(bp):
    bz = zat(bp[:, 0], bp[:, 1])
    pts = np.c_[bp, bz]
    base = np.clip(bld_col * 1.25 + 0.12, 0, 1)
    roof = np.array([[0.86, 0.84, 0.80], [0.74, 0.70, 0.66], [0.70, 0.46, 0.36], [0.92, 0.92, 0.9]])[rng.integers(0, 4, len(bp))]
    bc = lin(base * 0.4 + roof * 0.6)
    w = S['bld_r'] * (0.6 + 0.7 * rng.random(len(bp)))
    hgt_ = S['bld_r'] * (0.5 + 1.6 * rng.random(len(bp)) ** 2)
    instancer('buildings', pts, bc, np.c_[w, w * (0.6 + 0.6 * rng.random(len(bp))), hgt_], np.zeros(len(bp), int), [proto_building(0)], rough=0.6)

# ------------------------------------------------------------------ border: crisp light core over a dark edge
BW = FR * 0.0006
def border_curve(name, rings, radius, lift, mat_):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = radius; cu.bevel_resolution = 2; cu.use_fill_caps = True
    for ring in rings:
        r = np.asarray(ring)
        if len(r) < 3: continue
        z = zat(r[:, 0], r[:, 1])
        # ride the local high point so ridges never swallow the line
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            z = np.maximum(z, zat(r[:, 0] + dx * BW * 3, r[:, 1] + dy * BW * 3))
        sp = cu.splines.new('POLY'); sp.points.add(len(r) - 1)
        co = np.c_[r[:, 0], r[:, 1], z + lift, np.ones(len(r))]
        sp.points.foreach_set('co', co.astype(np.float32).ravel()); sp.use_cyclic_u = True
    ob = bpy.data.objects.new(name, cu); scn.collection.objects.link(ob)
    cu.materials.append(mat_)
    return ob
border_curve('border_dark', S['border'], BW * 2.3, BW * 1.0, M('border_dark', (0.02, 0.02, 0.02), 0.5))
border_curve('border_light', S['border'], BW, BW * 3.0, M('border_light', (1.0, 0.93, 0.78), 0.4, emit=1.6))

# ------------------------------------------------------------------ infrastructure models
def box(name, size, loc, mat_, parent, rot=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.active_object; ob.name = name
    ob.scale = size; ob.location = loc; ob.rotation_euler = (0, 0, rot)
    ob.data.materials.append(mat_); ob.parent = parent
    return ob

def cyl(name, r, h, loc, mat_, parent, verts=24, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h)
    ob = bpy.context.active_object; ob.name = name; ob.location = loc; ob.rotation_euler = rot
    ob.data.materials.append(mat_); ob.parent = parent
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def sphere(name, r, loc, mat_, parent, sz=1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=24, ring_count=12)
    ob = bpy.context.active_object; ob.name = name; ob.location = loc; ob.scale = (1, 1, sz)
    ob.data.materials.append(mat_); ob.parent = parent
    for p in ob.data.polygons: p.use_smooth = True
    return ob

CONC = M('concrete', (0.62, 0.61, 0.57), 0.8)
ASPH = M('asphalt', (0.07, 0.07, 0.075), 0.85)
WHITE = M('white', (0.9, 0.9, 0.88), 0.45)
GLASS = M('glass', (0.35, 0.45, 0.52), 0.12, 0.6)
STEEL = M('steel', (0.55, 0.57, 0.6), 0.35, 0.8)
RED = M('red', (0.6, 0.08, 0.05), 0.5)
BLUE = M('blue', (0.06, 0.2, 0.45), 0.5)
YEL = M('yellow', (0.85, 0.62, 0.08), 0.5)
HULL = M('hull', (0.12, 0.13, 0.16), 0.5)
BALL = M('ballast', (0.36, 0.33, 0.30), 0.9)
CONT = [M(f'cont{i}', c, 0.6) for i, c in enumerate([(0.55, 0.1, 0.06), (0.08, 0.25, 0.5), (0.1, 0.4, 0.2), (0.75, 0.5, 0.1), (0.5, 0.5, 0.5)])]

def anchor(name, x, y, rot, z):
    e = bpy.data.objects.new(name, None); scn.collection.objects.link(e)
    e.location = (x, y, z); e.rotation_euler = (0, 0, rot)
    return e

def ground_z(x, y, rot, hw, hh):
    ca, sa = math.cos(rot), math.sin(rot)
    a = np.linspace(-hw, hw, 7); b = np.linspace(-hh, hh, 5)
    A, B = np.meshgrid(a, b)
    return zat(x + A * ca - B * sa, y + A * sa + B * ca)

def pad(par, hw, hh, zbase, ztop, mat_=CONC):
    # plinth reaching down into the terrain so the model sits on level ground without floating
    box('pad', (2 * hw, 2 * hh, ztop - zbase), (0, 0, (zbase + ztop) / 2 - par.location.z), mat_, par)

def train(par, x0, length, y, h, n=5, car=None):
    car = car or length / (n * 1.08)
    for i in range(n):
        box('car', (car, h * 0.9, h), (x0 + i * car * 1.08, y, h / 2), WHITE if i else RED, par)
        box('stripe', (car * 1.001, h * 0.92, h * 0.18), (x0 + i * car * 1.08, y, h * 0.55), BLUE, par)

def draped_strip(name, x, y, rot, length, width, lift, mat_, n=60, viaduct=False):
    t = np.linspace(-length / 2, length / 2, n)
    cx = x + t * math.cos(rot); cy = y + t * math.sin(rot)
    nx, ny = -math.sin(rot) * width / 2, math.cos(rot) * width / 2
    z = np.maximum(zat(cx, cy), zat(cx + nx, cy + ny))
    z = np.maximum(z, zat(cx - nx, cy - ny))
    from scipy.ndimage import uniform_filter1d
    if viaduct:
        # a rail deck keeps an even grade, bridging dips on piers instead of following every valley
        from scipy.ndimage import maximum_filter1d
        z = uniform_filter1d(maximum_filter1d(z, 9), 9)
    z = uniform_filter1d(z, 5) + lift
    verts = []
    for i in range(n):
        verts += [(cx[i] + nx, cy[i] + ny, z[i]), (cx[i] - nx, cy[i] - ny, z[i]),
                  (cx[i] + nx, cy[i] + ny, z[i] - lift * 3), (cx[i] - nx, cy[i] - ny, z[i] - lift * 3)]
    faces = []
    for i in range(n - 1):
        a = 4 * i; b = 4 * (i + 1)
        faces += [(a, a + 1, b + 1, b), (a, b, b + 2, a + 2), (a + 1, a + 3, b + 3, b + 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    ob = bpy.data.objects.new(name, me); scn.collection.objects.link(ob); me.materials.append(mat_)
    return ob, cx, cy, z


CRANE = M('crane', (0.95, 0.68, 0.05), 0.45)
TANKW = M('tankwhite', (0.88, 0.88, 0.86), 0.35, 0.3)
ROOF = M('roof', (0.78, 0.8, 0.82), 0.3, 0.6)

def plane(par, loc, ang, s):
    # a twin-engine airliner: fuselage, swept wings, tailplane and fin
    p = anchor('plane', 0, 0, 0, 0); p.parent = par; p.location = loc; p.rotation_euler = (0, 0, ang)
    cyl('fus', 0.07 * s, 1.0 * s, (0, 0, 0.07 * s), WHITE, p, 12, (0, math.pi / 2, 0))
    sphere('nose', 0.07 * s, (0.5 * s, 0, 0.07 * s), WHITE, p, 1.0)
    for sg in (-1, 1):
        box('wing', (0.22 * s, 0.5 * s, 0.015 * s), (0.02 * s, sg * 0.27 * s, 0.05 * s), WHITE, p, sg * 0.45)
        cyl('eng', 0.035 * s, 0.12 * s, (0.1 * s, sg * 0.2 * s, 0.02 * s), STEEL, p, 10, (0, math.pi / 2, 0))
        box('stab', (0.1 * s, 0.18 * s, 0.01 * s), (-0.44 * s, sg * 0.1 * s, 0.09 * s), WHITE, p, sg * 0.5)
    box('fin', (0.16 * s, 0.012 * s, 0.17 * s), (-0.43 * s, 0, 0.18 * s), BLUE, p)
    return p

def train_on(cx, cy, z, j0, ncar, car, w, h, livery=(RED, WHITE, BLUE)):
    # cars follow the line's own direction; the lead car has a sloped nose
    n = len(cx)
    step_len = np.hypot(np.diff(cx), np.diff(cy)).mean() if n > 1 else car
    di = max(1, int(round(car * 1.3 / max(step_len, 1e-9))))  # visible gaps between cars
    for i in range(ncar):
        j = int(np.clip(j0 - i * di, 1, n - 2))
        ang = math.atan2(cy[j + 1] - cy[j - 1], cx[j + 1] - cx[j - 1])
        col = livery[0] if i == 0 else livery[1]
        box('car', (car, w, h), (cx[j], cy[j], z[j] + h / 2), col, None, ang)
        box('band', (car * 1.002, w * 1.02, h * 0.18), (cx[j], cy[j], z[j] + h * 0.55), livery[2], None, ang)
        box('win', (car * 0.9, w * 1.03, h * 0.12), (cx[j], cy[j], z[j] + h * 0.78), GLASS, None, ang)

def build(m):
    k = m['kind']; x, y, rot = m['x'], m['y'], m['rot']
    u = m.get('u', U)
    if k == 'airport':
        g = ground_z(x, y, rot, 0.55 * u, 0.3 * u)
        zt = float(g.max()) + u * 0.006; par = anchor(m['id'], x, y, rot, zt)
        pad(par, 0.56 * u, 0.3 * u, float(g.min()) - u * 0.05, 0, M('grass_apron', (0.36, 0.42, 0.24), 0.9))
        for ry in (-0.2, -0.1):
            box('runway', (1.06 * u, 0.06 * u, 0.004 * u), (0, ry * u, 0.002 * u), ASPH, par)
            for i in range(13):
                box('cl', (0.035 * u, 0.005 * u, 0.0042 * u), ((-0.45 + i * 0.075) * u, ry * u, 0.0022 * u), WHITE, par)
            for sgn in (-1, 1):
                for j in range(4):
                    box('thr', (0.05 * u, 0.006 * u, 0.0042 * u), (sgn * 0.5 * u, (ry - 0.021 + j * 0.014) * u, 0.0022 * u), WHITE, par)
        box('taxi', (0.95 * u, 0.022 * u, 0.004 * u), (0, -0.04 * u, 0.002 * u), ASPH, par)
        box('apron', (0.7 * u, 0.15 * u, 0.004 * u), (0.03 * u, 0.06 * u, 0.002 * u), CONC, par)
        # long terminal with a curved roof and glass front
        box('terminal', (0.5 * u, 0.07 * u, 0.03 * u), (0.03 * u, 0.2 * u, 0.015 * u), WHITE, par)
        box('terminal_glass', (0.501 * u, 0.072 * u, 0.014 * u), (0.03 * u, 0.2 * u, 0.02 * u), GLASS, par)
        cyl('roof', 0.045 * u, 0.52 * u, (0.03 * u, 0.2 * u, 0.03 * u), ROOF, par, 24, (0, math.pi / 2, 0))
        for i in range(5):
            box('pier', (0.02 * u, 0.06 * u, 0.012 * u), ((-0.17 + i * 0.1) * u, 0.14 * u, 0.006 * u), WHITE, par)
        cyl('tower', 0.012 * u, 0.16 * u, (-0.33 * u, 0.2 * u, 0.08 * u), WHITE, par, 12)
        cyl('cab', 0.026 * u, 0.025 * u, (-0.33 * u, 0.2 * u, 0.17 * u), GLASS, par, 12)
        for i in range(5):
            plane(par, ((-0.17 + i * 0.1) * u, 0.08 * u, 0.003 * u), -math.pi / 2, 0.075 * u)
        plane(par, (0.3 * u, -0.1 * u, 0.003 * u), 0.0, 0.075 * u)
        for i in range(4):
            box('hangar', (0.07 * u, 0.06 * u, 0.03 * u), ((0.3 + (i % 2) * 0.08) * u, (0.17 - (i // 2) * 0.07) * u, 0.015 * u), STEEL, par)
    elif k == 'port':
        sea = m.get('sea', rot); r = sea - math.pi / 2   # local +y points to sea
        g = ground_z(x, y, r, 0.36 * u, 0.12 * u)
        zt = max(float(np.median(g)), LIP) + u * 0.004; par = anchor(m['id'], x, y, r, zt)
        pad(par, 0.38 * u, 0.13 * u, -zt - LIP, 0)
        box('quay_edge', (0.76 * u, 0.012 * u, 0.008 * u), (0, 0.125 * u, 0.0), M('quayedge', (0.3, 0.3, 0.3), 0.8), par)
        rr = np.random.default_rng(7)
        for i in range(11):
            for j in range(5):
                hgt = 1 + int(rr.integers(0, 4))
                box('stack', (0.055 * u, 0.018 * u, 0.009 * u * hgt), ((-0.33 + i * 0.058) * u, (-0.1 + j * 0.024) * u, 0.0045 * u * hgt), CONT[int(rr.integers(0, 5))], par)
        for i in range(3):
            cyl('tank', 0.035 * u, 0.04 * u, ((0.22 + i * 0.075) * u, -0.08 * u, 0.02 * u), TANKW, par)
        box('shed', (0.12 * u, 0.05 * u, 0.03 * u), (0.29 * u, 0.0, 0.015 * u), WHITE, par)
        # ship-to-shore gantry cranes: four legs, a portal beam and a boom reaching over the water
        for i in range(4):
            cx_ = (-0.27 + i * 0.13) * u
            for lx in (-0.025, 0.025):
                for ly in (0.06, 0.115):
                    box('leg', (0.007 * u, 0.007 * u, 0.12 * u), (cx_ + lx * u, ly * u, 0.06 * u), CRANE, par)
            box('portal', (0.06 * u, 0.065 * u, 0.012 * u), (cx_, 0.0875 * u, 0.12 * u), CRANE, par)
            box('boom', (0.014 * u, 0.3 * u, 0.01 * u), (cx_, 0.19 * u, 0.13 * u), CRANE, par)
            box('machy', (0.04 * u, 0.04 * u, 0.025 * u), (cx_, 0.06 * u, 0.135 * u), WHITE, par)
            box('aframe', (0.008 * u, 0.008 * u, 0.06 * u), (cx_, 0.07 * u, 0.16 * u), CRANE, par)
        if m.get('ship_on_water') and m.get('ship'):
            sx, sy = m['ship']
            sp = anchor('ship', sx, sy, r, 0.004 * u)
            box('hull', (0.56 * u, 0.08 * u, 0.035 * u), (0, 0, 0.0), HULL, sp)
            bow = box('bow', (0.06 * u, 0.0566 * u, 0.035 * u), (0.28 * u, 0, 0.0), HULL, sp, math.pi / 4)
            box('boot', (0.56 * u, 0.081 * u, 0.008 * u), (0, 0, -0.012 * u), RED, sp)
            for i in range(11):
                for lvl in range(2):
                    box('cbox', (0.038 * u, 0.07 * u, 0.014 * u), ((-0.22 + i * 0.04) * u, 0, (0.024 + lvl * 0.014) * u), CONT[(i + lvl * 2) % 5], sp)
            box('bridge', (0.04 * u, 0.08 * u, 0.07 * u), (-0.25 * u, 0, 0.05 * u), WHITE, sp)
            box('funnel', (0.02 * u, 0.03 * u, 0.03 * u), (-0.27 * u, 0, 0.09 * u), RED, sp)
    elif k in ('rail', 'metro', 'road', 'tunnel'):
        L = (1.0 if k in ('rail', 'road') else 0.6) * u
        if k == 'tunnel': L = 0.5 * u
        L *= m.get('len_frac', 1.0)
        wd = 0.07 * u if k != 'road' else 0.08 * u
        lift = 0.006 * u if k != 'metro' else 0.05 * u
        ob, cx, cy, z = draped_strip(m['id'] + '_bed', x, y, rot, L, wd, lift, ASPH if k == 'road' else BALL,
                                     viaduct=(k != 'road'))
        if k != 'road':
            gz = zat(cx, cy)
            for i in range(0, len(cx), 3):
                if z[i] - gz[i] > 0.012 * u:
                    box('vpier', (0.012 * u, wd * 0.6, z[i] - gz[i]), (cx[i], cy[i], (z[i] + gz[i]) / 2), CONC, None, rot)

        if k != 'road':
            for side in (-1, 1):
                draped = None
            for i in range(0, len(cx) - 1, 3):
                box('sleeper', (0.008 * u, wd * 0.8, 0.002 * u), (cx[i], cy[i], z[i] + 0.001 * u), M('sleeper', (0.25, 0.2, 0.16), 0.9), None, rot)
        if k == 'metro':
            for i in range(0, len(cx), 6):
                cyl('pier', 0.01 * u, lift, (cx[i], cy[i], z[i] - lift / 2), CONC, None, 10)
        if k == 'road':
            for i in range(0, len(cx) - 2, 4):
                box('dash', (0.03 * u, 0.004 * u, 0.001 * u), ((cx[i] + cx[i + 1]) / 2, (cy[i] + cy[i + 1]) / 2, z[i] + 0.0006 * u), WHITE, None, rot)
            for j, i in enumerate((12, 30, 46)):
                off = (0.014 * u) * (1 if j % 2 else -1)
                px_, py_ = cx[i] - math.sin(rot) * off, cy[i] + math.cos(rot) * off
                box('truck', (0.1 * u, 0.032 * u, 0.036 * u), (px_, py_, z[i] + 0.013 * u), [WHITE, RED, YEL][j], None, rot)
        else:
            if k == 'tunnel' and m.get('portal_xy'):
                # portal at the end of the section nearest the sourced portal location
                d0 = math.hypot(cx[0] - m['portal_xy'][0], cy[0] - m['portal_xy'][1])
                d1 = math.hypot(cx[-1] - m['portal_xy'][0], cy[-1] - m['portal_xy'][1])
                pj = 0 if d0 < d1 else len(cx) - 1
                ang = rot + (math.pi if pj == 0 else 0)
                box('portal', (0.07 * u, 0.16 * u, 0.1 * u), (cx[pj], cy[pj], z[pj] + 0.03 * u), CONC, None, ang)
                box('portal_mouth', (0.072 * u, 0.08 * u, 0.06 * u), (cx[pj], cy[pj], z[pj] + 0.03 * u), M('mouth', (0.02, 0.02, 0.02), 0.9), None, ang)
                mid = (len(cx) // 2) if pj == len(cx) - 1 else len(cx) // 2
            else:
                mid = len(cx) // 2
            n = int(np.clip(L / (0.1 * u * 1.3) * 0.6, 3, 6))
            train_on(cx, cy, z + 0.002 * u, min(len(cx) - 2, mid + int(n / 2 * 1.3 * (len(cx) / max(L / (0.1 * u), 1)))), n, 0.1 * u, 0.045 * u, 0.045 * u)
    elif k == 'dam':
        g = ground_z(x, y, rot, 0.2 * u, 0.05 * u); zt = float(g.min())
        par = anchor(m['id'], x, y, rot, zt)
        box('wall', (0.32 * u, 0.04 * u, (float(g.max()) - zt) + 0.06 * u), (0, 0, ((float(g.max()) - zt) + 0.06 * u) / 2 - 0.01 * u), CONC, par)
        box('power', (0.1 * u, 0.06 * u, 0.04 * u), (0, -0.07 * u, 0.0), WHITE, par)
        for i in range(3):
            box('spill', (0.03 * u, 0.12 * u, 0.006 * u), ((-0.06 + i * 0.06) * u, -0.06 * u, 0.02 * u), M('foam', (0.85, 0.9, 0.92), 0.3), par, 0)
    elif k in ('lng', 'refinery', 'nuclear', 'plant', 'datacenter', 'towers'):
        r = (m.get('sea', 0) - math.pi / 2) if 'sea' in m else rot
        g = ground_z(x, y, r, 0.3 * u, 0.2 * u)
        zt = float(np.median(g)) + 0.004 * u; par = anchor(m['id'], x, y, r, zt)
        pad(par, 0.3 * u, 0.2 * u, float(g.min()) - zt - 0.02 * u, 0, CONC if k != 'towers' else M('plaza', (0.55, 0.53, 0.5), 0.8))
        if k == 'lng':
            for i in range(4):
                cyl('tank', 0.045 * u, 0.05 * u, ((-0.2 + i * 0.1) * u, -0.1 * u, 0.025 * u), WHITE, par)
                sphere('roof', 0.045 * u, ((-0.2 + i * 0.1) * u, -0.1 * u, 0.05 * u), WHITE, par, 0.3)
            for i in range(3):
                box('train', (0.16 * u, 0.03 * u, 0.03 * u), (0.0, (0.0 + i * 0.045) * u, 0.015 * u), STEEL, par)
                cyl('column', 0.008 * u, 0.08 * u, (0.1 * u, (0.0 + i * 0.045) * u, 0.04 * u), STEEL, par, 10)
            cyl('flare', 0.004 * u, 0.16 * u, (0.22 * u, -0.15 * u, 0.08 * u), STEEL, par, 8)
            if 'sea' in m:
                box('jetty', (0.015 * u, 0.3 * u, 0.006 * u), (0.2 * u, 0.32 * u, -zt + 0.004 * u), CONC, par)
                sp = anchor('carrier', 0, 0, 0, 0); sp.parent = par; sp.location = (0.12 * u, 0.42 * u, -zt + 0.004 * u)
                box('hull2', (0.07 * u, 0.32 * u, 0.025 * u), (0, 0, 0), HULL, sp)
                for i in range(4):
                    sphere('dome', 0.028 * u, (0, (-0.1 + i * 0.065) * u, 0.015 * u), WHITE, sp, 0.6)
        elif k == 'refinery':
            for i in range(10):
                cyl('tank', 0.03 * u, 0.025 * u, ((-0.24 + (i % 5) * 0.07) * u, (-0.12 + (i // 5) * 0.08) * u, 0.0125 * u), WHITE, par)
            for i in range(5):
                cyl('column', 0.008 * u, 0.1 * u, ((0.1 + i * 0.03) * u, 0.05 * u, 0.05 * u), STEEL, par, 10)
            box('unit', (0.14 * u, 0.08 * u, 0.03 * u), (0.15 * u, -0.06 * u, 0.015 * u), STEEL, par)
            cyl('stack', 0.006 * u, 0.15 * u, (0.25 * u, 0.12 * u, 0.075 * u), RED, par, 10)
        elif k == 'nuclear':
            for i in range(2):
                cyl('reactor', 0.045 * u, 0.06 * u, ((-0.08 + i * 0.12) * u, 0.02 * u, 0.03 * u), M('reactor', (0.8, 0.8, 0.78), 0.5), par)
                sphere('dome', 0.045 * u, ((-0.08 + i * 0.12) * u, 0.02 * u, 0.06 * u), M('reactor', (0.8, 0.8, 0.78), 0.5), par, 0.8)
            box('turbine', (0.26 * u, 0.06 * u, 0.04 * u), (0.0, -0.09 * u, 0.02 * u), M('turbinehall', (0.55, 0.6, 0.62), 0.5), par)
        elif k == 'plant':
            box('hall', (0.2 * u, 0.1 * u, 0.05 * u), (0, 0, 0.025 * u), WHITE, par)
            cyl('stack', 0.01 * u, 0.15 * u, (0.15 * u, 0.05 * u, 0.075 * u), RED, par, 10)
        elif k == 'datacenter':
            for i in range(4):
                for j in range(2):
                    box('hall', (0.11 * u, 0.12 * u, 0.025 * u), ((-0.18 + i * 0.12) * u, (-0.07 + j * 0.14) * u, 0.0125 * u), WHITE, par)
                    for q in range(3):
                        box('unit', (0.015 * u, 0.1 * u, 0.006 * u), ((-0.21 + i * 0.12 + q * 0.03) * u, (-0.07 + j * 0.14) * u, 0.028 * u), STEEL, par)
            box('sub', (0.08 * u, 0.06 * u, 0.012 * u), (0.26 * u, 0.12 * u, 0.006 * u), STEEL, par)
        elif k == 'towers':
            rr = np.random.default_rng(abs(hash(m['id'])) % 1000)
            for i in range(18):
                px, py = rr.uniform(-0.24, 0.24) * u, rr.uniform(-0.15, 0.15) * u
                h = rr.uniform(0.04, 0.2) * u; w = rr.uniform(0.025, 0.045) * u
                box('tower', (w, w, h), (px, py, h / 2), GLASS if i % 3 else WHITE, par)
    elif k == 'bridge':
        r = m.get('sea', rot)
        g = ground_z(x, y, r, 0.3 * u, 0.02 * u); zt = float(g.max()) + 0.03 * u
        par = anchor(m['id'], x, y, r, zt)
        box('deck', (0.6 * u, 0.03 * u, 0.006 * u), (0, 0, 0), WHITE, par)
        for sx in (-0.15, 0.15):
            box('pylon', (0.01 * u, 0.04 * u, 0.12 * u), (sx * u, 0, 0.03 * u), WHITE, par)

# half-sizes (in model units) of each model's footprint, as prep.py uses them for the land check
FOOT = {'airport': (0.55, 0.32), 'datacenter': (0.3, 0.2), 'towers': (0.3, 0.3), 'refinery': (0.35, 0.25),
        'nuclear': (0.3, 0.2), 'lng': (0.35, 0.25), 'plant': (0.3, 0.2), 'rail': (0.5, 0.06),
        'metro': (0.3, 0.06), 'road': (0.5, 0.06), 'tunnel': (0.25, 0.06), 'dam': (0.25, 0.1),
        'port': (0.35, 0.3), 'bridge': (0.32, 0.06)}
HL_DARK = M('highlight_dark', (0.03, 0.02, 0.01), 0.5)
HL = M('highlight', (1.0, 0.55, 0.06), 0.4, emit=2.2)

def highlight(m):
    # an amber ring around each project model so it stands out from the landscape
    hw, hh = FOOT.get(m['kind'], (0.35, 0.3))
    if m['kind'] in ('rail', 'metro', 'road', 'tunnel'):
        hw *= m.get('len_frac', 1.0)
    uu = m.get('u', U); hw = (hw + 0.1) * uu; hh = (hh + 0.1) * uu
    t = np.linspace(0, 2 * math.pi, 160, endpoint=False)
    c, s_ = np.cos(t), np.sin(t)
    p = 0.35  # superellipse exponent: a rounded rectangle
    ex = hw * np.sign(c) * np.abs(c) ** p; ey = hh * np.sign(s_) * np.abs(s_) ** p
    ca, sa = math.cos(m['rot']), math.sin(m['rot'])
    rx = m['x'] + ex * ca - ey * sa; ry = m['y'] + ex * sa + ey * ca
    ring = np.c_[rx, ry]
    w = BW * 0.85
    border_curve('hl_dark_' + m['id'], [ring], w * 2.0, w * 1.0, HL_DARK)
    border_curve('hl_' + m['id'], [ring], w, w * 2.6, HL)

# ------------------------------------------------------------------ mapped roads and railways (Natural Earth)
def draped_polyline(name, xy, width, lift, mat_):
    xy = np.asarray(xy, float)
    seg = np.hypot(*np.diff(xy, axis=0).T); L = np.r_[0, np.cumsum(seg)]
    if L[-1] <= 0: return None
    step = max(FR * 0.002, 1e-6)
    t = np.linspace(0, L[-1], max(2, int(L[-1] / step) + 1))
    cx = np.interp(t, L, xy[:, 0]); cy = np.interp(t, L, xy[:, 1])
    tx = np.gradient(cx); ty = np.gradient(cy); n = np.hypot(tx, ty) + 1e-12
    nx, ny = -ty / n * width / 2, tx / n * width / 2
    z = np.maximum.reduce([zat(cx, cy), zat(cx + nx, cy + ny), zat(cx - nx, cy - ny)])
    from scipy.ndimage import uniform_filter1d
    z = uniform_filter1d(z, 3) + lift
    k = len(cx)
    V = np.empty((k * 2, 3)); V[0::2] = np.c_[cx + nx, cy + ny, z]; V[1::2] = np.c_[cx - nx, cy - ny, z]
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(k - 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F); me.update()
    ob = bpy.data.objects.new(name, me); scn.collection.objects.link(ob); me.materials.append(mat_)
    return ob

ROAD = M('ctx_road', (0.86, 0.82, 0.70), 0.7)
RAIL = M('ctx_rail', (0.30, 0.12, 0.08), 0.6)

def dense(xy, step):
    xy = np.asarray(xy, float)
    seg = np.hypot(*np.diff(xy, axis=0).T); L = np.r_[0, np.cumsum(seg)]
    t = np.linspace(0, L[-1], max(3, int(L[-1] / step) + 1))
    return np.interp(t, L, xy[:, 0]), np.interp(t, L, xy[:, 1]), L[-1]

lines_ = S.get('context_lines', [])
for i, ln in enumerate(lines_):
    if ln['kind'] == 'road':
        draped_polyline(f'road{i}', ln['xy'], FR * 0.0024, FR * 0.0004, ROAD)
    else:
        draped_polyline(f'rail{i}', ln['xy'], FR * 0.0030, FR * 0.0005, RAIL)
        draped_polyline(f'railtop{i}', ln['xy'], FR * 0.0010, FR * 0.0007, STEEL)
if not INSET:
    # trains on the longest mapped railways and lorries on the longest highways, at the same exaggerated scale as the models
    for kind_, count, car, w, h, ncar in (('rail', 3, FR * 0.007, FR * 0.0026, FR * 0.0026, 6),
                                          ('road', 3, FR * 0.008, FR * 0.003, FR * 0.0034, 1)):
        cand = []
        for ln in lines_:
            if ln['kind'] != kind_: continue
            cx_, cy_, Ltot = dense(ln['xy'], FR * 0.0015)
            cand.append((Ltot, cx_, cy_))
        cand.sort(key=lambda c: -c[0])
        for Ltot, cx_, cy_ in cand[:count]:
            if Ltot < car * ncar * 1.5: continue
            z_ = zat(cx_, cy_) + FR * 0.0007
            if kind_ == 'rail':
                train_on(cx_, cy_, z_, int(len(cx_) * 0.6), ncar, car, w, h)
            else:
                for q, f_ in enumerate((0.3, 0.55, 0.8)):
                    j = int(len(cx_) * f_)
                    train_on(cx_, cy_, z_, j, 1, car * 0.8, w * 0.8, h * 0.8, livery=([WHITE, RED, YEL][q], [WHITE, RED, YEL][q], STEEL))

# ---------------------------------------------------------------- the largest cities as miniature skylines
CITY_MATS = [GLASS, WHITE, M('stone', (0.72, 0.68, 0.6), 0.7), M('glass2', (0.25, 0.35, 0.42), 0.1, 0.7)]
for ci, c in enumerate(S.get('cities', []) if not INSET else []):
    rr = np.random.default_rng(1000 + ci)
    n = int(40 + 80 * c['r'] / (0.04 * FR))
    hmax = FR * 0.035 * (c['r'] / (0.04 * FR)) ** 0.8
    for i in range(n):
        d = abs(rr.normal(0, 0.42)) * c['r']; th = rr.uniform(0, 2 * math.pi)
        px, py = c['x'] + d * math.cos(th), c['y'] + d * math.sin(th)
        gz = float(zat(px, py))
        if gz <= LIP * 0.2: continue   # no towers in the water
        near = 1 - min(d / c['r'], 1)
        hh = hmax * (0.12 + 0.88 * near ** 1.6) * rr.uniform(0.45, 1.0)
        ww = FR * rr.uniform(0.0028, 0.0055)
        box('city', (ww, ww * rr.uniform(0.8, 1.3), hh), (px, py, gz + hh / 2 - FR * 0.0003), CITY_MATS[int(rr.integers(0, 4))], None, rr.uniform(0, 0.4))

for m in S['models']:
    build(m)
    if not INSET:
        highlight(m)
for m in S.get('context_models', []):
    if not INSET:
        build(m)

# ------------------------------------------------------------------ camera, light, render
cam = bpy.data.cameras.new('cam'); cam.sensor_fit = 'HORIZONTAL'; cam.angle = S['hfov']
cam.clip_start = S['dist'] * 0.02; cam.clip_end = S['dist'] * 6
co = bpy.data.objects.new('cam', cam); scn.collection.objects.link(co); scn.camera = co
co.location = S['cam']; co.rotation_euler = (math.radians(90 - S['elev_deg']), 0, 0)
if INSET:
    m = next(m for m in S['models'] if m['id'] == INSET)
    el = math.radians(42)
    d = 1.15 * m.get('u', U) / math.tan(S['hfov'] / 2)
    tz = float(zat(m['x'], m['y']))
    co.location = (m['x'], m['y'] - d * math.cos(el), tz + d * math.sin(el))
    co.rotation_euler = (math.radians(90 - 42), 0, 0)
    cam.clip_start = d * 0.02; cam.clip_end = d * 8
    S['w'], S['h'] = 640, 400
# mild depth of field, like a macro photograph of a tabletop model
cam.dof.use_dof = False; cam.dof.focus_distance = S['dist']
cam.dof.aperture_fstop = 0.5 * S['dist'] / 1000.0 * 1.0 / 2.2
cam.dof.aperture_fstop = max(cam.dof.aperture_fstop, 0.01)

sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 5.0; sun.angle = math.radians(3.0)
sun.color = (1.0, 0.93, 0.82)
so = bpy.data.objects.new('sun', sun); scn.collection.objects.link(so)
# from the north-west, low in the sky, so ranges cast readable shadows toward the viewer's right
so.rotation_euler = Euler((math.radians(90 - 33), 0, math.radians(-140)), 'XYZ')

world = bpy.data.worlds.new('w'); scn.world = world; world.use_nodes = True
bg = world.node_tree.nodes['Background']
sky = world.node_tree.nodes.new('ShaderNodeTexSky')
try:
    sky.sky_type = 'MULTIPLE_SCATTERING'
except Exception:
    pass
sky.sun_elevation = math.radians(33); sky.sun_rotation = math.radians(-140 + 180 + 90)
sky.sun_disc = False
world.node_tree.links.new(sky.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 0.16

scn.render.engine = 'CYCLES'
scn.cycles.device = 'CPU'
scn.cycles.samples = SAMPLES
scn.cycles.use_denoising = True
scn.cycles.max_bounces = 4; scn.cycles.diffuse_bounces = 2; scn.cycles.glossy_bounces = 2
scn.cycles.transmission_bounces = 2; scn.cycles.volume_bounces = 0
scn.render.resolution_x = S['w']; scn.render.resolution_y = S['h']; scn.render.resolution_percentage = 100
scn.render.film_transparent = False
try:
    scn.view_settings.view_transform = 'AgX'
    scn.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
scn.view_settings.exposure = 0.45
scn.render.image_settings.file_format = 'PNG'
scn.render.filepath = OUT
scn.render.threads_mode = 'AUTO'
bpy.ops.render.render(write_still=True)
print('rendered', OUT)
