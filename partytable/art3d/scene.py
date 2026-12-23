"""Builds the swamp and the croc in Blender. pose() sets the jaw, eyes and teeth; render() writes a picture."""
import bpy, math, os, sys, time, random
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes
from shapes import HINGE, WIDE

UNIT_W, UNIT_H = 1350, 2300      # The plate, in the game's 1000 by 1000 units, centred on the same point.
OPEN = 50
LOW_Z, TOP_Z = .50, .66
LOW, TOP = 10, 6               # Teeth to press in each row.
N_TEETH = LOW + TOP
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
col = S.collection

def srgb(h, a=1.0):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (a,)

class Mat:
    def __init__(s, name, color='#ffffff', rough=.4, coat=0., sss=0., sss_r=(1, .3, .1), emit=None, power=0., metal=0., coat_rough=.08):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True
        s.t = s.m.node_tree; s.n = s.t.nodes; s.b = s.n['Principled BSDF']
        i = s.b.inputs
        i['Base Color'].default_value = srgb(color); i['Roughness'].default_value = rough
        i['Coat Weight'].default_value = coat; i['Coat Roughness'].default_value = coat_rough; i['Metallic'].default_value = metal
        i['Subsurface Weight'].default_value = sss; i['Subsurface Radius'].default_value = sss_r; i['Subsurface Scale'].default_value = .12
        if emit: i['Emission Color'].default_value = srgb(emit); i['Emission Strength'].default_value = power
    def add(s, kind, **kw):
        n = s.n.new(kind)
        for k, v in kw.items():
            if k.startswith('i_'): n.inputs[k[2:].replace('_', ' ')].default_value = v
            else: setattr(n, k, v)
        return n
    def link(s, a, b): s.t.links.new(a, b)
    def math(s, op, a, b=None, c=None):
        n = s.n.new('ShaderNodeMath'); n.operation = op
        for k, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[k].default_value = v
            else: s.link(v, n.inputs[k])
        return n.outputs[0]
    def ramp(s, fac, stops, smooth=True):
        n = s.n.new('ShaderNodeValToRGB'); e = n.color_ramp.elements
        if smooth: n.color_ramp.interpolation = 'EASE'
        while len(e) < len(stops): e.new(.5)
        for k, (p, c) in enumerate(stops): e[k].position = p; e[k].color = srgb(c)
        s.link(fac, n.inputs[0]); return n.outputs[0]
    def mix(s, fac, a, b, mode='MIX'):
        n = s.n.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode
        for sock, v in ((n.inputs[0], fac), (n.inputs[6], a), (n.inputs[7], b)):
            if isinstance(v, str): sock.default_value = srgb(v)
            elif isinstance(v, (int, float)): sock.default_value = v
            else: s.link(v, sock)
        return n.outputs[2]
    def xyz(s, kind='Object'):
        n = s.add('ShaderNodeSeparateXYZ'); tc = s.add('ShaderNodeTexCoord'); s.link(tc.outputs[kind], n.inputs[0]); return n.outputs, tc.outputs[kind]
    def bump(s, height, strength, dist=.02):
        n = s.add('ShaderNodeBump'); n.inputs['Strength'].default_value = strength; n.inputs['Distance'].default_value = dist
        s.link(height, n.inputs['Height']); s.link(n.outputs[0], s.b.inputs['Normal'])
    def color(s, c): s.link(c, s.b.inputs['Base Color'])

def obj(name, v, f, mat, parent=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], [tuple(p) for p in f]); me.update()
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    if mat: me.materials.append(mat.m)
    if parent: o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o
def fast(name, mat, parent=None):
    v, f = shapes.mesh(name)
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    if np.einsum('ij,ij->i', a, np.cross(b, c)).sum() < 0: f = f[:, ::-1]
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel())
    me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.astype(np.int32).ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype=np.int32))
    me.update(calc_edges=True); me.validate(); me.shade_smooth(); me.materials.append(mat.m)
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = 6
    if parent: o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o
