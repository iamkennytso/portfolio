"""python make menu pictures: menu.py croc|cards|title|wood"""
from scene import *
what = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))

def drop(keep):
    """Clears the swamp, and the croc too unless it is wanted."""
    ours = {croc, *croc.children_recursive}
    bigpad = next(o for o in col.objects if o.name.startswith('pad') and o.scale[0] > 3)
    for o in list(col.objects):
        if o is C or (keep and (o in ours or o is bigpad)): continue
        bpy.data.objects.remove(o)
def lamps(k=1.):
    area((-4., -5., 7.5), (0, 0, .5), 3.2, '#ffdcae', 1000 * k); area((5., 4.5, 5.), (0, 0, .5), 2.5, '#ffb066', 560 * k)
    area((-5.6, 3.6, 3.6), (0, 0, .6), 2.2, '#c98bff', 420 * k); area((3., -6., 3.5), (0, 0, .5), 4., '#ffe9d0', 200 * k)
    w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#5a3520')
def catcher(z):
    o = obj('ground', [(-30, -30, z), (30, -30, z), (30, 30, z), (-30, 30, z)], [(0, 1, 2, 3)], Mat('g')); o.is_shadow_catcher = True

if what == 'croc':
    drop(True); lamps(); catcher(-.12); aim((0, .25, .75), across=7.6); cam.dof.use_dof = False
    setup(1., 96, True, (-500, -500, 500, 500)); pose(lid=.05, anger=.2); render('menu-croc')

if what == 'cards':
    drop(False); lamps(); catcher(0.)
    # A round plush cat bed.
    plush = Mat('plush', '#2fa8a2', rough=.85, sss=.1); inner = Mat('inner', '#ffe9cf', rough=.95)
    for m in (plush, inner): m.b.inputs['Sheen Weight'].default_value = .7; n = m.add('ShaderNodeTexNoise', i_Scale=26.); m.bump(n.outputs[0], .3, .02)
    n = 240; prof = [(2.74 + .50 * math.cos(t), .38 + .40 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]; v = []; f = []
    for k in range(n):
        a = 2 * math.pi * k / n; tuck = 1 - .10 * abs(math.cos(a * 6)) ** 14
        v += [((2.74 + (r - 2.74) * tuck) * math.cos(a), (2.74 + (r - 2.74) * tuck) * math.sin(a), .38 + (z - .38) * tuck) for r, z in prof]
        f += [(k * 40 + q, ((k + 1) % n) * 40 + q, ((k + 1) % n) * 40 + (q + 1) % 40, k * 40 + (q + 1) % 40) for q in range(40)]
    obj('rim', v, f, plush); v, f = lathe([(2.75, .05), (2.45, .22), (1.6, .30), (1e-3, .32)], 128); obj('cushion', v, f, inner)
    edge = Mat('edge', '#fff3d8', rough=.5)
    def card(name, at, turn, lean):
        img = bpy.data.images.load(os.path.join(HERE, 'out', name + '.png'))
        m = Mat('c' + name, rough=.28, coat=.6); t = m.add('ShaderNodeTexImage'); t.image = img; t.interpolation = 'Cubic'; m.color(t.outputs[0])
        W, H, r = 1.22, 1.56, .33; pts = []
        for cx, cy, a0 in ((W - r, H - r, 0), (-W + r, H - r, 90), (-W + r, -H + r, 180), (W - r, -H + r, 270)):
            for a in np.linspace(a0, a0 + 90, 10): pts.append((cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))))
        k = len(pts); vv = [(x, y, .035) for x, y in pts] + [(x, y, -.035) for x, y in pts]
        ff = [tuple(range(k))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)] + [tuple(range(2 * k - 1, k - 1, -1))]
        o = obj('card', vv, ff, m, smooth=False); o.data.materials.append(edge.m)
        uv = o.data.uv_layers.new()
        for p in o.data.polygons:
            p.material_index = 0 if p.index == 0 else 1
            for li in p.loop_indices:
                x, y, _ = o.data.vertices[o.data.loops[li].vertex_index].co
                uv.data[li].uv = ((5.5 + (x / W + 1) / 2 * 127) / 138, 1 - (4.5 + (1 - (y / H + 1) / 2) * 161) / 172)
        b = o.modifiers.new('b', 'BEVEL'); b.width = .012; b.segments = 2; b.limit_method = 'ANGLE'
        o.location = at; o.rotation_euler = (lean, 0, turn)
    card('card-back', (-.90, -.05, .86), math.radians(24), .10); card('card-void', (.05, .12, 1.02), math.radians(2), .14); card('card-rag', (1.05, -.18, 1.22), math.radians(-20), .18)
    aim((0, .1, .3), math.radians(50), across=7.6); cam.dof.use_dof = False
    setup(1., 96, True, (-500, -500, 500, 500)); render('menu-cards')

