"""Last Sushi. sushi.py plate|cat|bits NTH OF [names]|try names|goo|menu|look"""
from scene import *
from shapes import smin, smax, ell, capsule
from skimage import measure
what = sys.argv[1]
for o in list(col.objects):
    if o is not C: bpy.data.objects.remove(o)
HI = 1.5

def solid(name, fn, lo, hi, mat, step=.02, parent=None, smooth=4):
    ax = [np.arange(l, h, step, dtype=np.float32) for l, h in zip(lo, hi)]
    v, f, _, _ = measure.marching_cubes(fn(*np.meshgrid(*ax, indexing='ij', copy=False)), 0, spacing=(step,) * 3); v = v + np.array(lo)
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    if np.einsum('ij,ij->i', a, np.cross(b, c)).sum() < 0: f = f[:, ::-1]
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel())
    me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.astype(np.int32).ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth(); me.materials.append(mat.m)
    o = bpy.data.objects.new(name, me); col.objects.link(o); s = o.modifiers.new('s', 'SMOOTH'); s.iterations = smooth
    if parent: o.parent = parent
    return o
def tube(pts, r, mat, parent, closed=False):
    c = bpy.data.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 6; c.use_fill_caps = True
    s = c.splines.new('NURBS'); s.points.add(len(pts) - 1); s.use_endpoint_u = not closed; s.use_cyclic_u = closed; s.order_u = 3; s.resolution_u = 12
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    c.materials.append(mat.m); o = bpy.data.objects.new('t', c); col.objects.link(o); o.parent = parent
    if not closed:
        for q in (pts[0], pts[-1]): blob(q, (r,) * 3, mat, parent)
    return o
def blob(at, size, mat, parent, rot=(0, 0, 0)):
    v, f = lathe([(max(math.sin(a), 1e-4), -math.cos(a)) for a in np.linspace(0, math.pi, 24)], 32)
    o = obj('b', v, f, mat); o.location = at; o.scale = size; o.rotation_euler = rot; o.parent = parent; return o
def sup(x, y, z, c, r, p=2.8):
    return ((np.abs((x - c[0]) / r[0]) ** p + np.abs((y - c[1]) / r[1]) ** p + np.abs((z - c[2]) / r[2]) ** p) ** (1 / p) - 1) * min(r)

# ---------- food
ink = Mat('ink', '#2a1420', rough=.15, coat=1.); milk = Mat('milk', '#fff6df', rough=.2, coat=1.); blush = Mat('blush', '#ff8aa0', rough=.6)
white = Mat('white', '#ffffff', rough=.1, emit='#ffffff', power=.8); mouthm = Mat('mouth', '#d6304c', rough=.3, coat=.6)
rice = Mat('rice', '#fff9ec', rough=.6, coat=.05, sss=.45, sss_r=(1, .85, .6)); rv = rice.add('ShaderNodeTexVoronoi', i_Scale=11.); rc = rice.add('ShaderNodeTexCoord'); rice.link(rc.outputs['Object'], rv.inputs['Vector'])
rice.bump(rice.math('SUBTRACT', 1., rv.outputs['Distance']), .55, .05)
green = Mat('wasabi', '#8fd14a', rough=.42, coat=.4, sss=.4, sss_r=(.5, 1, .2)); gn = green.add('ShaderNodeTexNoise', i_Scale=7., i_Detail=4.); green.bump(gn.outputs[0], .5, .06)
nori = Mat('nori', '#0d1a18', rough=.6, coat=.08); nn = nori.add('ShaderNodeTexNoise', i_Scale=22.); nori.bump(nn.outputs[0], .5, .02)
def stripes(name, a, b, freq, slant=.9, width=.72):
    m = Mat(name, a, rough=.5, coat=.12, sss=.35, sss_r=(1, .4, .2), coat_rough=.35); (x, y, z), _ = m.xyz()
    w = m.math('SINE', m.math('MULTIPLY', m.math('ADD', x, m.math('MULTIPLY', m.math('ABSOLUTE', m.math('SUBTRACT', y, .02)), slant)), freq))
    m.color(m.mix(m.ramp(w, [(width, '#000000'), (.98, '#ffffff')]), a, b)); return m