def lathe(profile, n=40, squash=1.):
    v, f = [], []
    for r, z in profile: v += [(r * math.cos(a), r * math.sin(a) * squash, z) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    for k in range(len(profile) - 1):
        for i in range(n): f.append((k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i))
    return v, f
def empty(name, at):
    o = bpy.data.objects.new(name, None); o.location = at; col.objects.link(o); bpy.context.view_layer.update(); return o

# ---------- skins
def skin(name, belly):
    m = Mat(name, rough=.36, coat=.55, sss=.18, sss_r=(.25, 1, .1), coat_rough=.12)
    (x, y, z), co = m.xyz()
    base = m.ramp(m.math('MULTIPLY_ADD', z, .5, 0.0), [(0, '#2fae6e'), (.35, '#4cc878'), (.75, '#86de86'), (1, '#b4f09a')])
    noise = m.add('ShaderNodeTexNoise', i_Scale=2.4, i_Detail=2.); m.link(co, noise.inputs['Vector'])
    base = m.mix(m.math('MULTIPLY', noise.outputs[0], .35), base, '#2fa56c')
    vor = m.add('ShaderNodeTexVoronoi', feature='SMOOTH_F1', i_Scale=6.5, i_Smoothness=.35); m.link(co, vor.inputs['Vector'])
    spot = m.ramp(vor.outputs['Distance'], [(.0, '#ffffff'), (.42, '#000000')])
    base = m.mix(m.math('MULTIPLY', spot, .22), base, '#d9ffb0')
    if belly:
        base = m.mix(m.ramp(z, [(.24, '#ffffff'), (.44, '#000000')]), base, '#fff0b8')
    else:   # Rosy cheeks.
        d = m.math('ADD', m.math('ADD', m.math('POWER', m.math('SUBTRACT', m.math('ABSOLUTE', x), 1.14), 2.), m.math('POWER', m.math('MULTIPLY', m.math('ADD', y, .98), .8), 2.)), m.math('POWER', m.math('SUBTRACT', z, .90), 2.))
        base = m.mix(m.ramp(m.math('SQRT', d), [(.14, '#d8d8d8'), (.46, '#000000')]), base, '#ff7f9c')
    m.color(base)
    m.bump(m.math('MULTIPLY', spot, 1.), .16, .03)
    return m
green, green_low = skin('green', False), skin('greenLow', True)
flesh = Mat('flesh', '#e8485c', rough=.26, coat=.8, sss=.35, sss_r=(1, .25, .2))
(_, fy, fz), _c = flesh.xyz()
flesh.color(flesh.ramp(flesh.math('MULTIPLY_ADD', fz, 2.2, -.35), [(0, '#7d0f2c'), (.45, '#d6304c'), (1, '#ff7c80')]))
roof = Mat('roof', '#c22c46', rough=.3, coat=.7, sss=.3, sss_r=(1, .25, .2))
tong = Mat('tongue', '#ff6f8b', rough=.32, coat=.6, sss=.4, sss_r=(1, .3, .25))
tn = tong.add('ShaderNodeTexNoise', i_Scale=60.); tong.bump(tn.outputs[0], .15, .01)
bone = Mat('tooth', '#fff8e6', rough=.16, coat=1., sss=.35, sss_r=(1, .8, .5))
claw = Mat('claw', '#ffe9b0', rough=.25, coat=.8, sss=.2)
scute = Mat('scute', '#ff8a86', rough=.32, coat=.6, sss=.2, sss_r=(1, .5, .1))

# ---------- the croc
croc = empty('croc', (0, 0, 0))
head = empty('head', HINGE); head.parent = croc
bpy.context.view_layer.update()
fast('lower', green_low, croc); fast('gum', flesh, croc); fast('tongue', tong, croc); fast('body', green, croc)
gullet = Mat('gullet', '#5c0a24', rough=.35, coat=.5, sss=.2)
(_, gy, _z), _c = gullet.xyz(); gullet.color(gullet.ramp(gullet.math('MULTIPLY_ADD', gy, 1.3, -.6), [(0, '#b3263f'), (.35, '#6d0f2a'), (.8, '#1c0210')]))
throat = fast('throat', gullet, croc)
fast('upper', green, head); fast('palate', roof, head)

def tooth_profile(r, h, p=2.1):
    t = np.linspace(0, 1, 18)
    return [(r * .86, -.12), (r * .97, -.03)] + [(max(r * (1 - k ** p) ** .70, 1e-4), h * k) for k in t]
teeth = []
for i, (x, y) in enumerate(shapes.rail(.35, LOW, -.02)):
    v, f = lathe(tooth_profile(.235, .43, 2.3)); o = obj(f'tooth{i}', v, f, bone, croc)
    o.location = (x, y, LOW_Z); o.rotation_euler = (random.Random(i).uniform(-.05, .05), random.Random(i + 9).uniform(-.05, .05), 0)
    teeth.append(o)
# Spaced by how far across they are, so none hides behind the next.
lip = shapes.rail(.215, 600, -.60)
for i, want in enumerate((-1.04, -.65, -.22, .22, .65, 1.04)):
    x, y = min(lip, key=lambda p: abs(p[0] - want) + (9 if p[1] > -.85 else 0))
    v, f = lathe(tooth_profile(.20 if i in (2, 3) else .185, .43 if i in (2, 3) else .39, 2.3))
    o = obj(f'top{i}', [(a, b, -c) for a, b, c in v], [q[::-1] for q in f], bone, head); o.location = (x, y, TOP_Z); teeth.append(o)
for sx in (-1, 1):
    for tx, ty in ((1.66, -.26), (1.95, -.34), (2.24, -.20)):
        v, f = lathe([(.075 * (1 - k ** 1.7) + 1e-4, .20 * k) for k in np.linspace(0, 1, 10)])
        o = obj('claw', v, f, claw, croc)
        d = Vector((sx * (tx - 1.92) * .6, -.45, -.10)).normalized()
        o.location = Vector((sx * tx, ty, .14)) + d * .10; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
def spike(at, size, lean, parent):
    v, f = lathe([(size * .62 * (1 - k ** 2.3) ** .75 + 1e-4, size * k * .95) for k in np.linspace(0, 1, 12)], squash=1.)
    o = obj('scute', [(a * .62, b, c) for a, b, c in v], f, scute, parent); o.location = at; o.rotation_euler = lean; return o
for k, (y, z) in enumerate([(-.45, 1.12), (-.12, 1.36), (.28, 1.57), (.68, 1.48)]): spike((0, y, z - .05), .22 + .05 * k, (-.25 - .1 * k, 0, 0), head)
for x, y, z, s in ((0, 1.35, 1.32, .36), (.02, 1.85, 1.38, .38), (.15, 2.4, 1.24, .36), (.68, 2.72, 1.12, .32), (1.22, 2.83, 1.02, .29), (1.72, 2.66, .94, .25)):
    spike((x, y, z), s, (-.35, 0, 0 if x < .5 else -.9), croc)

# eyes
ball = Mat('eyeball', '#fffbe8', rough=.05, coat=1., coat_rough=.02)
(ex, ey, ez), _c = ball.xyz()
r2 = ball.math('SQRT', ball.math('ADD', ball.math('POWER', ex, 2.), ball.math('POWER', ez, 2.)))
front = ball.math('LESS_THAN', ey, 0.)
iris = ball.ramp(ball.math('MULTIPLY', r2, 1 / .345), [(0, '#ffe27a'), (.72, '#ffb648'), (.93, '#f0762f'), (1, '#8a2f12')])
c = ball.mix(ball.math('MULTIPLY', ball.math('LESS_THAN', r2, .345), front), '#fffdf6', iris)
c = ball.mix(ball.math('MULTIPLY', ball.math('LESS_THAN', r2, .245), front), c, '#1a0b1c')
def glint(gx, gz, r):
    d = ball.math('SQRT', ball.math('ADD', ball.math('POWER', ball.math('SUBTRACT', ex, gx), 2.), ball.math('POWER', ball.math('SUBTRACT', ez, gz), 2.)))
    return ball.math('MULTIPLY', ball.math('LESS_THAN', d, r), front)
shine = ball.math('MAXIMUM', glint(-.095, .115, .085), glint(.10, -.10, .042))
ball.color(ball.mix(shine, c, '#ffffff')); ball.b.inputs['Emission Color'].default_value = (1, 1, 1, 1); ball.link(shine, ball.b.inputs['Emission Strength'])
lidm = skin('lid', False)
eyes, lids = [], []
def sphere(r, cap=None, n=64):
    top = math.pi if cap is None else cap
    v, f = lathe([(max(r * math.sin(a), 1e-4), r * math.cos(a)) for a in np.linspace(0, top, 40)], n)
    return v, [q[::-1] for q in f]
for sx in (-1, 1):
    at = Vector((sx * .66, -.08, 1.70))
    e = empty('eye', at); e.parent = head; e.matrix_parent_inverse = head.matrix_world.inverted()
    v, f = sphere(.44); obj('ball', v, f, ball).parent = e
    v, f = sphere(.482, math.pi / 2); l = obj('lid', v, f, lidm); l.parent = e
    m = l.modifiers.new('t', 'SOLIDIFY'); m.thickness = .035
    eyes.append(e); lids.append(l)

# ---------- the swamp
water = Mat('water', '#04242c', rough=.06, coat=1., coat_rough=.03)
_, wc = water.xyz()
mp = water.add('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.55, 1.3, 1); water.link(wc, mp.inputs[0])
wn = water.add('ShaderNodeTexNoise', i_Scale=1.5, i_Detail=3., i_Distortion=.6); water.link(mp.outputs[0], wn.inputs['Vector'])
water.bump(wn.outputs[0], .32, .25)
obj('water', [(-40, -30, -.16), (40, -30, -.16), (40, 60, -.16), (-40, 60, -.16)], [(0, 1, 2, 3)], water)

def pad_mat(name, dark, light):
    m = Mat(name, rough=.34, coat=.45, sss=.1, sss_r=(.2, 1, .2)); (x, y, z), co = m.xyz()
    r = m.math('SQRT', m.math('ADD', m.math('POWER', x, 2.), m.math('POWER', y, 2.)))
    ang = m.math('ARCTAN2', y, x)
    vein = m.math('ABSOLUTE', m.math('SINE', m.math('MULTIPLY', ang, 9.)))
    wide = m.math('DIVIDE', .035, m.math('ADD', r, .15))
    v = m.math('SUBTRACT', 1., m.math('SMOOTH_MIN', m.math('DIVIDE', vein, m.math('MULTIPLY', wide, 6.)), 1., .2))
    n = m.add('ShaderNodeTexNoise', i_Scale=3., i_Detail=4.); m.link(co, n.inputs['Vector'])
    base = m.mix(n.outputs[0], dark, light)
    base = m.mix(m.ramp(r, [(.90, '#000000'), (1., '#ffffff')]), base, '#8fbf3e')
    m.color(m.mix(m.math('MULTIPLY', m.math('MAXIMUM', v, 0.), .5), base, '#6fc070')); m.bump(v, .4, .02)
    return m
padm = pad_mat('pad', '#0a4a3c', '#17764a')
def pad(x, y, r, turn, z=-.10):
    v, f = [], []; A, R = 120, 26; gap = .22
    for i in range(R + 1):
        for a in np.linspace(gap, 2 * math.pi - gap, A):
            k = i / R; rr = k * (1 + .008 * math.sin(a * 5 + x)); v.append((rr * math.cos(a), rr * math.sin(a), .055 * k ** 10 + .006 * math.sin(a * 5) * k))
    for i in range(R):
        for j in range(A - 1): f.append((i * A + j, (i + 1) * A + j, (i + 1) * A + j + 1, i * A + j + 1))
    o = obj('pad', v, f, padm); o.location = (x, y, z); o.scale = (r, r, r * .8 if r < 2 else 1.6); o.rotation_euler[2] = turn
    m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .02
pad(0, .55, 3.35, 2.2, -.06)
for p in ((-3.9, -2.4, .95, .4), (3.7, -2.9, 1.15, 2.), (-1.7, -4.2, 1.0, 4.), (1.5, -5.0, .8, 1.), (-4.4, 3.8, 1.2, 5.), (4.6, 4.6, 1.3, 3.), (-1.6, 6.3, 1.15, .2), (2.2, 8.2, 1.2, 2.), (-4.2, 9.4, 1.3, 1.), (.2, 11.5, 1.1, 4.), (5.2, 11.8, 1.4, 3.), (-3.4, -6.2, .9, 2.), (3.6, -6.0, .85, 5.)): pad(*p)

petal = Mat('petal', '#ff6fc0', rough=.4, coat=.2, sss=.5, sss_r=(1, .4, .7))
(px, py, pz), _c = petal.xyz(); petal.color(petal.ramp(petal.math('MULTIPLY', pz, 1.1), [(0, '#ffe9f6'), (.5, '#ff8fd2'), (1, '#f02fa0')]))
core = Mat('core', '#ffd23f', rough=.4, emit='#ffae1a', power=.6)
def lotus(x, y, s, z=.0):
    e = empty('lotus', (x, y, z)); e.scale = (s,) * 3
    for ring, (n, tilt, L) in enumerate(((9, 1.12, 1.), (8, .74, .95), (6, .36, .80))):
        for i in range(n):
            v, f = [], []; U, W = 14, 8
            for a in range(U + 1):
                t = a / U; w = .27 * math.sin(math.pi * min(1, t * .93 + .07)) ** .8 * (1 - .25 * t)
                for b in range(W + 1):
                    q = b / W * 2 - 1; v.append((q * w, .10 * q * q * math.sin(math.pi * t) + .16 * t * t, t * L))
            for a in range(U):
                for b in range(W): f.append((a * (W + 1) + b, a * (W + 1) + b + 1, (a + 1) * (W + 1) + b + 1, (a + 1) * (W + 1) + b))
            o = obj('petal', v, f, petal); o.parent = e
            o.rotation_mode = 'XYZ'; o.rotation_euler = (tilt, 0, (i + ring * .5) / n * 2 * math.pi)
            m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .02
    v, f = sphere(.17); o = obj('core', v, f, core); o.parent = e; o.location = (0, 0, .1)
    return e
lotus(-3.75, -2.5, .62); lotus(3.9, 4.3, .8); lotus(-1.6, 6.4, .75); lotus(3.5, -6.0, .5); lotus(-4.3, 9.3, .8)

bloom = lotus(0, 0, .40)
bloom.location = (-1.22, .02, 1.42); bloom.rotation_euler = (.75, -.35, 0); bloom.parent = head; bloom.matrix_parent_inverse = Matrix.Translation(head.location).inverted()

reed, tail_m = Mat('reed', '#2f7a3f', rough=.5), Mat('cattail', '#7a4522', rough=.8)
rnd = random.Random(3)
for cx, cy, n in ((-5.3, 2.2, 7), (5.6, 1.6, 7), (-5.6, 7.2, 9), (6.0, 8.2, 9), (-2.8, 13, 8), (3, 14, 8)):
    for i in range(n):
        x, y, h = cx + rnd.uniform(-.7, .7), cy + rnd.uniform(-.7, .7), rnd.uniform(1.6, 3.3); lean = rnd.uniform(-.2, .2)
        v, f = lathe([(.05 * (1 - k * .8), h * k) for k in np.linspace(0, 1, 8)], 8, .35); o = obj('reed', v, f, reed); o.location = (x, y, -.2); o.rotation_euler = (rnd.uniform(-.1, .1), lean, rnd.uniform(0, 3))
        if i % 3 == 0:
            v, f = lathe([(1e-3, 0), (.09, .05), (.10, .3), (.09, .55), (1e-3, .62)], 16); o2 = obj('cat', v, f, tail_m); o2.parent = o; o2.location = (0, 0, h * .93)
fly = Mat('fly', '#fff2a0', emit='#ffe066', power=60.)
for i in range(0):   # The game draws its own, so they can move.
    v, f = sphere(rnd.uniform(.018, .036), None, 12); o = obj('fly', v, f, fly)
    while True:
        p = (rnd.uniform(-5, 5), rnd.uniform(-5, 11), rnd.uniform(.4, 2.6))
        if abs(p[0]) > 2.7 or p[1] > 4 or p[1] < -3.4: break
    o.location = p

# ---------- light and camera
def area(at, to, size, color, watts, shine=True):
    l = bpy.data.lights.new('a', 'AREA'); l.shape = 'DISK'; l.size = size; l.color = srgb(color)[:3]; l.energy = watts
    o = bpy.data.objects.new('a', l); o.visible_glossy = shine; o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); col.objects.link(o)
area((-3.8, -5.0, 7.0), (0, -.3, .8), 3.2, '#ffe2b8', 900)
area((5.2, 4.8, 4.2), (0, .3, 1.2), 2.5, '#39e0ff', 650)
area((-5.6, 4.0, 3.2), (0, .3, 1.2), 2.2, '#c25cff', 700)
area((3.5, -6.0, 3.0), (0, -.5, .8), 4.0, '#8fd0ff', 170)
area((0, 13, 9), (0, 3, 0), 6., '#4aa8ff', 1500, False)
moon = Mat('moon', '#000000', emit='#bfe6ff', power=5.)
v, f = lathe([(1e-3, 0), (2.1, 0)], 64); o = obj('moon', v, f, moon); o.location = (-2.2, 24, 19); o.rotation_euler = (math.radians(50), 0, 0); o.visible_diffuse = False
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#16405a'); w.node_tree.nodes['Background'].inputs[1].default_value = .55

LOOK = Vector((0, .12, .92)); ELEV, DIST = math.radians(43), 13.0
cam = bpy.data.cameras.new('c'); C = bpy.data.objects.new('c', cam); col.objects.link(C); S.camera = C
cam.sensor_fit = 'HORIZONTAL'; cam.dof.use_dof = True; cam.dof.aperture_fstop = .9
def aim(look=LOOK, elev=ELEV, dist=DIST, across=4.75, side=0.):
    """across: how much of the world fits in the game's 1000 units, at the point looked at."""
    look = Vector(look)
    C.location = look + dist * Vector((math.sin(side) * math.cos(elev), -math.cos(side) * math.cos(elev), math.sin(elev)))
    C.rotation_euler = (look - C.location).to_track_quat('-Z', 'Y').to_euler()
    cam.angle = 2 * math.atan(across * UNIT_W / 1000 / 2 / dist); cam.dof.focus_distance = dist - .5
aim()

def pose(jaw=OPEN, look=(0, 0), lid=.0, anger=.0, down=(), press=.24, bob=0.):
    """look: right and up, -1 to 1. lid: 0 wide open, 1 shut. down: teeth pushed in."""
    throat.scale.z = .55 + .45 * min(1, max(0, jaw) / 45)
    head.rotation_euler = (-math.radians(jaw), 0, 0); croc.location.z = bob
    bpy.context.view_layer.update()
    for k, (e, l) in enumerate(zip(eyes, lids)):
        at = e.matrix_world.translation
        to = C.location + Vector((look[0] * 7, 0, look[1] * 5)) + Vector((-.9 if k else .9, 0, 0))
        d = (at - to).normalized()                       # local +y points away from what he looks at
        x = d.cross(Vector((0, 0, 1))).normalized(); z = x.cross(d)
        rot = Matrix((x, d, z)).transposed().to_4x4()
        e.matrix_world = Matrix.Translation(at) @ rot
        # The lid is a half shell; at 0 it sits back out of the way and at 1 it covers the front.
        sx = 1 if k else -1
        l.rotation_mode = 'XYZ'; l.rotation_euler = (math.radians(-38 + 118 * lid), -sx * anger * .8, 0)
    tuck = .34 * min(1, max(0, 1 - jaw / 22))           # Shut, the bottom row has to make room for the top one.
    for i, t in enumerate(teeth):
        t.location.z = LOW_Z - (press if i in down else 0) - tuck if i < LOW else TOP_Z + (press * .8 if i in down else 0)
    bpy.context.view_layer.update()

def setup(scale=1., spp=128, transparent=False, crop=None):
    r = S.render; r.engine = 'CYCLES'; c = S.cycles
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'HIP'; p.get_devices()
    for d in p.devices: d.use = d.type == 'HIP'
    c.device = 'GPU'; c.samples = spp; c.use_adaptive_sampling = True; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 8; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
    r.resolution_x = int(UNIT_W * scale); r.resolution_y = int(UNIT_H * scale); r.resolution_percentage = 100
    r.film_transparent = transparent; r.use_persistent_data = True
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    S.view_settings.view_transform = 'Khronos PBR Neutral'; S.view_settings.exposure = .25
    r.use_border = crop is not None; r.use_crop_to_border = crop is not None
    if crop:   # In game units from the middle: left, top, right, bottom, y down.
        l, t, rr, b = crop; r.border_min_x = .5 + l / UNIT_W; r.border_max_x = .5 + rr / UNIT_W; r.border_min_y = .5 - b / UNIT_H; r.border_max_y = .5 - t / UNIT_H
def render(name):
    t = time.time(); S.render.filepath = os.path.join(OUT, name + '.png'); bpy.ops.render.render(write_still=True); print(f'{name}: {time.time() - t:.1f}s', flush=True)