if what == 'title':
    drop(False); lamps(1.1); cam.dof.use_dof = False
    font = bpy.data.fonts.load(os.path.join(HERE, '..', 'node_modules', '@fontsource', 'lilita-one', 'files', 'lilita-one-latin-400-normal.woff'))
    face = Mat('face', rough=.18, coat=1.); (_, ty, _z), _c = face.xyz(); face.color(face.ramp(face.math('MULTIPLY_ADD', ty, .95, .5), [(.1, '#ff8a00'), (.5, '#ffc400'), (.9, '#fff06a')]))
    back = Mat('back', '#6d1230', rough=.25, coat=1.)
    x = -.0
    def word(mat, grow, depth, z):
        c = bpy.data.curves.new('t', 'FONT'); c.body = 'PARTY TABLE'; c.font = font; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.size = 1.7; c.space_character = 1.04
        c.extrude = depth; c.bevel_depth = .055; c.bevel_resolution = 6; c.offset = grow; c.resolution_u = 24
        o = bpy.data.objects.new('t', c); col.objects.link(o); c.materials.append(mat.m); o.location = (0, 0, z)
    word(back, .13, .16, 0.); word(face, 0., .10, .30)
    aim((0, 0, .2), math.radians(74), 16, 9.4)
    setup(1., 96, True, (-500, -160, 500, 160)); render('menu-title')

if what == 'wood':
    drop(False); aim(across=7.6); cam.dof.use_dof = False
    m = Mat('wood', rough=.3, coat=.35, coat_rough=.18); (wx, wy, _), co = m.xyz()
    seed = m.add('ShaderNodeObjectInfo').outputs['Random']
    mp = m.add('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.7, .13, 1.); m.link(co, mp.inputs[0])
    off = m.add('ShaderNodeCombineXYZ'); m.link(m.math('MULTIPLY', seed, 90.), off.inputs[0]); m.link(m.math('MULTIPLY', seed, 37.), off.inputs[1]); m.link(off.outputs[0], mp.inputs['Location'])
    big = m.add('ShaderNodeTexNoise', i_Scale=1.6, i_Detail=3., i_Distortion=1.4); m.link(mp.outputs[0], big.inputs['Vector'])
    rings = m.math('ABSOLUTE', m.math('SINE', m.math('MULTIPLY', big.outputs[0], 42.)))
    fine = m.add('ShaderNodeTexNoise', i_Scale=22., i_Detail=6.); m.link(mp.outputs[0], fine.inputs['Vector'])
    g = m.math('ADD', m.math('MULTIPLY', rings, .45), m.math('MULTIPLY', fine.outputs[0], .6))
    c = m.ramp(g, [(.15, '#4a200d'), (.5, '#84431b'), (.9, '#b0682f')]); m.color(m.mix(m.math('MULTIPLY', seed, .45), c, '#4a1d0c')); m.bump(g, .16, .03)
    for i in range(-9, 10):
        W, L = .745, 40.; v = [(-W, -L, 0), (W, -L, 0), (W, L, 0), (-W, L, 0), (-W, -L, -.3), (W, -L, -.3), (W, L, -.3), (-W, L, -.3)]
        o = obj('plank', v, [(0, 1, 2, 3), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)], m, smooth=False); o.location = (i * 1.52, 0, random.Random(i).uniform(-.015, .015))
        b = o.modifiers.new('b', 'BEVEL'); b.width = .035; b.segments = 4
    l = bpy.data.lights.new('s', 'SPOT'); l.energy = 11000; l.color = srgb('#ffc98a')[:3]; l.spot_size = math.radians(72); l.spot_blend = .9; l.shadow_soft_size = 1.2
    o = bpy.data.objects.new('s', l); o.location = (-.5, 2.2, 14); o.rotation_euler = (math.radians(-2), 0, 0); col.objects.link(o)
    area((6, 12, 6), (0, 3, 0), 4, '#ff9a5c', 500, False)
    w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#4a2a1c')
    setup(1.2, 80); render('menu-wood')