def fish(name, base, paint=None, **kw):
    """A slice of something. paint(m, x, y, z, noise) gives its colour across the top."""
    m = Mat(name, base, **{**dict(rough=.5, coat=.12, sss=.35, sss_r=(1, .4, .25), coat_rough=.35), **kw}); (x, y, z), co = m.xyz()
    def noise(sx, sy, detail=3., warp=0.):
        mp = m.add('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (sx, sy, 1.); m.link(co, mp.inputs[0])
        n = m.add('ShaderNodeTexNoise', i_Scale=1., i_Detail=detail, i_Distortion=warp); m.link(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
    if paint: m.color(paint(m, x, y, z, noise))
    return m
def mask(m, v, lo, hi): return m.ramp(v, [(max(lo, 0), '#000000'), (min(hi, 1), '#ffffff')])
def lines(m, x, y, n, freq, slant, bend=.5, thin=.8):
    """Soft fat lines running across the slice, a little uneven."""
    t = m.math('ADD', m.math('ADD', x, m.math('MULTIPLY', y, slant)), m.math('MULTIPLY', n, bend)); return mask(m, m.math('SINE', m.math('MULTIPLY', t, freq)), thin, 1.)
def marble(m, x, y, z, noise):
    v = m.math('ABSOLUTE', m.math('SUBTRACT', noise(2.2, 6.5, 4., 1.4), .5)); fat = m.ramp(v, [(.0, '#ffffff'), (.075, '#000000')])
    return m.mix(m.math('MAXIMUM', fat, lines(m, x, y, noise(2, 2), 9., .8, .5, .72)), '#f58f96', '#fff0ea')
def bream(m, x, y, z, noise): return m.mix(mask(m, m.math('ADD', m.math('MULTIPLY', y, -1.1), m.math('MULTIPLY', noise(3, 9), .8)), .74, 1.), m.mix(lines(m, x, y, noise(2, 2), 10., .5, .4, .85), '#fff3ee', '#f8cfcf'), '#f2808f')
def alfonsino(m, x, y, z, noise):
    skin_ = mask(m, m.math('ADD', y, m.math('ADD', m.math('MULTIPLY', noise(3, 1), .12), .30)), .02, .09); cut = mask(m, m.math('SINE', m.math('MULTIPLY', m.math('ADD', x, m.math('MULTIPLY', y, .5)), 15.)), .90, .98)
    return m.mix(skin_, m.mix(lines(m, x, y, noise(2, 2), 9., .5, .4, .85), '#fff0ea', '#ffffff'), m.mix(cut, '#e0162e', '#ffc4bd'))
def mackerel(m, x, y, z, noise):
    k = m.math('SUBTRACT', 1., mask(m, m.math('ADD', m.math('ABSOLUTE', m.math('ADD', y, .07)), m.math('MULTIPLY', m.math('SUBTRACT', noise(7, 3), .5), .30)), .17, .22)); m.link(m.math('MULTIPLY', k, .75), m.b.inputs['Metallic'])
    return m.mix(k, m.mix(lines(m, x, y, noise(2, 2), 9., -.6, .4, .8), '#ee7f86', '#f9b9b4'), m.mix(mask(m, m.math('ADD', y, .2), .08, .30), '#f6fafe', '#6d8fb0'))
def shad(m, x, y, z, noise):
    v = m.add('ShaderNodeTexVoronoi', i_Scale=1., i_Randomness=.25); mp = m.add('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (9., 11., .01); m.link(m.xyz()[1], mp.inputs[0]); m.link(mp.outputs[0], v.inputs['Vector'])
    dot = m.math('LESS_THAN', v.outputs['Distance'], .27); back = mask(m, m.math('ADD', y, m.math('MULTIPLY', noise(3, 1), .1)), .0, .42)
    return m.mix(m.math('MULTIPLY', dot, m.math('GREATER_THAN', y, -.36)), m.mix(back, '#c2d6ec', '#4f6f98'), '#1c2a40')
salmon = stripes('salmon', '#ff7d3c', '#ffd9b8', 15.)
akami = fish('akami', '#b00d22', lambda m, x, y, z, n: m.mix(mask(m, n(2.5, 9), .35, .75), '#a80a1f', '#d42038'))
chutoro = fish('chutoro', '#e8506a', lambda m, x, y, z, n: m.mix(lines(m, x, y, n(2, 2), 7.5, .9, .5, .66), m.mix(mask(m, m.math('ADD', y, .5), .2, .95), '#e2405c', '#f58a98'), '#ffc9c8'))
otoro = fish('otoro', '#f9a3a6', marble)
tai = fish('tai', '#fdeee6', bream, sss=.5); kinmedai = fish('kinmedai', '#ffd9d2', alfonsino); aji = fish('aji', '#ee7f86', mackerel, rough=.45)
leek = Mat('leek', '#4fb53a', rough=.35, coat=.5, sss=.2, sss_r=(.4, 1, .2)); leek2 = Mat('leek2', '#c9ec9a', rough=.35, coat=.5); ginger = Mat('ginger', '#ffe59a', rough=.45, coat=.4, sss=.4); seed = Mat('seed', '#ffedc4', rough=.4, coat=.3); leaf = Mat('leaf', '#2f8f3c', rough=.45, coat=.3)
egg = Mat('egg', '#ffd24a', rough=.55, coat=.1, sss=.4, sss_r=(1, .7, .2))

KINDS = ['akami', 'chutoro', 'otoro', 'salmon', 'katsuo', 'hamachi', 'tai', 'kinmedai', 'aji', 'kohada', 'hotate', 'tako', 'ebi', 'crab', 'unagi', 'tamago', 'uni', 'ikura', 'ika', 'hokkigai']
def face(e, mood, y=-.50, z=.02, pale=False, wide=1.):
    """Bulges from the front of the food. mood: sleep, yum, evil."""
    k = milk if pale else ink; g = .27 * wide
    if mood == 'sleep':
        for s in (-1, 1): tube([(s * g - .10, y, z + .05), (s * g - .05, y - .015, z - .01), (s * g + .05, y - .015, z - .01), (s * g + .10, y, z + .05)], .021, k, e)
        tube([(-.05, y - .01, z - .10), (0, y - .02, z - .125), (.05, y - .01, z - .10)], .018, k, e)
    elif mood == 'yum':
        for s in (-1, 1):
            blob((s * g, y, z + .05), (.085, .04, .105), k, e); blob((s * g - .025, y - .035, z + .085), (.032, .016, .036), ink if pale else white, e); blob((s * g + .03, y - .033, z + .02), (.015, .01, .017), ink if pale else white, e)
        blob((0, y + .005, z - .10), (.10, .035, .075), mouthm, e); blob((0, y - .018, z - .135), (.055, .02, .03), blush, e)
    else:
        for s in (-1, 1):
            blob((s * g, y - .01, z + .03), (.10, .045, .085), white, e); blob((s * (g - .025), y - .05, z + .02), (.04, .02, .05), ink, e)
            tube([(s * (g + .15), y - .03, z + .20), (s * g, y - .055, z + .13), (s * (g - .14), y - .055, z + .055)], .03, ink, e)
        blob((0, y, z - .145), (.20, .045, .075), ink, e)
        for i in range(5): blob((-.13 + i * .065, y - .035, z - .115), (.026, .018, .035), white, e, (math.pi, 0, 0))
    if mood != 'evil':
        for s in (-1, 1): blob((s * (g + .17), y + .015, z - .05), (.085, .022, .055), blush, e)
def drape(long=1., thick=.075, taper=0., front=.74, wave=.06, ridge=0., frill=0.):
    """A slice laid over the rice: open at the front so the face shows."""
    def f(x, y, z):
        lift = wave * np.sin(x * 3 + .6); y = y * (1 + taper * x); r = ridge * np.sin((x + y * .7) * 19) if ridge else 0.
        s = np.abs(sup(x * .95 / long, y * .97, z - .02 - lift * .3, (0, .03, .40), (.88, .52, .43), 2.6) - .09) - thick - r
        return smax(smax(s, front - .16 * np.clip(np.abs(x) - .45, 0, 1) - z - .28 * np.clip(y + .1, -.2, .3) + (frill * np.sin(x * 17) if frill else 0.), .06), z - 1.4, .05)
    return f
def ringlet(at, r, parent, rr):
    n = Vector((rr.uniform(-.7, .7), rr.uniform(-.9, .1), 1)).normalized(); q = n.to_track_quat('Z', 'Y')
    tube([tuple(Vector(at) + q @ Vector((r * math.cos(a), r * math.sin(a), 0))) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], r * .42, rr.choice((leek, leek, leek2)), parent, True)
def garnish(e, n_leek, n_ginger, at=(0, 0, 1.03), spread=(.26, .16), r=.055):
    rr = random.Random(4)
    for i in range(n_ginger): blob((at[0] + rr.gauss(0, .42) * spread[0], at[1] + rr.gauss(0, .42) * spread[1], at[2] + rr.uniform(0, .10)), (rr.uniform(.05, .08), .05, .045), ginger, e, (0, 0, rr.uniform(0, 3)))
    for i in range(n_leek): a, q = rr.uniform(0, 6.3), math.sqrt(rr.random()); ringlet((at[0] + q * spread[0] * math.cos(a), at[1] + q * spread[1] * math.sin(a), at[2] + .06 + (.09 if n_ginger else .02) * (1 - q)), r, e, rr)
SLICE = {'akami': (akami, dict(thick=.095, taper=.10)), 'chutoro': (chutoro, dict(long=1.04, thick=.085)), 'otoro': (otoro, dict(long=1.02, thick=.10, wave=.09)), 'salmon': (salmon, {}),
         'tai': (tai, dict(thick=.06, taper=-.14, wave=.09)), 'kinmedai': (kinmedai, dict(thick=.085)), 'aji': (aji, dict(taper=.22, long=1.02))}
# ---------- the pieces with a sculptor of their own
EXTRA = {}
def option(f): EXTRA[f.__name__] = lambda *a: f(*a) or (1.12, .56); return f      # Gives where the wasabi crown and horns sit.
def nigiri(e, mood, R, z=.40): solid('rice', lambda x, y, z: sup(x, y, z, (0, 0, .40), (.88, .52, .43), 2.9), (-1.1, -.8, -.1), (1.1, .8, .9), R, parent=e); face(e, mood, -.525, z, wide=1.15)
def carve(over, cuts, w_=.018, deep=.05):
    """Knife cuts in the top of a slice. Each cut says how far a point is from it."""
    def f(x, y, z):
        s0 = s = over(x, y, z)
        for d in cuts: s = np.maximum(s, -np.maximum(np.abs(d(x, y)) - w_ * np.clip((s0 + deep) / deep, .15, 1.2), -s0 - deep))
        return s
    return f
def lay(e, fn, mat, hi=1.5, step=.017): solid('slice', fn, (-1.45, -1., .1), (1.45, 1., hi), mat, step, e, 2)
def belt(e, top, over, w_=.13): solid('band', lambda x, y, z: smax(np.minimum(over(x, y, z), sup(x, y, z, (0, 0, .40), (.88, .52, .43), 2.9)) - .03, np.abs(x) - w_, .015), (-.3, -.95, .60), (.3, .95, 1.5), top(nori), .015, e)
def shiso(e, x0=.45, long=.9, y0=.08, turn=0., z0=.83):
    v = []; f = []
    for i, t in enumerate(np.linspace(0, 1, 24)):
        w_ = .40 * math.sin(math.pi * min(1, t * .93 + .07)) ** .8 * (1 + .10 * (i % 2))
        for k in (-1, 0, 1): a, b = t * long, k * w_; v.append((x0 + a * math.cos(turn) - b * math.sin(turn), y0 + a * math.sin(turn) + b * math.cos(turn), z0 - .10 * t * t + .05 * abs(k)))
    for i in range(23):
        for k in (0, 1): q = i * 3 + k; f.append((q, q + 3, q + 4, q + 1))
    o = obj('leaf', v, f, leaf); o.parent = e; k = o.modifiers.new('t', 'SOLIDIFY'); k.thickness = .02
grain = lambda m, x, y, n, a, b: m.mix(mask(m, n(3, 14, 4.), .35, .7), a, b)
def near(m, v, w_): return m.math('SUBTRACT', 1., mask(m, m.math('ABSOLUTE', v), w_ * .5, w_))      # 1 on a line, 0 away from it.
def plus(m, a, b, k=1.): return m.math('ADD', a, m.math('MULTIPLY', b, k))
def oval(m, x, y, a=1.0, b=.62, k=3.):
    """0 in the middle of a slice, 1 along its outline, so an edge colour follows the shape."""
    return m.math('POWER', m.math('ADD', m.math('POWER', m.math('ABSOLUTE', m.math('DIVIDE', x, a)), k), m.math('POWER', m.math('ABSOLUTE', m.math('DIVIDE', y, b)), k)), 1 / k)
@option
def katsuo(e, mood, top, R):
    def p(m, x, y, z, n):
        k = mask(m, plus(m, plus(m, y, n(3, 1), .1), .12), .0, .05); return m.mix(k, grain(m, x, y, n, '#8e1730', '#b8344c'), m.mix(near(m, m.math('SINE', m.math('MULTIPLY', plus(m, y, x, .10), 34.)), .5), '#b9c3d2', '#3d4a66'))
    nigiri(e, mood, R); lay(e, drape(long=1.03, thick=.10, taper=.14), top(fish('kb', '#8e1730', p)))
    if mood != 'evil': garnish(e, 0, 14, (0, -.10, 1.02), (.16, .10))
@option
def hamachi(e, mood, top, R):
    def p(m, x, y, z, n):
        edge = mask(m, plus(m, m.math('MULTIPLY', y, -1.), n(3, 5), .14), .36, .50); return m.mix(edge, m.mix(lines(m, x, y, n(2, 2), 11., -.8, .3, .9), '#f8d3c6', '#fff3ec'), '#c4566a')
    nigiri(e, mood, R); over = drape(long=1.03, thick=.08, taper=-.12); lay(e, carve(over, [lambda x, y, c=c: x - y * .6 - c for c in (-.62, -.2, .22, .64)], .012, .03), top(fish('hc', '#f8d3c6', p, sss=.5)))
    if mood != 'evil': garnish(e, 5, 0, (0, .02, 1.0), (.12, .08))
def silver(gap):
    def p(m, x, y, z, n): return m.mix(gap(m, x, y), shad(m, x, y, z, n), '#ea8f92')
    return p
@option
def kohada(e, mood, top, R):
    at = (-.50, 0., .50); over = drape(taper=.26, long=1.05, thick=.08)
    def gap(m, x, y):
        k = None
        for c in at: q = near(m, plus(m, plus(m, x, y, .7), -c), .075); k = q if k is None else m.math('MAXIMUM', k, q)
        return m.math('MULTIPLY', k, m.math('LESS_THAN', m.math('ABSOLUTE', plus(m, y, .08)), .30))
    nigiri(e, mood, R); lay(e, carve(over, [lambda x, y, c=c: np.where(np.abs(y + .08) < .30, x + y * .7 - c, 9.) for c in at], .055, .07), top(fish('kob', '#dfe6ee', silver(gap), metal=.12, rough=.42, sss=0.)))
def tex(m, kind, vec, scale, **kw): t = m.add(kind, i_Scale=scale, **kw); m.link(vec, t.inputs['Vector']); return t.outputs['Distance'] if kind.endswith('Voronoi') else t.outputs[0]
def vec(m, a, b, c=None):
    v = m.add('ShaderNodeCombineXYZ')
    for k, q in enumerate((a, b, c)):
        if q is not None: m.link(q, v.inputs[k])
    return v.outputs[0]
def lay_deep(e, fn, mat, step=.014, **paint):
    """Like lay, and gives the material some numbers of its own at every point, each worked out by paint."""
    o = solid('slice', fn, (-1.5, -1., .1), (1.5, 1., 1.6), mat, step, e, 1); n = len(o.data.vertices); co = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    for k, f in paint.items(): a = o.data.attributes.new(k, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.clip(f(*co.T), 0, 1).astype(np.float32))
    return o
def attr(m, k): return m.add('ShaderNodeAttribute', attribute_name=k).outputs['Fac']
def half(x, y, s):
    """One half of the scallop: how far out along it a point is, and how deep in one of the lines fanning from the hinge."""
    X = x * s; Y = .32 - y; r = np.hypot(X, Y); u = np.arctan2(Y, X) - .22 * (r - .6); g = np.zeros_like(x)
    for c, a, b in ((.20, .50, 1.05), (.48, .46, 1.12), (.76, .46, 1.12), (1.04, .50, 1.02)): g = np.maximum(g, np.exp(-((u - c) * r / .015) ** 2) * np.clip((r - a) / .14, 0, 1) * np.clip((b - r) / .16, 0, 1))
    return g
def butterfly(x, y, z):
    s = np.full_like(x, 9.)
    for k in (-1, 1):
        X = x * k - .465; Y = y - .01; q = sup(X, Y, z - 1.0 + .30 * np.clip(X, 0, 1) ** 2 + .34 * np.clip(-Y - .18, 0, 1) ** 1.5, (0, 0, 0), (.60, .62, .225), 2.3); s = smin(s, q + .014 * half(x, y, k) * (x * k > 0), .022)
    return s
@option
def hotate(e, mood, top, R):
    m = Mat('hotate', '#fbe8d0', rough=.46, coat=.10, coat_rough=.35, sss=.35, sss_r=(1, .80, .60)); (x, y, z), co = m.xyz(); c = m.mix(mask(m, tex(m, 'ShaderNodeTexNoise', co, 1.7, i_Detail=2.), .35, .7), '#f9e0c0', '#fdf0de')
    m.color(m.mix(m.math('MULTIPLY', attr(m, 'line'), .6), c, '#e3b283')); m.bump(tex(m, 'ShaderNodeTexNoise', co, 26., i_Detail=3.), .10, .02)
    nub = Mat('nub', '#fdebdc', rough=.5, coat=.08, sss=.5, sss_r=(1, .7, .5)); nub.bump(tex(nub, 'ShaderNodeTexNoise', nub.xyz()[1], 14., i_Detail=3.), .2, .03)
    nigiri(e, mood, R); lay_deep(e, butterfly, top(m), line=lambda x, y, z: np.maximum(half(x, y, 1) * (x > 0), half(x, y, -1) * (x < 0)) + np.exp(-(x / .022) ** 2) * .8)
    solid('nub', lambda x, y, z: sup(x / (1 + .5 * y), y, z + .10 * y, (0, .06, 1.13), (.15, .34, .145), 4.), (-.3, -.4, .8), (.3, .6, 1.5), top(nub), .014, e, 2); return 1.27, .56
def wavy(m, x, y, z, n):
    s = m.math('MULTIPLY', m.math('SINE', m.math('MULTIPLY', x, 15.)), .05); return m.mix(mask(m, plus(m, oval(m, x, y, 1.03, .60), s), .86, .93), m.mix(near(m, plus(m, m.math('MULTIPLY', m.math('SINE', m.math('MULTIPLY', x, 15.)), .04), y), .05), '#fffaf5', '#ffdcd6'), '#9c2450')
@option
def tako(e, mood, top, R):
    nigiri(e, mood, R); over = drape(thick=.085, wave=.11); lay(e, lambda x, y, z: over(x, y * (1 + .07 * np.sin(x * 15)), z), top(fish('ta', '#fffaf5', wavy)))
SEG = [(-.93, .80, .25, .38, .165), (-.68, .915, .28, .49, .225), (-.37, .985, .29, .53, .255), (-.04, 1.01, .29, .53, .265), (.28, .98, .275, .49, .25), (.57, .91, .25, .42, .215), (.82, .825, .22, .31, .165), (.99, .765, .16, .19, .115)]      # Where, how high, and how long, wide and tall.
def rings(x, y, z):
    """How far each segment of the shrimp is. They lean, and each tucks under the one before."""
    out = []
    for i, (cx, cz, a, b, c) in enumerate(SEG):
        t = -.62 + i * .20; X, Z = x - cx, z - cz; X = X + .16 * np.clip(-y, -.6, .6); U, W = X * math.cos(t) - Z * math.sin(t), X * math.sin(t) + Z * math.cos(t); out.append(sup(U, y, W, (0, .02, 0), (a, b, c), 2.25))
    return out
def runs(x, y, z):
    """Sauce over the back, with drips down the front."""
    low = 1.13 - .20 * (x + .05) ** 2
    for cx, w_, d in ((-.62, .075, .13), (-.29, .07, .24), (.07, .07, .33), (.40, .065, .14)): low = low - d * np.exp(-((x - cx) / w_) ** 4)
    return np.clip((z - low) / .035, 0, 1) * np.clip((.74 - np.abs(x + .04)) / .12, 0, 1) * np.clip((.42 - y) / .1, 0, 1)
def prawn(x, y, z):
    s = np.full_like(x, 9.)
    for q in rings(x, y, z): s = smin(s, q, .035)
    return s - .010 * runs(x, y, z)
def gaps(x, y, z, w_): q = np.sort(np.stack(rings(x, y, z)), 0); return np.exp(-((q[1] - q[0]) / w_) ** 2)
@option
def ebi(e, mood, top, R):
    m = Mat('ebi', '#fbf1ea', sss=.6, sss_r=(.9, .86, .80), coat=.45, coat_rough=.08, rough=.24); (x, y, z), co = m.xyz(); n = tex(m, 'ShaderNodeTexNoise', co, 3.2, i_Detail=3.); m.b.inputs['Transmission Weight'].default_value = .08
    c = m.mix(mask(m, n, .36, .66), '#ebe3dc', '#fbfdf8'); c = m.mix(mask(m, m.math('ADD', x, m.math('MULTIPLY', m.math('SUBTRACT', n, .5), .3)), .62, .98), c, '#f58a66')      # Milky, and only the tail end has colour.
    broken = mask(m, tex(m, 'ShaderNodeTexNoise', co, 7., i_Detail=3.), .40, .56); c = m.mix(m.math('MULTIPLY', attr(m, 'gap'), .20), c, '#f3b8a4'); c = m.mix(m.math('MULTIPLY', m.math('MULTIPLY', attr(m, 'vein'), broken), .85), c, '#e2562c')
    fine = tex(m, 'ShaderNodeTexNoise', vec(m, m.math('MULTIPLY', x, 4.5), m.math('MULTIPLY', y, 1.3), z), 6., i_Detail=4., i_Distortion=1.2); thin = m.math('SUBTRACT', 1., mask(m, m.math('ABSOLUTE', m.math('SUBTRACT', fine, .5)), .004, .022))
    c = m.mix(m.math('MULTIPLY', m.math('MULTIPLY', thin, m.math('MULTIPLY', broken, mask(m, z, .84, .98))), .50), c, '#ee7a50'); m.color(m.mix(m.math('MULTIPLY', attr(m, 'sauce'), .34), c, '#d8901e'))
    m.bump(m.math('ADD', fine, m.math('MULTIPLY', tex(m, 'ShaderNodeTexNoise', co, 16., i_Detail=2.), .6)), .22, .035)
    nigiri(e, mood, R); lay_deep(e, prawn, top(m), sauce=runs, gap=lambda *c: gaps(*c, .05), vein=lambda *c: gaps(*c, .013))
    f = Mat('fan', '#e8401c', rough=.24, coat=.5, sss=.4, sss_r=(1, .35, .2)); (x, y, z), _ = f.xyz(); f.color(f.mix(mask(f, f.math('MULTIPLY', x, 1.5), .05, .8), '#ffb398', '#d8300f'))
    for ry, rz, k in ((.50, .30, .70), (.72, .06, .82), (.98, -.18, .90), (1.22, -.48, .84)):
        g = empty('fan', (1.03, -.02, .745)); g.rotation_euler = (.35, ry, rz); g.parent = e
        solid('feather', lambda x, y, z: ell(x, y, z, (.30 * k, 0, 0), (.31 * k, .080, .050)) - .003 * np.cos(y * 70) * np.clip(x * 4, 0, 1), (-.1, -.16, -.12), (.72, .16, .12), top(f), .009, g, 1)
    blob((1.06, -.04, .745), (.065, .085, .07), top(f), e)
    if mood != 'evil':
        rr = random.Random(9); pale = Mat('pale leek', '#e6e07a', rough=.35, coat=.4, sss=.3)
        for i in range(17):
            a, q = rr.uniform(0, 6.3), rr.random() ** .7; x, y, t = -.06 + q * .19 * math.cos(a), -.06 + q * .12 * math.sin(a), rr.uniform(0, 3.1); z = 1.285 + .11 * (1 - q); d = .065
            tube([(x - d * math.cos(t), y - d * math.sin(t), z - .02), (x, y, z + .035), (x + d * math.cos(t), y + d * math.sin(t), z - .015)], .021, pale if q < .62 else leek, e)
    return 1.30, .56
def legs(rows, x0=-.86, x1=.92, r0=.20, r1=.285, r2=.16):
    def f(x, y, z):
        s = np.full_like(x, 9.); T_ = np.linspace(0, 1, 7)
        for cy, d, k, dz in rows:
            P = [(x0 + (x1 - x0) * t + d, cy, .87 + .11 * math.sin(math.pi * t) + dz) for t in T_]; W = [k * (r0 + (r1 - r0) * math.sin(math.pi * min(t * 1.1, 1)) if t < .45 else r2 + (r1 - r2) * math.sin(math.pi * (1.45 - t) / 2 / 1.0 * 1.0) ** 1.6) for t in T_]; q = np.full_like(x, 9.)
            for a, b, ra, rb in zip(P, P[1:], W, W[1:]): q = smin(q, capsule(x, y, z, a, b, ra, rb), .05)
            s = np.minimum(s, q - .004 * np.sin(np.arctan2(z - .93 - dz, y - cy) * 22))
        return s
    return f
def redtop(lo=.50, hi=.64):
    def p(m, x, y, z, n): return m.mix(mask(m, plus(m, plus(m, z, -.5), m.math('SUBTRACT', n(1.6, 24, 3.), .5), .42), lo, hi), m.mix(n(2, 20), '#fff8f0', '#ffe0d0'), m.mix(n(2, 26), '#e8452c', '#ff8a66'))
    return p
@option
def crab(e, mood, top, R): over = legs([(-.36, .05, .78, 0), (.0, -.05, .82, .08), (.34, .04, .78, .02)]); nigiri(e, mood, R); lay(e, over, top(fish('cc', '#fff1e6', redtop()))); belt(e, top, over, .11); return 1.24, .56
# ---------- eel: a smooth dark glaze, thinning to gold and then the pale cut flesh along the front, with the skin just showing under it
def lip(x, y): return .70 - .16 * np.clip(np.abs(x) - .45, 0, 1) - .28 * np.clip(y + .1, -.2, .3)
def sag(x): return .22 * np.clip(-x - .45, 0, 1) ** 1.5 + .30 * np.clip(x - .60, 0, 1) ** 1.6
def fillet():
    over = drape(long=1.0, thick=.115, taper=.34, front=.70, wave=.05)
    return lambda x, y, z: over(x, y, z + sag(x)) + .030 * np.exp(-((y - .06 + .05 * np.sin(x * 2.2)) / .045) ** 2) + .010 * np.sin(x * 9 + 2 * y) * np.clip(-y, 0, .5)
def eel_mat():
    m = Mat('unagi', '#6a200a', rough=.30, coat=.45, coat_rough=.12, sss=.10, sss_r=(1, .4, .15)); (x, y, z), co = m.xyz(); up = attr(m, 'up'); cloud = tex(m, 'ShaderNodeTexNoise', co, 2.4, i_Detail=4.)
    grain_ = tex(m, 'ShaderNodeTexNoise', vec(m, m.math('ADD', x, m.math('MULTIPLY', z, -.35)), m.math('MULTIPLY', y, .1), m.math('MULTIPLY', z, .12)), 17., i_Detail=3.)
    v = m.math('ADD', up, m.math('ADD', m.math('MULTIPLY', m.math('SUBTRACT', cloud, .5), .22), m.math('MULTIPLY', m.math('SUBTRACT', grain_, .5), .16)))
    c = m.ramp(v, [(.10, '#f6e6c2'), (.26, '#edc98c'), (.38, '#d1822c'), (.52, '#a04410'), (.72, '#6c200a'), (1., '#481206')])
    c = m.mix(m.math('MULTIPLY', m.math('MULTIPLY', mask(m, grain_, .52, .66), m.math('SUBTRACT', 1., mask(m, up, .22, .40))), .55), c, '#c08a4c')
    fleck = m.math('MULTIPLY', mask(m, tex(m, 'ShaderNodeTexNoise', co, 24., i_Detail=2.), .54, .62), attr(m, 'patch')); c = m.mix(m.math('MULTIPLY', fleck, .85), c, '#e09a34'); m.color(m.mix(attr(m, 'skin'), c, '#26261f'))
    m.bump(m.math('ADD', m.math('MULTIPLY', tex(m, 'ShaderNodeTexNoise', co, 13., i_Detail=3.), 1.), m.math('MULTIPLY', grain_, .5)), .24, .04); return m
@option
def unagi(e, mood, top, R):
    nigiri(e, mood, R); over = fillet(); h = lambda x, y, z: z + sag(x) - lip(x, y)
    lay_deep(e, over, top(eel_mat()), up=lambda x, y, z: h(x, y, z) / .42 + .34 * np.clip(x + .15, 0, .7) + .9 * np.clip(y + .42, 0, 1), skin=lambda x, y, z: np.clip((.050 - h(x, y, z)) / .02, 0, 1) * np.clip((.35 - x) / .3, 0, 1), patch=lambda x, y, z: np.exp(-((x - .60) / .22) ** 2 - ((h(x, y, z) - .24) / .09) ** 2) * (y < .1))
    belt(e, top, over, .15)
    if mood != 'evil':
        rr = random.Random(12); at = []
        while len(at) < 17:
            x, y = rr.uniform(-.66, .62), rr.uniform(-.30, .34)
            if min([9] + [math.hypot(x - a, y - b) for a, b in at]) > .13: at.append((x, y))
        for x, y in at:      # Dropped straight down on to the glaze, or the seaweed.
            z = np.arange(1.5, .6, -.004); d = over(np.full_like(z, x), np.full_like(z, y), z) - (.03 if abs(x) < .15 else 0); blob((x, y, float(z[np.argmax(d < 0)]) + .008), (.046, .030, .020), seed, e, (0, 0, rr.uniform(0, 3)))
def cup(e, mood, top):
    rim_ = lambda x, y: .88 + .05 * np.clip(y, -.5, .5) / .5 + .02 * np.sin(x * 4 + 1)
    solid('gun', lambda x, y, z: smax(smax(sup(x, y, z, (0, 0, .50), (.82, .56, .54), 4.2), z - rim_(x, y), .02), -smax(sup(x, y, z, (0, 0, 1.0), (.755, .495, .40), 4.2), .60 - z, .02), .02), (-1, -.8, -.1), (1, .8, 1.2), top(nori), .015, e, 2); face(e, mood, -.565, .40, pale=mood != 'evil')
def roeish(name, light, deep, dark):
    m = Mat(name, light, rough=.48, coat=.14, coat_rough=.3, sss=.45, sss_r=(1, .45, .1)); c = m.add('ShaderNodeTexCoord'); v = m.add('ShaderNodeTexVoronoi', i_Scale=34.); m.link(c.outputs['Object'], v.inputs['Vector']); m.bump(m.math('SUBTRACT', 1., v.outputs['Distance']), .75, .035)
    n = m.add('ShaderNodeTexNoise', i_Scale=3.4, i_Detail=3.); m.link(c.outputs['Object'], n.inputs['Vector']); g = m.add('ShaderNodeAttribute', attribute_name='deep')
    m.color(m.mix(g.outputs['Fac'], m.mix(mask(m, n.outputs[0], .35, .7), light, deep), dark)); return m
LOBES = [(.52, .06, -.02, .27, -.62), (.22, .0, .05, .30, -.66), (-.12, -.04, .10, .31, -.58), (-.46, .0, .06, .28, -.66)]
def urchins(e, mat, lobes=LOBES, lift=0.):
    """Each tongue leans on the next, with a crease along its back."""
    def one(cx, cy, dz, r, turn):
        c, d = math.cos(turn), math.sin(turn)
        def f(x, y, z):
            X = (x - cx) * c + (y - cy) * d; Y = -(x - cx) * d + (y - cy) * c; Z = z - .89 - dz - lift + .55 * Y * Y; w_ = r * (1 - .35 * np.clip(Y / .5, -1, 1) ** 2 - .10 * Y)
            return (np.sqrt((X / w_) ** 2 + (Y / .50) ** 2 + (Z / (r * .86)) ** 2) - 1) * r * .8 + .024 * np.exp(-(X / .034) ** 2) * (Z > 0) + .008 * np.sin(Y * 23 + X * 9)
        return f
    for q in lobes:
        o = solid('uni', one(*q), (-1.2, -.8, .4), (1.2, .85, 1.6), mat, .015, e, 1); cx, cy, dz, r, turn = q; n = len(o.data.vertices); co = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        X = (co[:, 0] - cx) * math.cos(turn) + (co[:, 1] - cy) * math.sin(turn); deep = np.clip(np.exp(-(X / .035) ** 2) * .5 + np.clip((np.abs(X) / r - .74) / .3, 0, 1) * .55, 0, 1); a = o.data.attributes.new('deep', 'FLOAT', 'POINT'); a.data.foreach_set('value', deep.astype(np.float32))
@option
def uni(e, mood, top, R): cup(e, mood, top); urchins(e, top(roeish('ua1', '#f0a52c', '#e08a18', '#a8500a'))); return 1.3, .56
@option
def ikura(e, mood, top, R):
    """The same seaweed cup as the uni, heaped with clear orange beads, each with a darker heart."""
    m = Mat('ikura', '#ff5a0c', rough=.07, coat=.6, coat_rough=.05, sss=.55, sss_r=(1, .28, .04)); (x, y, z), co = m.xyz(); w_ = m.add('ShaderNodeLayerWeight'); w_.inputs['Blend'].default_value = .35
    m.color(m.mix(mask(m, w_.outputs['Facing'], .02, .60), '#e02c04', '#ff8420')); m.b.inputs['Transmission Weight'].default_value = .22
    cup(e, mood, top); rr = random.Random(2); solid('bed', lambda x, y, z: sup(x, y, z, (0, 0, .66), (.77, .51, .20), 3.2), (-1, -.8, .4), (1, .8, 1.1), R, .02, e)
    def bead(x, y, z): r = rr.uniform(.092, .106); blob((x + rr.uniform(-.012, .012), y + rr.uniform(-.012, .012), z + rr.uniform(-.015, .02)), (r,) * 3, top(m), e)
    square = lambda a: (abs(math.cos(a)) ** 4 + abs(math.sin(a)) ** 4) ** -.25      # The cup's opening has corners, so the eggs go out to them.
    edge = [(.675 * square(a) * math.cos(a), .455 * square(a) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 721)]; far = np.cumsum([0] + [math.dist(p, q) for p, q in zip(edge, edge[1:])])
    for t in np.linspace(0, far[-1], 28)[:-1]: bead(*edge[int(np.searchsorted(far, t))], .865)      # All the way round, against the seaweed.
    for n, wide, deep, z, dome in ((74, .60, .36, .925, .06), (46, .50, .29, 1.03, .10), (12, .24, .14, 1.16, .05)):      # Three layers, each smaller than the one below.
        for i in range(n): a, q = i * 2.39996 + z * 9, math.sqrt((i + .5) / n); k = 1 + (square(a) - 1) * q; bead(q * wide * k * math.cos(a), q * deep * k * math.sin(a), z + dome * (1 - q * q))
    return 1.34, .56
@option
def hokkigai(e, mood, top, R):
    def p(m, x, y, z, n): return m.mix(mask(m, plus(m, m.math('MULTIPLY', plus(m, x, 1.), .5), m.math('SUBTRACT', n(5, 5), .5), .22), .44, .74), '#fff0e2', m.mix(mask(m, m.math('MULTIPLY', plus(m, x, 1.), .5), .6, 1.), '#f58a78', '#d92a34'))
    nigiri(e, mood, R); over = drape(long=1.06, thick=.085, taper=.42, wave=.05); lay(e, carve(lambda x, y, z: over(x, y, z) - .012 * np.sin(np.arctan2(y + .05, 1.5 - x) * 40), [lambda x, y: np.where(x < .5, y + .05, 9.)], .02, .05), top(fish('hk', '#fff0e2', p)))
def squid_mat():
    """Milky white and a little see-through, with a fine silky grain running along it."""
    m = Mat('ik', '#f7fbfd', rough=.34, coat=.18, coat_rough=.2, sss=.45, sss_r=(.7, .85, 1.)); (x, y, z), co = m.xyz(); silk = tex(m, 'ShaderNodeTexNoise', vec(m, m.math('MULTIPLY', x, .22), y, z), 26., i_Detail=3.); peb = tex(m, 'ShaderNodeTexVoronoi', co, 30.); cloud = tex(m, 'ShaderNodeTexNoise', co, 3., i_Detail=2.)
    m.color(m.mix(mask(m, cloud, .36, .68), '#e3ebf0', '#ffffff')); m.bump(m.math('ADD', m.math('MULTIPLY', silk, .7), m.math('MULTIPLY', peb, -.35)), .5, .04); return m
@option
def ika(e, mood, top, R):
    over = drape(long=1.0, thick=.085, wave=.04); nigiri(e, mood, R)
    lay(e, carve(over, [lambda x, y, c=c, s=s: x + y * s - c for c in np.arange(-1.3, 1.4, .19) for s in (.75, -.75)], .017, .045), top(squid_mat()))
    if mood != 'evil': shiso(e, .42, .95)
def piece(kind, mood, parent=None):
    bad = mood == 'evil'; e = empty('piece', (0, 0, 0)); R = green if bad else rice; top = lambda m: green if bad else m; hx, h = .56, 1.10
    if kind in EXTRA: h, hx = EXTRA[kind](e, mood, top, R)
    elif kind == 'tamago':
        slab_ = lambda x, y, z: sup(x, y, z, (0, .04, .93), (.98, .56, .18), 5.); nigiri(e, mood, R); solid('egg', slab_, (-1.2, -.8, .4), (1.2, .8, 1.2), top(egg), parent=e); belt(e, top, slab_, .15)
    else:
        mat, how = SLICE[kind]; nigiri(e, mood, R); solid('slice', drape(**how), (-1.4, -.95, .1), (1.4, .95, 1.4), top(mat), parent=e)
        if kind == 'aji' and not bad: garnish(e, 15, 9)
    if bad:   # A curl of wasabi for a crown, and little horns.
        solid('curl', lambda x, y, z: smin(smin(ell(x, y, z, (0, 0, h), (.34, .28, .17)), ell(x, y, z, (.02, 0, h + .17), (.22, .19, .14)), .08), capsule(x, y, z, (.02, 0, h + .25), (.12, 0, h + .46), .10, .02), .08), (-.5, -.5, h - .3), (.5, .5, h + .6), green, .015, e)
        for s in (-1, 1): tube([(s * hx, 0, h - .20), (s * (hx + .12), 0, h + .02), (s * (hx + .10), -.02, h + .22)], .05, Mat('horn', '#e8f7b0', rough=.2, coat=1.), e)
    e.rotation_euler = (-.52, 0, 0)
    if parent: e.parent = parent
    return e

# ---------- the chef
fur = Mat('fur', '#fffaf2', rough=.5, coat=.2, sss=.3, sss_r=(1, .8, .7)); pink = Mat('pink', '#ff9fb2', rough=.5, sss=.3); band = Mat('band', '#e8304a', rough=.6)
orange = Mat('patch', '#ffa347', rough=.5, coat=.2, sss=.3); coatm = Mat('coat', '#2b4fae', rough=.7)
fxyz, _c = fur.xyz(); patch = fur.math('SQRT', fur.math('ADD', fur.math('ADD', fur.math('POWER', fur.math('SUBTRACT', fxyz[0], .62), 2.), fur.math('POWER', fur.math('ADD', fxyz[1], .25), 2.)), fur.math('POWER', fur.math('SUBTRACT', fxyz[2], 1.62), 2.)))
fur.color(fur.mix(fur.ramp(patch, [(.42, '#ffffff'), (.47, '#000000')]), '#fffaf2', '#ffab52'))
def chef(mood):
    e = empty('chef', (0, -.38, .10)); e.rotation_euler = (-.42, 0, 0); e.scale = (.72,) * 3
    head = lambda x, y, z: smin(ell(x, y, z, (0, 0, 1.18), (.98, .80, .76)), smin(capsule(np.abs(x), y, z, (.55, .05, 1.65), (.74, .08, 2.02), .27, .07), ell(np.abs(x), y, z, (.32, -.62, 1.0), (.26, .22, .19)), .05), .10)
    solid('head', head, (-1.3, -1.1, .2), (1.3, 1.1, 2.3), fur, .022, e)
    for s in (-1, 1): blob((s * .665, -.14, 1.80), (.13, .06, .19), pink, e, (.2, s * .45, 0))
    solid('coat', lambda x, y, z: ell(x, y, z, (0, .1, .25), (1.02, .86, .62)), (-1.2, -1., -.3), (1.2, 1.2, 1.), coatm, .03, e)
    for s in (-1, 1): solid('paw', lambda x, y, z: ell(x, y, z, (s * .62, -1.0, .52), (.27, .24, .20)), (s * .62 - .4, -1.4, .2), (s * .62 + .4, -.6, .9), fur, .02, e)
    t = [(1.0 * math.cos(a) * .985, .81 * math.sin(a), 1.52 + .02 * math.sin(a * 6)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    tube([(x * .93, y * .93, z) for x, y, z in t], .085, band, e, True)
    blob((0, -.80, 1.55), (.13, .09, .12), band, e); 
    for s in (-1, 1): blob((s * .20, -.82, 1.66), (.20, .05, .085), band, e, (0, s * -.6, 0))
    Y = -.90
    if mood == 'happy':
        for s in (-1, 1): tube([(s * .40 - .15, Y + .10, 1.17), (s * .40 - .07, Y - .0, 1.30), (s * .40 + .07, Y - .0, 1.30), (s * .40 + .15, Y + .10, 1.17)], .034, ink, e)
    elif mood == 'peek':
        for s in (-1, 1): blob((s * .40, Y + .04, 1.22), (.145, .07, .17), ink, e); blob((s * .40 - .045, Y - .02, 1.29), (.052, .03, .06), white, e); blob((s * .40 + .05, Y - .015, 1.17), (.025, .02, .028), white, e)
    else:
        for s in (-1, 1):
            tube([(s * .53, Y + .10, 1.33), (s * .40, Y + .0, 1.22), (s * .26, Y - .03, 1.21)], .036, ink, e); tube([(s * .53, Y + .10, 1.11), (s * .40, Y + .0, 1.20), (s * .26, Y - .03, 1.21)], .036, ink, e)
    blob((0, -.87, 1.10), (.065, .04, .045), pink, e)
    if mood == 'shock': blob((0, -.83, .90), (.15, .06, .15), mouthm, e)
    else:
        for s in (-1, 1): tube([(0, -.87, 1.05), (s * .05, -.88, .97), (s * .14, -.86, .97), (s * .19, -.84, 1.03)], .022, ink, e)
    for s in (-1, 1): blob((s * .66, Y + .30, 1.0), (.12, .05, .07), pink, e, (0, 0, s * .6))
    for s in (-1, 1):
        for dz in (.06, -.05): tube([(s * .60, -.62, 1.02 + dz), (s * .85, -.66, 1.03 + dz * 1.6), (s * 1.08, -.62, 1.05 + dz * 2.4)], .011, ink, e)
    return e

# ---------- the table
RINGS = ((13, 2.95, 0.), (7, 1.64, .5))      # How many, how far out, and how far round to start.
lacq = Mat('lacquer', '#b3182e', rough=.16, coat=1.); dark = Mat('dark', '#2a1016', rough=.2, coat=1.); goldm = Mat('gold', '#efc15a', rough=.2, metal=1.)
dish = [Mat('d' + c, c, rough=.12, coat=1.) for c in ('#bfe9e4', '#ffd0dc', '#fff0bf', '#cfd6ff')]
def spots3(): return [(q * math.cos(a), q * math.sin(a)) for n, q, o in RINGS for a in [math.radians(-90 + (i + .5 - o) * 360 / n) for i in range(n)]]
DISH_Z = .20
def table():
    v, f = lathe([(3.53, -.25), (3.64, -.12), (3.64, .04), (3.54, .12), (3.46, .08), (1.12, .06), (1.02, .12), (.90, .14), (1e-3, .14)], 160); obj('turn', v, f, lacq)
    for r, z in ((3.54, .115), (1.02, .115)): v, f = lathe([(r - .035, z - .01), (r, z + .03), (r + .035, z - .01)], 160); obj('g', v, f, goldm)
    for i, (x, y) in enumerate(spots3()):
        v, f = lathe([(1e-3, .06), (.30, .06), (.36, .07), (.56, .17), (.585, .185), (.56, .20), (.36, .115), (1e-3, .11)], 72); o = obj('dish', v, f, dish[(i + i // 12) % 4]); o.location = (x, y, .03); o.scale = (.92,) * 3
        v, f = lathe([(.565, .197), (.575, .207), (.588, .19)], 72); o = obj('rim', v, f, goldm); o.location = (x, y, .03); o.scale = (.92,) * 3
    wood = Mat('wood', rough=.35, coat=.3); (x, y, _), co = wood.xyz(); mp = wood.add('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.35, 2.6, 1); wood.link(co, mp.inputs[0])
    n = wood.add('ShaderNodeTexNoise', i_Scale=1.3, i_Detail=8., i_Distortion=.5); wood.link(mp.outputs[0], n.inputs['Vector']); wood.color(wood.ramp(n.outputs[0], [(.3, '#b07c4c'), (.5, '#d0a06c'), (.72, '#e8c390')])); wood.bump(n.outputs[0], .12, .02)
    for i in range(-7, 8):
        v = [(-20, -.99, 0), (20, -.99, 0), (20, .99, 0), (-20, .99, 0), (-20, -.99, -.3), (20, -.99, -.3), (20, .99, -.3), (-20, .99, -.3)]
        o = obj('board', v, [(0, 1, 2, 3), (0, 4, 5, 1), (3, 2, 6, 7)], wood, smooth=False); o.location = (i * 3.7 % 5, i * 2.0, -.25); b = o.modifiers.new('b', 'BEVEL'); b.width = .04; b.segments = 3
    # What a sushi counter has lying about, above and below.
    jade = Mat('jade', '#5fae9a', rough=.2, coat=1.); tea = Mat('tea', '#7fa03a', rough=.05, coat=1.); soy = Mat('soy', '#1d0a06', rough=.03, coat=1.); stick = Mat('stick', '#3b1220', rough=.2, coat=1.)
    def cup(x, y, s, m, liquid):
        v, f = lathe([(.36, 0), (.46, .06), (.54, .5), (.55, .9), (.50, .92), (.47, .85), (.45, .5), (.3, .3), (1e-3, .3)], 64); o = obj('cup', v, f, m); o.location = (x, y, -.25); o.scale = (s,) * 3
        v, f = lathe([(.47, .76), (1e-3, .76)], 48); o = obj('l', v, f, liquid); o.location = (x, y, -.25); o.scale = (s,) * 3
    cup(-2.2, 5.2, 1.15, jade, tea); cup(2.3, -5.1, 1.05, dish[1], tea)
    v, f = lathe([(1e-3, 0), (.7, 0), (.95, .22), (.92, .25), (.66, .08), (1e-3, .07)], 80); o = obj('sd', v, f, dish[3]); o.location = (1.9, 5.3, -.25); v, f = lathe([(.80, .15), (1e-3, .15)], 64); o = obj('soy', v, f, soy); o.location = (1.9, 5.3, -.25)
    for d in (0, .24):
        v, f = lathe([(.03, 0), (.075, 3.6), (.06, 3.66), (1e-3, 3.67)], 20); o = obj('ch', v, f, stick); o.location = (-2.9 + d * .2, -4.55 - d, -.12); o.rotation_euler = (0, math.radians(90), math.radians(-9 + d * 12))
    v, f = lathe([(1e-3, 0), (.2, .02), (.26, .12), (.2, .2), (1e-3, .22)], 40); o = obj('rest', v, f, dish[0]); o.location = (-2.3, -4.75, -.25); o.scale = (.8, 1.6, .8)
    petalm = Mat('sakura', '#ffc4d8', rough=.5, sss=.5, sss_r=(1, .5, .6)); pr = random.Random(8)
    for i in range(34):
        while True:
            x, y = pr.uniform(-4.3, 4.3), pr.uniform(-6.8, 7.6)
            if math.hypot(x, y) > 3.95: break
        o = blob((x, y, -.215), (.16, .10, .012), petalm, None, (pr.uniform(-.25, .25), pr.uniform(-.25, .25), pr.uniform(0, 6)))
def lights():
    area((-3.6, -4.6, 7.), (0, 0, .3), 3., '#ffe6c4', 850); area((5., 4.6, 4.6), (0, 0, .5), 2.4, '#ffc08a', 480); area((-5.4, 4., 4.), (0, 0, .5), 2.2, '#ffb0d0', 260, False); area((3.4, -6., 4.), (0, 0, .4), 4., '#dfe8ff', 190)
    w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#5c3440'); w.node_tree.nodes['Background'].inputs[1].default_value = .55
lights(); S.view_settings.exposure = 0; cam.dof.use_dof = False
LOOKAT, UP = Vector((0, .02, .25)), math.radians(56)
WIDE = 7.5
def main_cam(): aim(LOOKAT, UP, 15, WIDE)
def ground(z): o = obj('gr', [(-9, -9, z), (9, -9, z), (9, 9, z), (-9, 9, z)], [(0, 1, 2, 3)], Mat('gr')); o.is_shadow_catcher = True

if what == 'look':
    table(); chef('happy'); main_cam()
    for i, (x, y) in enumerate(spots3()): e = piece(KINDS[i * 7 % 20], 'sleep' if i % 4 else 'yum'); e.location = (x, y, DISH_Z - .04); e.scale = (.53,) * 3
    setup(.7, 48, crop=(-520, -620, 520, 620)); render('sushi-look')

import json
from bpy_extras.object_utils import world_to_camera_view
SMALL, ACROSS, MID = .53, 2.95, Vector((0, .02, .62))      # A piece's size on the table, and what its own picture shows.
CAT = (-140, -175, 140, 145)
if what == 'plate':
    table(); main_cam(); setup(HI, 80); bpy.context.view_layer.update(); at = []
    for x, y in spots3():
        q = world_to_camera_view(S, C, Vector((x, y, DISH_Z - .04)) + MID * SMALL); at.append([round((q.x - .5) * UNIT_W, 1), round((.5 - q.y) * UNIT_H, 1)])
    json.dump({'at': at, 'size': round(ACROSS * SMALL / WIDE * 1000, 1), 'kinds': KINDS, 'cat': [(CAT[0] + CAT[2]) / 2, (CAT[1] + CAT[3]) / 2]}, open(os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'), 'sushi-spots.json'), 'w'))
    render('sushi')
if what == 'cat':
    for m in ('happy', 'peek', 'shock'):
        table(); c = chef(m); main_cam(); setup(HI, 64, crop=CAT); render('cat-' + m)
        for o in list(col.objects):
            if o is not C and o.type != 'LIGHT': bpy.data.objects.remove(o)
if what == 'bits':
    for k in KINDS[int(sys.argv[2])::int(sys.argv[3])]:
        if sys.argv[4:] and k not in sys.argv[4:]: continue
        for m in ('sleep', 'yum', 'evil'):
            e = piece(k, m); ground(0); aim(MID, UP, 15, ACROSS); setup(1. if m == 'evil' else .72, 48, True, (-500, -500, 500, 500)); render(f'bit-{k}-{m}')
            for o in list(col.objects):
                if o is not C and o.type != 'LIGHT': bpy.data.objects.remove(o)
if what == 'try':
    for k in sys.argv[2:]: e = piece(k, 'yum' if k == 'hotate' else 'sleep'); ground(0); aim(MID, UP, 15, ACROSS); setup(.7, 40, True, (-500, -500, 500, 500)); render('try-' + k)
if what == 'goo':
    r = random.Random(5); rays = [(a + r.uniform(-.14, .14), r.uniform(1.5, 2.45), r.uniform(.15, .30)) for a in np.linspace(0, 2 * math.pi, 15, endpoint=False)]
    drops = [(r.uniform(0, 6.3), r.uniform(2.5, 3.2), r.uniform(.07, .19)) for _ in range(18)]
    def goo(x, y, z):
        s = ell(x, y, z, (0, 0, 0), (1.55, 1.5, .52))
        for a, q, w_ in rays:
            c, d = math.cos(a), math.sin(a); s = smin(s, capsule(x, y, z * 1.25, (0, 0, 0), (c * q, d * q, 0), .5, w_ * .55), .22); s = smin(s, ell(x, y, z, (c * q, d * q, 0), (w_ * 1.25, w_ * 1.25, w_)), .10)
        for a, q, w_ in drops: s = np.minimum(s, ell(x, y, z, (math.cos(a) * q, math.sin(a) * q, 0), (w_, w_, w_ * .7)))
        return s
    solid('goo', goo, (-3.5, -3.5, -.1), (3.5, 3.5, .8), green, .03); green.b.inputs['Roughness'].default_value = .2; green.b.inputs['Coat Weight'].default_value = 1.
    aim((0, 0, 0), math.radians(89), 15, 7.0); setup(1., 64, True, (-500, -500, 500, 500)); render('goo')
if what == 'menu':
    ground(0)
    v, f = lathe([(1e-3, .0), (1.5, 0), (2.4, .22), (2.48, .27), (2.4, .31), (1.5, .11), (1e-3, .10)], 120); obj('dish', v, f, dish[1]); v, f = lathe([(2.42, .30), (2.45, .33), (2.49, .28)], 120); obj('rim', v, f, goldm)
    for k, m, x, y, s in (('salmon', 'yum', -.95, -.35, 1.12), ('ebi', 'sleep', .98, .62, 1.0), ('ikura', 'yum', 1.0, -1.15, .8)): e = piece(k, m); e.location = (x, y, .10); e.scale = (s,) * 3
    aim((0, .05, .5), math.radians(48), 15, 5.7); setup(1., 80, True, (-500, -500, 500, 500)); render('menu-sushi')
