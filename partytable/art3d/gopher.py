"""Gopher Garden's pictures. gopher.py [quick] [cats gopher mound heap bg menu pack] [colour numbers]; no names means all of them."""
import sys, os
args = sys.argv[1:]; quick = 'quick' in args
WANT = [a for a in args if a != 'quick' and not a.isdigit()]; ONLY = [int(a) for a in args if a.isdigit()]
sys.argv[1:] = ['none']
import cats as C_
from cats import *
import json
HERE = os.path.dirname(os.path.abspath(__file__))
ALL = ['cats', 'gopher', 'mound', 'heap', 'bg', 'menu', 'pack']
cam.dof.use_dof = False

def fresh():
    for o in list(col.objects):
        if o is not C: bpy.data.objects.remove(o)
def lamps(k=1.):
    area((-5, -6, 9), (0, 0, 1), 4., '#ffe9cc', 1100 * k); area((7, -2, 4), (0, 0, 1), 3., '#ffb98a', 330 * k)
    area((-5, 6, 6), (0, 0, 1), 3., '#c9a4ff', 600 * k); area((5, 6, 5), (0, 0, 1), 3., '#8fd8ff', 600 * k)
    w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#ffe6d8'); w.node_tree.nodes['Background'].inputs[1].default_value = .55
def shot(name, px, spp=64):
    setup((px // 2 if quick else px) / 1000, 24 if quick else spp, True, (-500, -500, 500, 500)); S.view_settings.exposure = 0; render('gopher-' + name)
def box(at, r, mat, p=4., parent=None, step=.035, smooth=3):
    lo = [at[i] - r[i] - .1 for i in range(3)]; hi = [at[i] + r[i] + .1 for i in range(3)]
    return solid('box', lambda x, y, z: sup(x, y, z, at, r, p), lo, hi, mat, step, parent, smooth)
def ring(r, z, thick, mat, parent=None): return tube([(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], thick, mat, parent, True)
def turned(prof, mat, parent=None, n=72): v, f = lathe(prof, n); o = obj('l', v, f, mat); o.parent = parent; return o

def wood(name, a, b, c):
    m = Mat(name, rough=.34, coat=.45, coat_rough=.2); (x, y, z), co = m.xyz()
    mp = m.add('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.2, 2.2, .22); m.link(co, mp.inputs[0])
    n = m.add('ShaderNodeTexNoise', i_Scale=3., i_Detail=4., i_Distortion=.8); m.link(mp.outputs[0], n.inputs['Vector'])
    m.color(m.ramp(n.outputs[0], [(.3, a), (.5, b), (.72, c)])); m.bump(n.outputs[0], .12, .03); return m
oak = wood('oak', '#8a4a1e', '#c27a34', '#eeb262')
dark = Mat('inside', '#3a1f10', rough=.7)
brine = Mat('brine', '#9fbf3a', rough=.06, coat=1.)
pickle = Mat('pickle', '#5f8f24', rough=.28, coat=.7, sss=.25, sss_r=(.5, 1, .2)); pn = pickle.add('ShaderNodeTexNoise', i_Scale=9.); pickle.bump(pn.outputs[0], .25, .05)
wart = Mat('wart', '#86b53a', rough=.3, coat=.7)
cream = Mat('card', '#fff3d6', rough=.45, coat=.3)
orange = Mat('carrot', '#ff7a14', rough=.38, coat=.45, sss=.3, sss_r=(1, .4, .1)); groove = Mat('groove', '#c9500a', rough=.5)
frond = Mat('frond', '#3f9e34', rough=.45, coat=.3, sss=.2, sss_r=(.4, 1, .2))

def gherkin(at, length, r, parent, turn=(0, 0, 0), looks=False):
    """A warty pickle, standing along z until turned."""
    g = empty('pickle', (0, 0, 0)); g.parent = parent; g.location = at; g.rotation_euler = turn; h = length / 2
    solid('gherkin', lambda x, y, z: capsule(x, y, z, (0, 0, -h + r), (r * .25, 0, h - r), r, r * .92), (-r * 1.6, -r * 1.3, -h - .1), (r * 1.8, r * 1.3, h + .1), pickle, r / 9, g)
    q = random.Random(3)
    for i in range(22):
        z = q.uniform(-h + r, h - r); a = q.uniform(0, 6.3)
        if looks and math.sin(a) < -.2 and abs(z) < h * .5: continue
        blob((r * .97 * math.cos(a), r * .97 * math.sin(a), z), (r * .16,) * 3, wart, g)
    if looks:
        for s in (-1, 1):
            blob((s * r * .42, -r * .96, r * .35), (r * .2, r * .1, r * .24), ink, g); blob((s * r * .42 - r * .06, -r * 1.07, r * .44), (r * .07, r * .03, r * .08), white, g)
            blob((s * r * .66, -r * .86, r * .0), (r * .2, r * .06, r * .12), blush, g)
        tube([(-r * .26, -r * 1.0, r * .02), (0, -r * 1.06, -r * .12), (r * .26, -r * 1.0, r * .02)], r * .07, ink, g)
    return g
def carrot(at, length, r, parent, turn=(0, 0, 0), bitten=False):
    """Point down along -z until turned; the leaves at the top."""
    g = empty('carrot', (0, 0, 0)); g.parent = parent; g.location = at; g.rotation_euler = turn
    lo = .45 if bitten else 0.
    prof = [(max(r * (k ** .62) * (1 - .03 * (math.sin(k * 40) > .9)), 1e-3), length * (k - .5)) for k in np.linspace(lo, 1, 30)] + [(r * .9, length * .53), (1e-3, length * .56)]
    if bitten: prof = [(1e-3, length * (lo - .5) + .02)] + prof
    turned(prof, orange, g, 32)
    for k in (.45, .62, .8): ring(r * k ** .62 * .985, length * (k - .5), r * .045, groove, g)
    for dx, dy, l in ((-.5, 0, .9), (0, .2, 1.15), (.5, -.1, .95), (.1, -.3, .8)):
        top = (dx * r * 2.4 * l, dy * r * 2, length * .55 + r * 2.0 * l)
        tube([(0, 0, length * .52), (top[0] * .4, top[1] * .4, length * .55 + r * 1.2 * l), top], r * .11, frond, g)
        for k, s in ((.65, -1), (.65, 1), (.95, 0)):
            p = Vector((0, 0, length * .53)).lerp(Vector(top), k)
            blob(p + Vector((s * r * .35, 0, r * .15)), (r * .34, r * .14, r * .5), frond, g, (0, (dx + s) * .55, 0))
    return g

# ---------- the barrel. Its top is at BH, its belly is BR across.
BH, BR = 1.55, 1.14
def belly(z): return BR * (.84 + .16 * math.sin(math.pi * min(1, max(0, z / BH * .92 + .04))))
def staves(mat, parent, open_):
    n, rows = 192, 26; v = []; f = []
    for j in range(rows + 1):
        z = BH * j / rows
        for i in range(n):
            a = 2 * math.pi * i / n; r = belly(z) * (1 - .028 * abs(math.cos(a * 8)) ** 30); v.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(rows):
        for i in range(n): f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    o = obj('staves', v, f, mat, smooth=False); o.parent = parent
    top = belly(BH)
    turned([(top, BH), (top - .05, BH + .05), (top - .13, BH + .04), (top - .15, BH - .05)], oak, parent)
    if open_:
        turned([(top - .15, BH - .05), (top - .15, BH - .55)], dark, parent); turned([(top - .14, BH - .2), (1e-3, BH - .2)], brine, parent)
def sign(parent):
    """A card on the front with a pickle on it, so there is no mistaking what is in there."""
    y = -belly(BH * .48) - .02
    box((0, y + .05, BH * .48), (.50, .07, .36), cream, 5., parent, .02)
    gherkin((0, y - .05, BH * .48), .66, .15, parent, (0, math.radians(68), 0))
    for s in (-1, 1):
        blob((s * .09 + .0, y - .205, BH * .50 + s * .035), (.038, .02, .045), ink, parent); blob((s * .09 - .012, y - .225, BH * .50 + s * .035 + .015), (.013, .006, .015), white, parent)
    tube([(-.04, y - .215, BH * .43), (0, y - .225, BH * .41), (.05, y - .215, BH * .45)], .013, ink, parent)
def barrel(hoop, open_, parent=None):
    g = empty('barrel', (0, 0, 0)); g.parent = parent
    staves(oak, g, open_)
    for z in (.17, BH * .84): ring(belly(z) + .012, z, .085, hoop, g)
    sign(g)
    if not open_:
        top = belly(BH)
        turned([(top - .10, BH), (top - .12, BH + .15), (top - .2, BH + .19), (top - .34, BH + .20), (1e-3, BH + .22)], wood('lid' + hoop.m.name, '#a8632a', '#d99548', '#f7c57c'), g)
        ring(top - .15, BH + .17, .085, hoop, g)
        for y in (-.34, .34): tube([(-.72, y, BH + .215), (.72, y, BH + .215)], .012, dark, g)
        # The handle is a pickle, lying on top.
        gherkin((0, .0, BH + .44), 1.06, .26, g, (0, math.radians(90), math.radians(-14)))
        k = empty('face', (0, 0, BH + .46)); k.parent = g; k.rotation_euler = (math.radians(-38), 0, math.radians(-4))
        for s in (-1, 1):
            blob((s * .17, -.265, .03), (.06, .03, .07), ink, k); blob((s * .17 - .02, -.295, .055), (.02, .01, .024), white, k); blob((s * .30, -.245, -.04), (.06, .02, .038), blush, k)
        tube([(-.065, -.275, -.035), (0, -.29, -.075), (.065, -.275, -.035)], .019, ink, k)
    return g

# ---------- the cats, each the colour of its player
COATS = [('#ff4d5e', '#c81f38'), ('#3fa7ff', '#1668c4'), ('#ffe838', '#e0b400'), ('#4ecb71', '#1f8f48'),
         ('#b07cff', '#7440c9'), ('#ff8c3a', '#d0580a'), ('#ff8fc8', '#d9468f'), ('#2fc9c0', '#0f8a86')]
def shock(e, f, q):
    for s in (-1, 1):
        d = lambda size, mat, out, dx=0, dz=0: disc(e, f, s * .39, 1.23, dx, dz, size, mat, out)
        d((.25, .05, .27), ink, .02); d((.215, .05, .235), white, .045); d((.065, .03, .075), ink, .09, -s * .02)
        tube([q(s * .62, 1.55, .06), q(s * .40, 1.66, .07), q(s * .17, 1.60, .06)], .032, ink, e)
    blob(q(0, .84, -.01), (.15, .08, .17), mouthm, e); tube([(.165 * math.cos(a), on(f, 0, .84) - .07, .84 + .185 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)], .024, ink, e, True)
    for s, z in ((1.02, 1.78), (-1.08, 1.45)):
        drop_ = Mat('sweat', '#9fe4ff', rough=.05, coat=1., emit='#8fd8ff', power=.25)
        solid('tear', lambda x, y, z_: capsule(x, y, z_, (s, -.62, z), (s * 1.05, -.62, z + .24), .11, .015), (s - .3, -.9, z - .2), (s + .3, -.3, z + .4), drop_, .015, e)
def a_cat(i, mood):
    coat, line_ = COATS[i]
    def fur(x, y, z):      # The player's colour all over, with a white muzzle and blaze: stripes turned it into a melon.
        c = np.tile(lin(coat), (len(x), 1)); ax = np.abs(x)
        blaze = (1 - step(ax - .03 - .16 * np.clip((1.75 - z) / .6, 0, 1), -.03, .03)) * step(z, .95, 1.0) * (1 - step(z, 1.62, 1.78)) * (y < 0)
        return over(c, '#fff6ea', np.maximum(inside(ax, z, .16, .89, .42, .27) * (y < 0), blaze))
    eyes, mouth = {'a': ('happy', ''), 'b': ('yum', 'w'), 'caught': ('dot', ''), 'roll': ('yum', 'frown')}[mood]
    def extra(e, f, q):
        if mood == 'a': blob(q(0, .86, -.02), (.17, .07, .13), mouthm, e); box((0, on(f, 0, .94) - .045, .925), (.085, .03, .05), white, 4., e, .008, 1)
        if mood == 'b':
            for s in (-1, 1): furry(lambda x, y, z: ell(x, y, z, (s * .56, -.60, .94), (.25, .20, .21)), (s * .56 - .35, -.9, .65), (s * .56 + .35, -.3, 1.25), flat('#fff6ea'), e, .012)
        if mood == 'caught': shock(e, f, q)
    return cat(fur, eyes, mouth, body=flat(coat), paws=flat('#fff6ea'), extra=extra, whisk=ink, blushy=mood != 'caught')

def standing(i, mood, hoop):
    barrel(hoop, True)
    for k, (x, y, lean) in enumerate(((-.90, .20, -.75), (.90, .16, .8))): gherkin((x, y, BH + .22), .90, .18, None, (.15, lean, k))
    s = .88; e = a_cat(i, mood); e.location = (0, -.20, BH + .20); e.scale = (s,) * 3; e.rotation_euler.x = -.30
    if mood == 'a': carrot((.26, -1.20, BH + .50), 1.16, .24, None, (math.radians(-6), math.radians(56), 0), True)
    if mood == 'b': carrot((.34, -1.19, BH + .26), 1.0, .24, None, (math.radians(-4), math.radians(68), 0), True)
    if mood == 'b':
        for x, z, r in ((-.62, BH + .55, .06), (-.80, BH + .25, .045), (.10, BH + .18, .05)): blob((x, -1.25, z), (r,) * 3, orange, None)
    if mood == 'caught':      # Paws up, and the carrot goes flying.
        carrot((1.30, -.6, BH + 1.55), .85, .20, None, (0, math.radians(125), 0), True)

LOOK_AT, ACROSS = (0, -.15, 1.72), 4.5
def view(): aim(LOOK_AT, math.radians(50), 22, ACROSS); cam.dof.use_dof = False
def cats_():
    for i in (ONLY or range(8)):
        hoop = Mat(f'hoop{i}', COATS[i][0], rough=.16, coat=1.)
        for name in ('shut', 'a', 'b', 'caught'):
            fresh(); lamps()
            if name == 'shut': barrel(hoop, False)
            else: standing(i, name, hoop)
            view(); shot(f'{name}-{i}', 320, 56)
        # Knocked over: on its side, cat hanging out of the end, carrot gone.
        fresh(); lamps()
        e = empty('over', (0, 0, 0)); barrel(hoop, True, e); e.rotation_euler = (0, math.radians(96), 0); e.location = (-.95, 0, 1.12)
        c = a_cat(i, 'roll'); c.location = (.72, -.55, .72); c.scale = (.8,) * 3; c.rotation_euler = (0, math.radians(34), 0)
        aim((.2, -.2, 1.05), math.radians(58), 22, 4.6); cam.dof.use_dof = False; shot(f'roll-{i}', 320, 56)
    # Where the barrel's middle falls in the picture, for the ring round it.
    fresh(); view(); setup(.32, 8, True, (-500, -500, 500, 500)); bpy.context.view_layer.update()
    from bpy_extras.object_utils import world_to_camera_view
    for name, p in (('barrel middle', (0, 0, BH * .5)), ('standing middle', (0, -.2, 1.75))):
        u = world_to_camera_view(S, C, Vector(p)); print(name, ((u.x - .5) * UNIT_W + 500) / 1000, ((.5 - u.y) * UNIT_H + 500) / 1000)

# ---------- the gopher, from straight above, his torch pointing down the picture
hide = Mat('gfur', '#b9773a', rough=.75, sss=.2, sss_r=(1, .6, .4)); hide.b.inputs['Sheen Weight'].default_value = .5; hn = hide.add('ShaderNodeTexNoise', i_Scale=24.); hide.bump(hn.outputs[0], .45, .04)
pale_fur = Mat('gpale', '#f7ddb0', rough=.75, sss=.25); pale_fur.bump(pale_fur.add('ShaderNodeTexNoise', i_Scale=24.).outputs[0], .35, .03)
nose_ = Mat('gnose', '#ff6f8b', rough=.2, coat=1.); ivory = Mat('tooth3', '#fffbea', rough=.15, coat=1.)
navy = Mat('navy', '#25367a', rough=.35, coat=.5); gold_ = Mat('gold2', '#ffcf3a', rough=.2, metal=.9)
steel = Mat('steel3', '#d6dde6', rough=.18, metal=1.); torch_red = Mat('torch', '#e8333f', rough=.18, coat=1.); lens = Mat('lens', '#fff3b0', emit='#ffe680', power=2.6)

def head(e, mood):
    """Facing -y, centred on the origin."""
    solid('skull', lambda x, y, z: smin(ell(x, y, z, (0, 0, .02), (.88, .76, .80)), ell(np.abs(x), y, z, (.46, -.22, -.26), (.52, .48, .42)), .18), (-1.2, -1.0, -1.0), (1.2, 1.0, 1.0), hide, .022, e)
    for s in (-1, 1):
        blob((s * .80, .10, .56), (.24, .14, .26), hide, e, (0, s * .5, 0)); blob((s * .80, -.01, .56), (.14, .08, .16), nose_, e, (0, s * .5, 0))
        blob((s * .24, -.66, -.30), (.32, .25, .25), pale_fur, e)
        blob((s * .72, -.56, -.20), (.14, .06, .09), blush, e, (0, 0, s * .7))
        for dz in (-.02, -.14): tube([(s * .42, -.88, -.28 + dz * .4), (s * .85, -.92, -.25 + dz), (s * 1.22, -.78, -.22 + dz * 1.8)], .014, ink, e)
    blob((0, -.92, -.13), (.17, .12, .12), nose_, e); blob((-.05, -1.02, -.09), (.04, .02, .025), white, e)
    for s in (-1, 1): box((s * .095, -.82, -.55), (.085, .045, .15), ivory, 4., e, .01)
    look = {'calm': 0, 'left': -1, 'right': 1, 'whistle': 0}[mood]
    for s in (-1, 1):
        if mood == 'whistle': tube([(s * .52, -.78, .30), (s * .30, -.84, .17), (s * .10, -.80, .08)] if s < 0 else [(.52, -.78, .30), (.30, -.84, .17), (.10, -.80, .08)], .05, ink, e); continue
        blob((s * .34, -.66, .17), (.22, .13, .23), white, e)
        blob((s * .34 + look * .10, -.78, .15), (.125, .06, .145), ink, e); blob((s * .34 + look * .10 - .045, -.835, .21), (.038, .018, .044), white, e)
    for s in (-1, 1):      # Stern brows.
        tilt = (.10 if s * look > 0 else 0)
        tube([(s * .62, -.68, .50 + tilt), (s * .34, -.82, .40 + tilt), (s * .09, -.80, .30 + tilt)], .065, ink, e)
    if mood == 'whistle':
        tube([(0, -.9, -.42), (.02, -1.22, -.45)], .10, steel, e); blob((.03, -1.33, -.45), (.22, .18, .2), steel, e); blob((.03, -1.40, -.32), (.07, .07, .05), ink, e)
        for s in (-1, 1): blob((s * .60, -.56, -.36), (.34, .30, .30), pale_fur, e)
    # A cap with a carrot badge: he is on duty.
    cap = empty('cap', (0, .06, .66)); cap.parent = e; cap.rotation_euler = (math.radians(-8), 0, 0)
    turned([(.62, -.02), (.66, .10), (.60, .30), (.38, .42), (1e-3, .46)], navy, cap)
    solid('peak', lambda x, y, z: sup(x, y, z + .25 * (x * x), (0, -.56, .0), (.52, .36, .055), 2.4), (-.65, -1.0, -.2), (.65, -.1, .2), navy, .018, cap)
    ring(.645, .07, .045, gold_, cap)
    blob((0, -.60, .22), (.17, .06, .17), gold_, cap, (math.radians(-25), 0, 0)); carrot((0, -.70, .21), .22, .055, cap, (math.radians(-28), math.radians(30), 0))

def torch(e, at, length=1.0):
    g = empty('torch', (0, 0, 0)); g.parent = e; g.location = at; g.rotation_euler = (math.radians(90), 0, 0)      # Its +z is the gopher's forward.
    turned([(1e-3, -.55 * length), (.19, -.52 * length), (.19, .15 * length), (.34, .34 * length), (.36, .55 * length), (.30, .57 * length)], torch_red, g)
    for z in (-.40, -.16): ring(.195, z * length, .03, steel, g)
    ring(.34, .555 * length, .045, steel, g)
    turned([(.31, .55 * length), (1e-3, .60 * length)], lens, g)
def paw(e, at): blob(at, (.22, .24, .17), pale_fur, e)

def gopher_():
    for name in ('body', 'calm', 'left', 'right', 'whistle'):
        fresh(); lamps(.9); e = empty('g', (0, 0, 0))
        if name == 'body':
            solid('body', lambda x, y, z: ell(x, y, z, (0, .30, .0), (1.0, .86, .72)), (-1.3, -.8, -.9), (1.3, 1.4, .9), hide, .025, e)
            blob((0, 1.20, -.1), (.26, .34, .2), hide, e)
            for s in (-1, 1):
                tube([(s * .82, .15, .25), (s * .84, -.80, .35), (s * .34, -1.40, .36)], .19, hide, e); paw(e, (s * .25, -1.47, .42))
                blob((s * .62, .95, -.4), (.24, .30, .18), hide, e)
            torch(e, (0, -1.62, .28))
        else:
            h = empty('head', (0, -.08, 1.05)); h.parent = e; h.rotation_euler = (math.radians(-50), 0, 0); head(h, name)
        aim((0, 0, .6), math.radians(89.9), 30, 4.6); cam.dof.use_dof = False; shot('g-' + name, 420, 72)

soil = Mat('soil', '#7a4524', rough=.85); soil.bump(soil.add('ShaderNodeTexNoise', i_Scale=7., i_Detail=5.).outputs[0], .9, .12)
crumbs = Mat('clod', '#97592e', rough=.85)
def mound(r, parent=None, seed=2):
    q = random.Random(seed)
    turned([(r * 1.02, 0), (r * .92, .16), (r * .78, .30), (r * .62, .32), (r * .52, .18), (r * .46, .02), (1e-3, .0)], soil, parent, 96)
    turned([(r * .52, .1), (1e-3, .11)], dark, parent)
    for i in range(70):
        a = q.uniform(0, 6.3); d = r * q.uniform(.6, 1.12); s = q.uniform(.05, .13)
        blob((d * math.cos(a), d * math.sin(a), .3 - abs(d / r - .72) * .6), (s, s * q.uniform(.6, 1), s * .7), crumbs if i % 2 else soil, parent, (0, 0, a))
def mound_():
    fresh(); lamps(.9); mound(1.75)
    aim((0, 0, .2), math.radians(89.9), 30, 4.2); cam.dof.use_dof = False; shot('mound', 360)

def cabbage(at, r, parent=None, looks=True, turn=0.):
    g = empty('cab', (0, 0, 0)); g.parent = parent; g.location = at; g.rotation_euler.z = turn
    a_ = Mat('cab_a', '#9fd86a', rough=.45, coat=.35, sss=.3, sss_r=(.6, 1, .3)); b_ = Mat('cab_b', '#5fb446', rough=.45, coat=.35, sss=.3, sss_r=(.4, 1, .3))
    blob((0, 0, r * .80), (r * .86, r * .86, r * .80), a_, g)
    for i in range(5):      # Big loose leaves round the bottom, which is what says cabbage from above.
        a = i * 2 * math.pi / 5 + .2; blob((r * .80 * math.cos(a), r * .80 * math.sin(a), r * .16), (r * .66, r * .52, r * .09), b_, g, (0, -.28, a))
        tube([(r * k * math.cos(a), r * k * math.sin(a), r * (.22 + (k - .8) * .3)) for k in (.7, 1.0, 1.3)], r * .03, a_, g)
    for i in range(6):
        a = i * 2 * math.pi / 6 + .5; front = math.sin(a) < -.6; top = .80 if front else 1.45 + .18 * (i % 2)
        solid('leaf', lambda x, y, z: smax(np.abs(sup(x, y, z, (0, 0, r * .85), (r * .93, r * .93, r * .90), 2.0)) - r * .045,
              smax(r * .50 - (x * math.cos(a) + y * math.sin(a)) + .30 * r * np.maximum(z / r - .8, 0) ** 2, z - r * top + .5 * r * (np.abs(x * math.sin(a) - y * math.cos(a)) / r) ** 2, r * .12), r * .04),
              (-r * 1.2, -r * 1.2, 0), (r * 1.2, r * 1.2, r * 2.0), b_, r / 24, g)
        rib = [(r * .95 * math.cos(a) * math.cos(t), r * .95 * math.sin(a) * math.cos(t), r * .85 + r * .92 * math.sin(t)) for t in np.linspace(-.7, math.asin(min(1, (top - .85) / .9)) - .15, 6)]
        tube(rib, r * .028, a_, g)
    if looks:
        for s in (-1, 1): blob((s * r * .24, -r * .76, r * .84), (r * .08, r * .05, r * .10), ink, g); blob((s * r * .40, -r * .72, r * .68), (r * .09, r * .03, r * .055), blush, g)
        tube([(-r * .1, -r * .79, r * .70), (0, -r * .81, r * .63), (r * .1, -r * .79, r * .70)], r * .027, ink, g)
def carrot_face(at, length, r, parent, turn):
    g = carrot(at, length, r, parent, turn)
    for s in (-1, 1): blob((s * r * .34, -r * .93, length * .28), (r * .12, r * .07, r * .15), ink, g); blob((s * r * .58, -r * .83, length * .20), (r * .13, r * .04, r * .08), blush, g)
    tube([(-r * .16, -r * .95, length * .20), (0, -r * .99, length * .15), (r * .16, -r * .95, length * .20)], r * .045, ink, g)

def heap_():
    fresh(); lamps(); q = random.Random(9)
    for z, n, rad in ((.25, 11, 1.55), (.62, 8, 1.1), (.98, 5, .65), (1.3, 1, 0)):
        for i in range(n):
            a = i * 2 * math.pi / n + q.uniform(-.2, .2) + z * 3
            out = Vector((math.cos(a), math.sin(a), q.uniform(-.25, .05)))
            turn = (-out).to_track_quat('Z', 'Y').to_euler()      # Leaves towards the middle, points out.
            (carrot_face if (i % 3 == 0 and math.sin(a) < 0) else carrot)((rad * math.cos(a), rad * math.sin(a), z), q.uniform(1.4, 1.8), q.uniform(.27, .34), None, turn)
    for i in range(12): a = q.uniform(0, 6.3); d = q.uniform(0, 1.2); carrot((d * math.cos(a), d * math.sin(a), .25 + (1.2 - d) * .6), 1.4, .3, None, (q.uniform(1.2, 1.9), 0, q.uniform(0, 6.3)))
    for a in (3.7, 5.7): cabbage((2.0 * math.cos(a), 2.0 * math.sin(a), 0), .48, None)
    aim((0, -.1, .7), math.radians(52), 22, 5.0); cam.dof.use_dof = False; shot('heap', 420)

# ---------- the garden, from straight above: 100 game units are 1 here
def bg():
    fresh(); q = random.Random(4)
    area((-8, -7, 14), (0, 0, 0), 6., '#ffe9c4', 3300); area((10, 6, 9), (0, 0, 0), 5., '#ffc08a', 900); area((-9, 10, 8), (0, 0, 0), 5., '#bfd4ff', 850)
    w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#dfeeff'); w.node_tree.nodes['Background'].inputs[1].default_value = .5
    grass = Mat('grass', rough=.85); _, co = grass.xyz()
    n = grass.add('ShaderNodeTexNoise', i_Scale=1.1, i_Detail=5.); grass.link(co, n.inputs['Vector']); grass.color(grass.ramp(n.outputs[0], [(.32, '#2f7a2c'), (.5, '#4a9c36'), (.7, '#70b83e')]))
    grass.bump(grass.add('ShaderNodeTexNoise', i_Scale=16.).outputs[0], .6, .1)
    obj('ground', [(-14, -16, -.02), (14, -16, -.02), (14, 16, -.02), (-14, 16, -.02)], [(0, 1, 2, 3)], grass)
    blades = [Mat('blade' + h, h, rough=.6, sss=.2) for h in ('#4f9e34', '#77bd40', '#388a30')]
    first = [blob((0, 0, -5), (1, 1, 1), m, None) for m in blades]
    def copy(of, at, scale, rot):
        o = bpy.data.objects.new('v', of.data); col.objects.link(o); o.location = at; o.scale = scale; o.rotation_euler = rot
    for i in range(2600):
        x, y, k = q.uniform(-7, 7), q.uniform(-11.6, 11.6), q.randrange(3); a = q.uniform(0, 6.3)
        for j in (-1, 0, 1): copy(first[k], (x + j * .045, y, .05), (.022, .03, .13), (.55 * j * math.cos(a), .55 * j, a))
    # A round bare patch where he comes up.
    earth = Mat('path', '#b8844e', rough=.9); earth.bump(earth.add('ShaderNodeTexNoise', i_Scale=6., i_Detail=4.).outputs[0], .7, .1)
    v, f = lathe([(1.9, -.02), (1.6, .03), (1e-3, .04)], 96); o = obj('patch', v, f, earth)
    stone = Mat('stone', '#cdbfae', rough=.6, coat=.15); stone.bump(stone.add('ShaderNodeTexNoise', i_Scale=5.).outputs[0], .5, .08)
    for i in range(16):
        a = i * 2 * math.pi / 16; s = q.uniform(.17, .25); blob((1.85 * math.cos(a), 1.85 * math.sin(a), .03), (s * 1.25, s, .09), stone, None, (0, 0, a + 1.57 + q.uniform(-.3, .3)))
    wd = wood('bed', '#8c4f22', '#b9742f', '#dd9d4c')
    def bed(cx, cy, hw, hh, kind):
        box((cx, cy, .08), (hw, hh, .12), soil, 10., None, .05, 1)
        for s in (-1, 1): box((cx, cy + s * hh, .17), (hw + .1, .1, .17), wd, 8., None, .03, 1); box((cx + s * hw, cy, .17), (.1, hh + .1, .17), wd, 8., None, .03, 1)
        nx, ny = max(1, int(hw * 2 / .95)), max(1, int(hh * 2 / .95))
        for i in range(nx):
            for j in range(ny):
                x, y = cx - hw + (i + .5) * 2 * hw / nx + q.uniform(-.08, .08), cy - hh + (j + .5) * 2 * hh / ny + q.uniform(-.08, .08)
                if kind == 'carrot':
                    turned([(.26, .2), (.24, .34), (.14, .42), (1e-3, .44)], orange, None, 24).location = (x, y, 0)
                    for k in range(7):
                        a = k * .9 + q.random(); l = q.uniform(.3, .46)
                        tube([(x, y, .4), (x + l * .5 * math.cos(a), y + l * .5 * math.sin(a), .72), (x + l * math.cos(a), y + l * math.sin(a), .74)], .025, frond, None)
                        blob((x + l * math.cos(a), y + l * math.sin(a), .75), (.15, .07, .03), frond, None, (0, 0, a))
                elif kind == 'cabbage': cabbage((x, y, .14), .40, None, (i + j) % 2 == 0, q.uniform(-.4, .4))
                elif kind == 'tomato':
                    for k in range(9):
                        a = k * .7; blob((x + .25 * math.cos(a), y + .25 * math.sin(a), .35), (.24, .13, .05), frond, None, (0, .3, a))
                    for k in range(3):
                        a = k * 2.1 + q.random(); tx, ty = x + .2 * math.cos(a), y + .2 * math.sin(a); blob((tx, ty, .52), (.17, .17, .15), red, None)
                        for p in range(5): blob((tx + .05 * math.cos(p * 1.26), ty + .05 * math.sin(p * 1.26), .67), (.06, .022, .012), frond, None, (0, 0, p * 1.26))
    # Beds round the edges of the square screen, and more for tall and wide ones.
    bed(-3.75, 3.85, 1.0, .9, 'carrot'); bed(3.75, 3.85, 1.0, .9, 'cabbage'); bed(-3.75, -3.85, 1.0, .9, 'tomato'); bed(3.75, -3.85, 1.0, .9, 'carrot')
    bed(0, 6.4, 3.2, .9, 'cabbage'); bed(0, -6.4, 3.2, .9, 'carrot'); bed(-2.2, 9.0, 1.9, .9, 'tomato'); bed(2.4, 9.2, 1.8, .9, 'carrot'); bed(-2.3, -9.1, 1.9, .9, 'cabbage'); bed(2.3, -9.0, 1.9, .9, 'tomato')
    bed(-6.5, 0, .9, 2.6, 'cabbage'); bed(6.5, 0, .9, 2.6, 'tomato')
    pumpkin = Mat('pumpkin', '#ff8c1a', rough=.3, coat=.6, sss=.2)
    for px, py, r in ((-4.5, 1.55, .5), (4.4, -1.7, .58), (-1.4, -4.6, .36), (1.9, 4.75, .34)):
        solid('pump', lambda x, y, z: sup(x, y, z, (px, py, r * .6), (r * (1), r, r * .72), 2.2) + .03 * np.abs(np.cos(np.arctan2(y - py, x - px) * 4)) ** .4 * -1, (px - r - .2, py - r - .2, -.1), (px + r + .2, py + r + .2, r * 1.6), pumpkin, .03, None, 3)
        tube([(px, py, r * 1.2), (px + .08, py + .03, r * 1.5)], .07, frond, None)
    can = Mat('can', '#3fa7ff', rough=.18, coat=1.)
    e = empty('can', (4.35, 1.6, 0)); e.rotation_euler.z = .7
    turned([(1e-3, .02), (.52, .02), (.56, .7), (.50, .76), (.46, .70), (.44, .2)], can, e)
    tube([(.45, 0, .25), (.85, 0, .6), (1.15, 0, .9)], .09, can, e); blob((1.17, 0, .92), (.12, .2, .2), can, e, (0, .7, 0))
    tube([(-.35, 0, .72), (-.85, 0, .9), (-.55, 0, .2)], .07, can, e)
    petals = [Mat('fl' + h, h, rough=.4, coat=.3, emit=h, power=.12) for h in ('#ffffff', '#ff8fc8', '#ffe04a', '#b07cff')]; eye = Mat('fleye', '#ffb000', rough=.4)
    for i in range(46):
        while True:
            x, y = q.uniform(-6, 6), q.uniform(-10.5, 10.5)
            if math.hypot(x, y) > 2.3 and not (2.5 < abs(x) < 5 and 2.7 < abs(y) < 5): break
        m = q.choice(petals)
        for k in range(5): a = k * 1.256; blob((x + .09 * math.cos(a), y + .09 * math.sin(a), .16), (.085, .055, .025), m, None, (0, 0, a))
        blob((x, y, .19), (.055,) * 3, eye, None)
    aim((0, 0, 0), math.radians(89.9), 40, 10.)
    setup(.4 if quick else 1.0, 24 if quick else 48); S.view_settings.exposure = -.05; render('gopher-bg')

# ---------- the menu picture: up he pops
def menu():
    fresh(); lamps(.95)
    turned([(2.55, -.12), (2.5, .0), (1e-3, .02)], Mat('lawn', '#62ad3a', rough=.8), None, 120)
    mound(1.5)
    e = empty('g', (0, 0, 0))
    solid('body', lambda x, y, z: ell(x, y, z, (0, .05, .55), (.82, .70, 1.0)), (-1.1, -.9, -.5), (1.1, 1.0, 1.7), hide, .025, e)
    blob((0, -.50, .60), (.55, .22, .62), pale_fur, e)
    h = empty('head', (0, -.08, 1.90)); h.parent = e; h.rotation_euler = (math.radians(-6), 0, math.radians(-10)); h.scale = (1.08,) * 3; head(h, 'calm')
    tube([(.70, -.1, 1.0), (1.05, -.55, .95), (.90, -.95, 1.0)], .19, hide, e); tube([(-.70, -.1, 1.0), (-.95, -.5, .75), (-.55, -.85, .65)], .19, hide, e); paw(e, (-.50, -.9, .66))
    t = empty('hold', (.90, -1.02, 1.06)); t.parent = e; t.rotation_euler = (math.radians(14), 0, math.radians(32)); torch(t, (0, 0, 0), 1.05); paw(e, (.86, -.99, .92))
    for x, y, lean in ((-1.75, -.55, -.5), (-1.45, .55, -.25), (1.80, .25, .4)):
        (carrot_face if y < 0 else carrot)((x, y, .55), 1.3, .27, None, (0, lean, 0))
    cabbage((1.55, -1.15, 0), .44, None, True, .3)
    aim((0, -.1, 1.15), math.radians(22), 24, 5.4); cam.dof.use_dof = False
    setup(.5 if quick else 1.0, 24 if quick else 96, True, (-500, -500, 500, 500)); S.view_settings.exposure = .1; render('menu-gopher')

def pack():
    from PIL import Image, ImageFilter
    O = os.path.join(HERE, 'out'); P = os.path.join(HERE, '..', 'public', 'art'); UW, UH = 1350, 2300
    im = lambda n, m='RGBA': Image.open(f'{O}/{n}.png').convert(m)
    def save(i, n, q=80): i.save(f'{P}/{n}.webp', quality=q, method=6)
    def clean(i):
        a = np.asarray(i).copy(); a[..., 3] = np.where(a[..., 3] < 6, 0, a[..., 3]); a[a[..., 3] == 0] = 0; return Image.fromarray(a, 'RGBA')
    c = im('gopher-bg', 'RGB'); wd, ht = c.size
    x = (np.arange(wd) + .5) / wd * UW - UW / 2; y = (np.arange(ht) + .5) / ht * UH - UH / 2; X, Y = np.meshgrid(x, y)
    v = 1 - .32 * np.clip((np.hypot(X, Y * .72) - 440) / 520, 0, 1) ** 1.3
    rgba = np.dstack([np.asarray(c, float) * v[..., None], 255 * np.clip((UW / 2 - np.abs(X)) / 110, 0, 1)]).clip(0, 255).astype('uint8')
    save(Image.fromarray(rgba, 'RGBA').resize((1080, 1840), Image.LANCZOS), 'gopher-bg', 58)
    save(c.crop((0, (ht - wd) // 2, wd, (ht + wd) // 2)).resize((64, 64)).filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .6)), 'gopher-bg-far')
    for i in range(8):
        for n in ('shut', 'a', 'b', 'caught', 'roll'): save(clean(im(f'gopher-{n}-{i}')), f'gopher-{n}-{i}', 74)
    for n in ('g-body', 'g-calm', 'g-left', 'g-right', 'g-whistle', 'mound', 'heap'): save(clean(im('gopher-' + n)), 'gopher-' + n, 82)
    save(clean(im('menu-gopher')), 'menu-gopher', 88)
    sizes = {f: os.path.getsize(f'{P}/{f}') for f in os.listdir(P) if 'gopher' in f}
    print(len(sizes), 'pictures,', sum(sizes.values()) // 1024, 'KB; bg', sizes['gopher-bg.webp'] // 1024)

for n in ALL:
    if not WANT or n in WANT: {'cats': cats_, 'gopher': gopher_, 'mound': mound_, 'heap': heap_, 'bg': bg, 'menu': menu, 'pack': pack}[n]()
