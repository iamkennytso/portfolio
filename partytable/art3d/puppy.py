"""Hungry Puppy. puppy.py sprites [quick] [names] | table [quick] | menu [quick] | pack
The puppy, the snacks and the food dome seen from just short of straight above, and the picnic blanket. 100 game units are 1 here."""
import sys, os
argv = sys.argv[1:]; MODE = argv[0] if argv else 'sprites'; QUICK = 'quick' in argv; ONLY = [a for a in argv[1:] if a != 'quick']
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, 'out'); P = os.path.join(H, '..', 'public', 'art')
FRAMES = ['wait', 'wiggle0', 'wiggle1', 'run0', 'run1', 'skid', 'eat', 'lick', 'sleep']
SNACKS = ['burger', 'pancakes', 'cupcake', 'drumstick']
SPRITES = FRAMES + SNACKS + ['plate', 'dome', 'tongue']

def pack():
    """Renders into webp, and the blurred copy of the blanket for windows wider than it."""
    import numpy as np
    from PIL import Image, ImageFilter
    def save(i, n, q): i.save(f'{P}/{n}.webp', quality=q, method=5)
    if os.path.exists(f'{O}/puppy-table.png'):
        c = Image.open(f'{O}/puppy-table.png').convert('RGB'); w, h = c.size; UW, UH = 1350, 2300
        X, Y = np.meshgrid((np.arange(w) + .5) / w * UW - UW / 2, (np.arange(h) + .5) / h * UH - UH / 2)
        v = 1 - .45 * np.clip((np.hypot(X, Y * .72) - 480) / 480, 0, 1) ** 1.3
        a = np.asarray(c, float) * v[..., None]
        save(Image.fromarray(np.dstack([a, 255 * np.clip((UW / 2 - np.abs(X)) / 110, 0, 1)]).clip(0, 255).astype('uint8'), 'RGBA'), 'puppy-table', 80)
        save(c.crop((0, (h - w) // 2, w, (h + w) // 2)).resize((64, 64)).filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .6)), 'puppy-table-far', 80)
    for n in SPRITES + ['menu']:
        f = f'{O}/menu-puppy.png' if n == 'menu' else f'{O}/puppy-{n}.png'
        if os.path.exists(f): save(Image.open(f).convert('RGBA'), 'menu-puppy' if n == 'menu' else 'puppy-' + n, 88 if n == 'menu' else 84)
    names = [f for f in os.listdir(P) if f.startswith('puppy') or f == 'menu-puppy.webp']
    print({f: os.path.getsize(f'{P}/{f}') // 1024 for f in sorted(names)}, sum(os.path.getsize(f'{P}/{f}') for f in names) // 1024, 'KB')

if MODE == 'pack': pack(); sys.exit()

sys.argv[1:] = ['none']
from sushi import *
for o in list(col.objects):
    if o is not C: bpy.data.objects.remove(o)
R = random.Random(11)
rad = math.radians

# ---------- coats and things
def fur(name, color, patch=None, patch_color='#fff6e4'):
    """Plush. patch(m, x, y, z) is 0..1 where the cream fur is."""
    m = Mat(name, color, rough=.62, coat=.12, sss=.22, sss_r=(1, .55, .3), coat_rough=.4)
    m.b.inputs['Sheen Weight'].default_value = .45; m.b.inputs['Sheen Tint'].default_value = srgb('#ffe2b8')
    (x, y, z), co = m.xyz()
    n = m.add('ShaderNodeTexNoise', i_Scale=16., i_Detail=3.); m.link(co, n.inputs['Vector']); m.bump(n.outputs[0], .42, .05)
    if patch: m.color(m.mix(patch(m, x, y, z), color, patch_color))
    return m
def near(m, v, edge, soft=.05):
    """1 where v is below edge."""
    n = m.add('ShaderNodeMapRange'); n.inputs['From Min'].default_value = edge - soft; n.inputs['From Max'].default_value = edge + soft
    n.inputs['To Min'].default_value = 1.; n.inputs['To Max'].default_value = 0.; m.link(v, n.inputs[0]); return n.outputs[0]
def blaze(m, x, y, z):
    """The white stripe up between the eyes, opening out round the muzzle."""
    wide = m.math('ADD', .10, m.math('MAXIMUM', 0., m.math('MULTIPLY', m.math('SUBTRACT', -.05, y), .95)))
    stripe = near(m, m.math('SUBTRACT', m.math('ABSOLUTE', x), wide), 0.)
    return m.math('MULTIPLY', stripe, near(m, m.math('MULTIPLY', z, -1.), -.15, .1))
def chest(m, x, y, z): return near(m, m.math('ADD', y, m.math('MULTIPLY', m.math('ABSOLUTE', x), .8)), -.15, .12)
gold = fur('gold', '#e99a3c', blaze)
bodym = fur('body', '#e99a3c', chest)
plain = fur('plain', '#e99a3c')
earm = fur('ear', '#a9561f')
cream = fur('cream', '#fff3dc')
dark = Mat('dark', '#24100c', rough=.08, coat=1.)
nosem = Mat('nose', '#2b1512', rough=.22, coat=.8)
tongue = Mat('tongue', '#ff6d88', rough=.3, coat=.6, sss=.35, sss_r=(1, .3, .25))
red = Mat('collar', '#e2303f', rough=.3, coat=.7)
goldm = Mat('tag', '#ffc33d', rough=.22, metal=.85, coat=.5)
pink = Mat('pink', '#ff8fa0', rough=.55, sss=.2)

def ball(at, r, mat, parent, rot=(0, 0, 0)):
    return blob(at, r if isinstance(r, tuple) else (r, r, r), mat, parent, rot)
def node(at, parent=None, rot=(0, 0, 0)):
    e = empty('n', (0, 0, 0)); e.parent = parent; e.location = at; e.rotation_euler = rot; return e

def eye(sx, kind, head):
    at = (sx * .50, -.02, .84)
    if kind == 'open':
        ball(at, (.27, .29, .20), dark, head)
        ball((at[0] - .09, at[1] + .11, at[2] + .19), .088, white, head)
        ball((at[0] + .09, at[1] - .10, at[2] + .19), .042, white, head)
        tube([(at[0] + .26 * math.cos(a), at[1] + .12 + .30 * math.sin(a), 1.02 - .05 * abs(math.cos(a))) for a in np.linspace(rad(55), rad(125), 7)], .033, earm, head)
        return
    x, y, z = at[0], at[1], 1.04
    if kind == 'happy': pts = [(x + .23 * math.cos(a), y - .08 + .22 * math.sin(a), z - .06 * math.cos(a) ** 2) for a in np.linspace(rad(15), rad(165), 11)]
    elif kind == 'sleep': pts = [(x + .23 * math.cos(a), y + .08 + .17 * math.sin(a), z - .06 * math.cos(a) ** 2) for a in np.linspace(rad(195), rad(345), 11)]
    else: pts = [(x + sx * .18, y + .17, z - .06), (x - sx * .14, y, z + .02), (x + sx * .18, y - .17, z - .06)]     # Squeezed shut.
    if kind == 'squeeze':
        for a, b in zip(pts, pts[1:]): tube([a, tuple((p + q) / 2 for p, q in zip(a, b)), b], .055, dark, head)
    else: tube(pts, .06, dark, head)

def puppy_head(head, eyes='open', mouth='tongue', ears=0., puff=0.):
    """ears: 0 hanging, 1 flying. puff: fuller cheeks."""
    cr = .62 + puff * .16
    solid('skull', lambda x, y, z: smin(smin(ell(x, y, z, (0, .08, 0), (1.18, 1.04, .98)), ell(x, y, z, (-.58 - puff * .1, -.34, .08), (cr, cr * .9, cr * .9)), .28),
          ell(x, y, z, (.58 + puff * .1, -.34, .08), (cr, cr * .9, cr * .9)), .28), (-1.6, -1.2, -1.2), (1.6, 1.4, 1.3), gold, .03, head)
    solid('muzzle', lambda x, y, z: smin(ell(x, y, z, (-.19, -.55, .76), (.36, .30, .32)), ell(x, y, z, (.19, -.55, .76), (.36, .30, .32)), .08), (-.7, -1., .3), (.7, -.1, 1.2), cream, .02, head)
    ball((0, -.36, 1.10), (.19, .13, .11), nosem, head); ball((-.06, -.31, 1.20), (.05, .032, .022), white, head)
    for sx in (-1, 1):
        eye(sx, eyes, head)
        ball((sx * .86, -.40, .64), (.19, .12, .06), pink, head, (rad(18), sx * rad(38), 0))
        ball((sx * .46, .46, .84), (.13, .09, .07), cream, head, (rad(-25), sx * rad(20), 0))
        for i in range(3): ball((sx * (.20 + .09 * (i % 2)), -.52 - .08 * i, 1.065 - .012 * i), .018, earm, head)
    z = 1.04
    if mouth in ('tongue', 'open', 'flap', 'huge'):
        ball((0, -.80, .84), (.24, .17, .11), dark, head)
    if mouth == 'tongue': solid('t', lambda x, y, z: ell(x, y, z, (0, -1.02, .82), (.19, .31, .09)), (-.3, -1.4, .65), (.3, -.65, 1.0), tongue, .015, head); tube([(0, -.86, .91), (0, -1.02, .92), (0, -1.18, .90)], .014, red, head)
    if mouth == 'flap': solid('t', lambda x, y, z: capsule(x, y, z, (.05, -.84, .86), (.52, -1.20, .72), .13, .19), (-.2, -1.5, .45), (.85, -.6, 1.1), tongue, .02, head)
    if mouth == 'huge': solid('t', lambda x, y, z: ell(x, y, z, (0, -1.25, .80), (.42, .60, .12)), (-.6, -2., .6), (.6, -.6, 1.05), tongue, .02, head); tube([(0, -.95, .93), (0, -1.3, .94), (0, -1.6, .89)], .022, red, head)
    if mouth == 'open': ball((0, -.84, .92), (.15, .09, .05), tongue, head)
    if mouth == 'shut':
        for sx in (-1, 1): tube([(0, -.54, z + .04), (0, -.70, z - .02), (sx * .14, -.79, z - .04), (sx * .27, -.70, z - .06)], .028, dark, head)
    else:
        for sx in (-1, 1): tube([(0, -.53, z + .05), (0, -.67, z + .01), (sx * .15, -.74, z - .02), (sx * .28, -.66, z - .06)], .026, dark, head)
    for sx in (-1, 1):
        # Floppy ears, hinged on the top of the head.
        e = node((sx * .86, .52, .34), head, (0, 0, sx * ears * rad(62)))
        solid('ear', lambda x, y, z: smin(ell(x, y, z, (sx * .30, -.30, 0), (.40, .52, .24)), ell(x, y, z, (sx * .46, -.78, -.04), (.44, .54, .22)), .3), (-1.1, -1.5, -.4), (1.1, .4, .4), earm, .03, e)
        e.rotation_euler = (rad(-6) * ears, sx * rad(20), sx * ears * rad(72))
    for i, (a, b) in enumerate(((-.12, .0), (.02, .12), (.16, -.04))):     # A tuft.
        tube([(a, .72, .66), (a + .03, .92 + b * .3, .92 + b), (a + .16, 1.0 + b * .3, .92 + b)], .11 - .012 * i, gold, head)

def paw(x, y, z, turn, parent, up=False):
    p = node((x, y, z), parent, (0, 0, turn))
    solid('paw', lambda x, y, z: ell(x, y, z, (0, 0, 0), (.33, .40, .24)), (-.4, -.5, -.3), (.4, .5, .3), cream, .025, p)
    if up:   # Beans.
        ball((0, -.04, .23), (.14, .12, .05), pink, p)
        for i in (-1, 0, 1): ball((i * .16, .20 - .03 * abs(i), .19), (.065, .07, .05), pink, p)
    else:
        for i in (-1, 1): tube([(i * .10, -.38, .07), (i * .10, -.28, .19), (i * .10, -.14, .22)], .016, earm, p)

def tail(root, at, swing, parent):
    t = node(at, parent, (0, 0, swing))
    tube([(0, 0, 0), (0, .38, .22), (.16, .66, .55), (.42, .56, .90)], .23, plain, t)
    ball((.42, .56, .90), (.29, .29, .29), cream, t)

def collar(root, at, rx, rz=.9):
    c = node(at, root, (rx, 0, 0))
    tube([(rz * math.cos(a), rz * .62 * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)], .11, red, c, True)
    t = node((0, -rz * .62 - .14, .06), c)
    tube([(-.15, 0, 0), (.15, 0, 0)], .07, goldm, t)
    for sx in (-1, 1):
        for sy in (-1, 1): ball((sx * .17, sy * .06, 0), .085, goldm, t)

def body(root, at, turn, length=1.0):
    b = node(at, root, (0, 0, turn))
    solid('body', lambda x, y, z: smin(ell(x, y, z, (0, -.3, 0), (.82, .80 * length, .66)), ell(x, y, z, (0, .45 * length, .02), (.98, .80 * length, .72)), .35),
          (-1.3, -1.7, -1.), (1.3, 1.9, 1.), bodym, .035, b)
    return b

def pose(name):
    root = node((0, 0, 0))
    def leg(a, b): solid('leg', lambda x, y, z: capsule(x, y, z, a, b, .36, .26), [min(p, q) - .45 for p, q in zip(a, b)], [max(p, q) + .45 for p, q in zip(a, b)], plain, .035, root)
    if name == 'sleep':
        # On his back with a very full belly in the air.
        b = node((0, .75, .55), root)
        solid('body', lambda x, y, z: ell(x, y, z, (0, .05, 0), (1.22, 1.12, .78)), (-1.4, -1.3, -.9), (1.4, 1.3, .9), plain, .035, b)
        solid('belly', lambda x, y, z: ell(x, y, z, (0, .12, .36), (.92, .90, .62)), (-1.1, -.9, -.4), (1.1, 1.2, 1.1), cream, .03, b)
        ball((0, .10, .975), (.07, .09, .02), pink, b)
        for sx in (-1, 1):
            leg((sx * .75, .2, .6), (sx * 1.3, -.05, .95)); paw(sx * 1.34, -.12, 1.05, sx * rad(-35), root, True)
            leg((sx * .75, 1.35, .6), (sx * 1.22, 1.85, .85)); paw(sx * 1.26, 1.94, .95, sx * rad(35) + math.pi, root, True)
        tail(root, (0, 1.75, .25), rad(35), root)
        head = node((0, -.66, .95), root, (rad(12), 0, rad(13)))
        puppy_head(head, 'sleep', 'tongue', -.15, .5)
        collar(root, (0, .02, .7), rad(20), .92)
        return root
    swing = {'wiggle0': -1, 'wiggle1': 1}.get(name, 0)
    run = name in ('run0', 'run1')
    length = {'run0': 1.14, 'run1': .9, 'skid': .9}.get(name, 1.)
    hx, hy, hz = 0, -.55, 1.28
    front, back, fw, bw = -1.55, 1.45, .66, .86
    if name == 'run0': front, back, fw, bw = -1.9, 2.05, .62, .66
    if name == 'run1': front, back, fw, bw = -1.1, .95, .95, 1.02
    if name == 'skid': front, back, fw, bw = -1.8, 1.25, 1.12, 1.05; hy = -.4
    if name == 'eat': front, hz, hy = -1.55, 1.0, -.72; fw = .95
    if swing: hz, hy = 1.1, -.62
    by = .75 + (.12 if name == 'run0' else 0)
    bx = swing * .26
    body(root, (bx, by, .72 + (.16 if swing else 0)), rad(swing * 17), length)
    for sx in (-1, 1):
        leg((sx * .55, -.05, .6), (sx * fw, front + .12, .3)); paw(sx * fw, front, .3, sx * rad(14 if name == 'skid' else 5), root)
        leg((sx * .6 + bx * 1.4, by + .4, .6), (sx * bw + bx * 1.6, back, .3)); paw(sx * bw + bx * 1.7, back + (.08 if name == 'run0' else 0), .3, rad(swing * 12) + (math.pi if run and name == 'run0' else 0), root, run and name == 'run0')
    tail(root, (bx * 2.1, by + .9 * length, .95), rad(-swing * 34 if swing else (14 if run else -10)), root)
    head = node((hx, hy, hz), root, (rad(30 if name != 'eat' else 20), rad(-swing * 7), rad(-swing * 7 + (9 if name == 'wait' else 0))))
    look = dict(wait=('open', 'tongue', 0., 0.), wiggle0=('open', 'tongue', .12, 0.), wiggle1=('open', 'tongue', .12, 0.),
                run0=('open', 'flap', 1., 0.), run1=('happy', 'flap', .45, 0.), skid=('squeeze', 'open', .8, 0.),
                eat=('happy', 'shut', .1, 1.), lick=('happy', 'huge', .35, .3))[name]
    puppy_head(head, *look)
    collar(root, (0, .12 if name != 'eat' else -.05, .86), rad(20), 1.12)
    if name == 'eat':
        for i in range(34):
            a, q = R.uniform(0, 6.3), R.uniform(.15, .75); s = R.uniform(.03, .08)
            ball((q * math.cos(a) * .9, -.62 + q * math.sin(a) * .55, 1.10 - q * .2), (s, s * .8, s * .6), bun if i % 3 else lettuce, head)
    return root

# ---------- food, with faces
def noisy(name, lo, hi, scale, color_stops, bump=.35, **kw):
    m = Mat(name, lo, **kw); _, co = m.xyz()
    n = m.add('ShaderNodeTexNoise', i_Scale=scale, i_Detail=4.); m.link(co, n.inputs['Vector'])
    m.color(m.ramp(n.outputs[0], color_stops)); m.bump(n.outputs[0], bump, .05); return m
bun = noisy('bun', '#e8a045', None, 1.8, [(.3, '#d47f26'), (.55, '#eda046'), (.75, '#f8bc66')], .2, rough=.28, coat=.6, sss=.2, sss_r=(1, .6, .3))
patty = noisy('patty', '#6b3015', None, 7., [(.3, '#3d170a'), (.6, '#7a3a19'), (.8, '#a35526')], .7, rough=.45, coat=.3)
lettuce = noisy('lettuce', '#67c23a', None, 3., [(.3, '#46a82c'), (.65, '#8edb45')], .3, rough=.35, coat=.4, sss=.3, sss_r=(.5, 1, .2))
tomato = Mat('tomato', '#ee3a2c', rough=.18, coat=.8, sss=.3)
cheesem = Mat('cheese', '#ffc21f', rough=.28, coat=.5, sss=.2)
sesame = Mat('sesame', '#fff0c8', rough=.35, coat=.4)

def face(at, parent, s=1., rot=(rad(24), 0, 0)):
    """A small happy face, on whatever surface is at `at`."""
    f = node(at, parent, rot); f.scale = (s,) * 3
    for sx in (-1, 1):
        ball((sx * .34, .02, 0), (.11, .14, .07), dark, f); ball((sx * .34 - .035, .08, .075), .036, white, f)
        ball((sx * .56, -.17, -.02), (.13, .075, .04), pink, f)
    tube([(.15 * math.cos(a), -.11 + .13 * math.sin(a), .03) for a in np.linspace(rad(205), rad(335), 9)], .03, dark, f)

def disc(r, z0, z1, mat, parent, wave=0., k=9, turn=0.):
    round_ = min(.45 * (z1 - z0), .2)
    prof = [(1e-3, z0), (r - round_, z0), (r - .03, z0 + round_ * .4), (r, (z0 + z1) / 2), (r - .03, z1 - round_ * .4), (r - round_, z1), (1e-3, z1)]
    v, f = lathe(prof, 96)
    v = [(x * (1 + wave * math.sin(math.atan2(y, x) * k + turn) * (math.hypot(x, y) / r) ** 4), y * (1 + wave * math.sin(math.atan2(y, x) * k + turn) * (math.hypot(x, y) / r) ** 4), z + wave * 1.6 * math.sin(math.atan2(y, x) * (k + 2) + turn) * (math.hypot(x, y) / r) ** 3) for x, y, z in v]
    o = obj('d', v, f, mat); o.parent = parent; return o

def burger(root):
    disc(1.22, .0, .38, bun, root)
    disc(1.36, .36, .50, lettuce, root, .09, 11)
    disc(1.20, .48, .80, patty, root, .015, 17)
    o = obj('slice', [(-1.02, -1.02, .83), (1.02, -1.02, .83), (1.02, 1.02, .83), (-1.02, 1.02, .83)], [(0, 1, 2, 3)], cheesem, root, False)
    o.matrix_parent_inverse.identity(); o.rotation_euler.z = rad(40); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .07; b = o.modifiers.new('b', 'BEVEL'); b.width = .03
    disc(1.12, .84, .98, tomato, root, .01)
    solid('top', lambda x, y, z: smax(ell(x, y, z, (0, 0, .98), (1.18, 1.18, .95)), 1.0 - z, .12), (-1.4, -1.4, .9), (1.4, 1.4, 2.05), bun, .03, root)
    for i in range(46):
        a = R.uniform(0, 6.3); q = R.uniform(0, .86); x, y = 1.18 * q * math.cos(a), 1.18 * q * math.sin(a)
        if y < .1 and abs(x) < .85: continue     # Not on his face.
        ball((x, y, .98 + .95 * math.sqrt(1 - q * q)), (.075, .045, .03), sesame, root, (math.atan2(-y, 3), math.atan2(x, 1.6), a))
    face((0, -.62, 1.74), root, 1.05, (rad(34), 0, 0))

def pancakes(root):
    cake = noisy('cake', '#f2b252', None, 2.4, [(.35, '#e59a38'), (.6, '#f4b654'), (.8, '#ffd07a')], .2, rough=.45, coat=.2, sss=.25, sss_r=(1, .6, .3))
    edge = Mat('cakeedge', '#ffe1a0', rough=.7, sss=.3, sss_r=(1, .7, .4))
    for i, (dx, dy) in enumerate(((0, 0), (.05, .03), (-.04, -.02))):
        c = node((dx, dy, i * .34), root); disc(1.28 - i * .03, 0, .26, edge, c, .008, 7, i); disc(1.22 - i * .03, .22, .36, cake, c, .008, 7, i)
    syrup = Mat('syrup', '#a8480a', rough=.04, coat=1.); syrup.b.inputs['Transmission Weight'].default_value = .25
    solid('syrup', lambda x, y, z: smin(smin(smin(ell(x, y, z, (0, .14, 1.05), (.86, .74, .09)), capsule(x, y, z, (.5, .3, 1.05), (1.17, .42, 1.0), .2, .12), .15),
          capsule(x, y, z, (1.19, .43, 1.02), (1.2, .44, .55), .12, .15), .08), smin(capsule(x, y, z, (-.5, .25, 1.05), (-1.15, .15, 1.0), .2, .12), capsule(x, y, z, (-1.18, .15, 1.0), (-1.18, .15, .7), .11, .14), .08), .15),
          (-1.5, -.9, .3), (1.5, 1.1, 1.25), syrup, .025, root)
    butter = Mat('butter', '#ffe36a', rough=.3, coat=.4, sss=.3)
    solid('butter', lambda x, y, z: sup(x, y, z, (.02, .34, 1.22), (.30, .27, .13), 5.), (-.4, -.1, 1.), (.45, .75, 1.45), butter, .02, root)
    berry = Mat('blue', '#3b4bb8', rough=.3, coat=.6)
    for x, y in ((-.55, .55), (.6, .6), (-.38, .72)): ball((x, y, 1.22), .15, berry, root)
    face((0, -.40, 1.16), root, 1.05, (rad(8), 0, 0))

def cupcake(root):
    paper = Mat('paper', '#4cc3c9', rough=.4, coat=.4)
    v, f = lathe([(1e-3, 0), (.90, .0), (1.20, .80), (1.12, .86), (1e-3, .84)], 120)
    v = [(x * (1 + .045 * math.sin(math.atan2(y, x) * 26)), y * (1 + .045 * math.sin(math.atan2(y, x) * 26)), z) for x, y, z in v]; o = obj('cup', v, f, paper, None, False); o.parent = root
    frost = Mat('frost', '#ff8cc0', rough=.3, coat=.4, sss=.35, sss_r=(1, .4, .5))
    for r, z, t in ((1.0, .98, .34), (.74, 1.36, .30), (.46, 1.68, .26)):
        tube([(r * math.cos(a), r * math.sin(a), z + .04 * math.sin(a * 2)) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], t, frost, root, True)
        ball((0, 0, z), (r, r, t), frost, root)
    ball((0, .06, 2.02), .27, tomato, root); tube([(.02, .06, 2.24), (.10, .12, 2.45), (.28, .16, 2.55)], .035, lettuce, root)
    cols = [Mat(f's{i}', c, rough=.3, coat=.5) for i, c in enumerate(('#ffd23f', '#3fd0ff', '#ffffff', '#7ee04f', '#8a5cf0'))]
    for i in range(70):
        a = R.uniform(0, 6.3); q = R.uniform(.45, 1.22)
        if -2.4 < math.atan2(math.sin(a), math.cos(a)) < -.7 and q > .5: continue
        z = 1.47 + (1.0 - q) * .88 if q < 1 else 1.42 - (q - 1.0) * .8
        tube([(q * math.cos(a) - .06 * math.cos(i), q * math.sin(a) - .06 * math.sin(i), z), (q * math.cos(a) + .06 * math.cos(i), q * math.sin(a) + .06 * math.sin(i), z)], .03, cols[i % 5], root)
    face((0, -.98, 1.42), root, .95, (rad(42), 0, 0))

def drumstick(root):
    skin_ = noisy('skin', '#d4791f', None, 2.2, [(.3, '#a9500f'), (.55, '#db8225'), (.8, '#f7ad48')], .5, rough=.25, coat=.7, sss=.2, sss_r=(1, .5, .2))
    bone_ = Mat('bone', '#fff4da', rough=.3, coat=.5, sss=.3)
    d = node((-.1, -.1, .0), root, (0, 0, rad(32)))
    solid('meat', lambda x, y, z: smin(ell(x, y, z, (-.35, 0, .70), (1.02, .92, .72)), capsule(x, y, z, (-.1, 0, .66), (.85, 0, .50), .62, .26), .3), (-1.6, -1.2, -.1), (1.3, 1.2, 1.6), skin_, .03, d)
    tube([(.8, 0, .50), (1.25, 0, .42), (1.62, 0, .42)], .16, bone_, d)
    for sy in (-1, 1): ball((1.68, sy * .17, .42), .23, bone_, d)
    face((-.45, -.45, 1.33), root, 1.0, (rad(30), 0, rad(0)))

def plate(root):
    china = Mat('china', '#fff8ee', rough=.12, coat=1.); rim = Mat('rim', '#3fa7ff', rough=.15, coat=1.)
    v, f = lathe([(1e-3, .02), (1.45, .02), (1.62, .09), (1.92, .16), (1.98, .14), (1.95, .08), (1.6, 0)], 160); obj('p', v, f, china).parent = root
    for r, t, z in ((1.93, .045, .165), (1.55, .02, .075)): tube([(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], t, rim, root, True)

def dome(root):
    steel = Mat('steel', '#cddcf2', rough=.12, metal=1.)
    v, f = lathe([(1.98, .0), (1.98, .1), (1.82, .16)] + [(1.78 * math.cos(a), .16 + 1.55 * math.sin(a)) for a in np.linspace(0, rad(89.9), 30)], 160); obj('dome', v, f, steel).parent = root
    for r, z, t in ((1.94, .09, .085), (1.55, .93, .025)): tube([(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], t, goldm, root, True)
    ball((0, 0, 1.76), (.28, .28, .12), goldm, root); ball((0, 0, 2.02), .25, goldm, root)
    face((0, -1.22, 1.33), root, 1.15, (rad(45), 0, 0))

def bigtongue(root):
    solid('t', lambda x, y, z: smax(smin(ell(x, y, z, (0, -.35, .3), (1.25, 1.35, .46)), capsule(x, y, (z - .3) * 2.2, (0, 0, 0), (0, 1.5, 0), .9, .75) / 2.2, .3), -ell(x, y, z, (0, -.2, .82), (.07, 1.2, .14)), .12),
          (-1.5, -1.9, -.3), (1.5, 2.4, .9), noisy('lick', '#ff6d88', None, 9., [(.3, '#f5597a'), (.7, '#ff8198')], .6, rough=.2, coat=.8, sss=.35, sss_r=(1, .3, .25)), .03, root)

# ---------- light
def lamps(k=1.):
    area((-6., -5., 10.), (0, 0, .5), 4., '#fff0dc', 1100 * k); area((8., 3., 6.), (0, 0, .5), 3., '#ffc48a', 500 * k); area((-4., 8., 5.), (0, 0, .5), 3., '#a8dcff', 650 * k); area((3., -9., 3.), (0, 0, .5), 5., '#ffe0e8', 250 * k)
    w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#ffe2c8'); w.node_tree.nodes['Background'].inputs[1].default_value = .42
def top_down(px, across, elev, look, spp):
    """A square ortho picture, px across, holding `across` units."""
    setup(1., spp, True); S.render.resolution_x = S.render.resolution_y = px; S.view_settings.exposure = 0
    cam.type = 'ORTHO'; cam.ortho_scale = across; cam.dof.use_dof = False
    look = Vector(look); C.location = look + 20 * Vector((0, -math.cos(elev), math.sin(elev))); C.rotation_euler = (look - C.location).to_track_quat('-Z', 'Y').to_euler()
def clear(keep):
    for o in list(col.objects):
        if o not in keep: bpy.data.objects.remove(o)

if MODE == 'sprites':
    lamps()
    keep = set(col.objects)
    k = .6 if QUICK else 1.
    for n in (ONLY or SPRITES):
        clear(keep); R.seed(11)
        if n in FRAMES:
            pose(n); top_down(int(520 * k), 5.6, rad(70), (0, .05, .7), 24 if QUICK else 64)
        else:
            root = node((0, 0, 0))
            if n == 'tongue': bigtongue(root); top_down(int(380 * k), 4.6, rad(80), (0, .25, .3), 24 if QUICK else 56)
            elif n in ('plate', 'dome'): w.node_tree.nodes['Background'].inputs[1].default_value = .65 if n == 'dome' else .42; globals()[n](root); top_down(int(440 * k), 4.4, rad(68), (0, 0, .45 if n == 'dome' else 0), 24 if QUICK else 64)
            else: globals()[n](root); top_down(int(340 * k), 3.6, rad(62), (0, 0, .8), 24 if QUICK else 64)
        render('puppy-' + n)

if MODE == 'menu':
    lamps(.95); ground_ = obj('ground', [(-30, -30, -.02), (30, -30, -.02), (30, 30, -.02), (-30, 30, -.02)], [(0, 1, 2, 3)], Mat('g')); ground_.is_shadow_catcher = True
    # A round gingham mat, the puppy peeping over his lunch.
    m = Mat('mat', rough=.75); (x, y, _), co = m.xyz()
    f = lambda v: m.math('GREATER_THAN', m.math('SINE', m.math('MULTIPLY', v, math.pi / .42)), 0.)
    m.color(m.ramp(m.math('MULTIPLY', m.math('ADD', f(x), f(y)), .5), [(0., '#fff4e2'), (.5, '#ff7d86'), (1., '#e23b52')], False))
    v, fa = lathe([(1e-3, .10), (3.0, .10), (3.12, .06), (3.1, .0)], 160); obj('m', v, fa, m)
    tube([(3.08 * math.cos(a), 3.08 * math.sin(a), .08) for a in np.linspace(0, 2 * math.pi, 60, endpoint=False)], .07, cream, None, True)
    p = pose('wait'); p.location = (-.25, .42, .08); p.scale = (.95,) * 3
    pl = node((.95, -1.62, .10)); pl.scale = (.66,) * 3; plate(pl); bg = node((0, 0, .1), pl); burger(bg)
    aim((0, -.12, .75), rad(48), 15, 6.9); cam.dof.use_dof = False
    setup(.5 if QUICK else 1., 32 if QUICK else 96, True, (-500, -500, 500, 500)); S.view_settings.exposure = 0; render('menu-puppy')

if MODE == 'table':
    area((-7, 9, 13), (0, 0, 0), 5., '#fff0d0', 2800); area((9, -7, 8), (0, 0, 0), 4., '#ffb08a', 700); area((8, 10, 7), (0, 0, 0), 4., '#bfe6ff', 600)
    w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#ffe6c4'); w.node_tree.nodes['Background'].inputs[1].default_value = .45
    def sheet(name, half_w, half_h, z, mat, wrinkle):
        nx, ny = int(half_w * 18), int(half_h * 18); gx, gy = np.linspace(-half_w, half_w, nx), np.linspace(-half_h, half_h, ny); X, Y = np.meshgrid(gx, gy)
        Z = z + wrinkle * (np.sin(X * 1.3 + Y * .6) + np.sin(Y * 1.7 - X * .5))
        obj(name, np.c_[X.ravel(), Y.ravel(), Z.ravel()], [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)], mat)
    grass = noisy('grass', '#4f9a35', None, 9., [(.3, '#2f7426'), (.55, '#58a838'), (.75, '#8fce4c')], 1., rough=.8)
    sheet('grass', 8, 13, -.15, grass, .01)
    blade = [Mat(f'b{i}', c, rough=.5, coat=.2) for i, c in enumerate(('#4c9c33', '#6dbb3f', '#90cf4a'))]
    for i in range(2600):
        x, y = R.uniform(-7, 7), R.uniform(-12, 12)
        if abs(x) < 4.95 and abs(y) < 10.8: continue
        a = R.uniform(0, 6.3); tube([(x, y, -.1), (x + .12 * math.cos(a), y + .12 * math.sin(a), .08), (x + .32 * math.cos(a), y + .32 * math.sin(a), .12)], .028, blade[i % 3], None)
    cl = Mat('cloth', rough=.85, sss=.05); (x, y, _), co = cl.xyz(); cl.b.inputs['Sheen Weight'].default_value = .3
    f = lambda v: cl.math('GREATER_THAN', cl.math('SINE', cl.math('MULTIPLY', v, math.pi / .62)), 0.)
    n = cl.add('ShaderNodeTexNoise', i_Scale=30.); cl.link(co, n.inputs['Vector']); cl.bump(n.outputs[0], .3, .02)
    cl.color(cl.ramp(cl.math('MULTIPLY', cl.math('ADD', f(x), f(y)), .5), [(0., '#fbf1dc'), (.5, '#a5dccd'), (1., '#5bbcae')], False))
    sheet('cloth', 5.0, 10.9, 0., cl, .018)
    hem = Mat('hem', '#fff4de', rough=.8)
    for sx in (-5.0, 5.0): tube([(sx, t, .03) for t in np.linspace(-10.9, 10.9, 30)], .09, hem, None)
    for sy in (-10.9, 10.9): tube([(t, sy, .03) for t in np.linspace(-5, 5, 14)], .09, hem, None)
    for i in range(70):   # Daisies in the grass.
        x = R.choice((-1, 1)) * R.uniform(5.2, 6.7); y = R.uniform(-11, 11)
        for k in range(7): a = k * 2 * math.pi / 7; ball((x + .13 * math.cos(a), y + .13 * math.sin(a), .1), (.11, .055, .02), milk, None, (0, 0, a))
        ball((x, y, .13), .07, cheesem, None)

    # Things round the edges, clear of the run down the middle.
    def thing(at, s, turn=0.):
        e = node(at, None, (0, 0, turn)); e.scale = (s,) * 3; return e
    berry = Mat('straw', '#e8283c', rough=.25, coat=.7, sss=.2)
    def strawberry(x, y, a):
        e = thing((x, y, .25), .42, a)
        solid('sb', lambda x, y, z: smin(ell(x, y, z, (0, .2, 0), (.75, .6, .55)), capsule(x, y, z, (0, 0, 0), (0, -.8, -.05), .5, .12), .3), (-.9, -1.1, -.7), (.9, .9, .7), berry, .03, e)
        for i in range(16): u, v_ = R.uniform(-.5, .5), R.uniform(-.55, .55); ball((u, v_, .48 - .25 * u * u - .1 * v_ * v_), (.03, .05, .03), sesame, e)
        for i in range(5): t = i * 1.26; tube([(0, .7, .25), (.25 * math.cos(t), .78 + .2 * math.sin(t), .4), (.55 * math.cos(t), .8 + .4 * math.sin(t), .25)], .07, lettuce, e)
    for x, y, a in ((-4.45, 1.0, .5), (-4.05, .35, -.6), (-4.6, .15, 2.0), (4.4, -6.9, 1.0), (3.2, 8.6, 2.6)): strawberry(x, y, a)
    def apple(x, y, color):
        e = thing((x, y, .55), 1.)
        am = Mat('apple' + color, color, rough=.16, coat=.9, sss=.2)
        solid('a', lambda x, y, z: smax(smin(ell(x, y, z, (-.17, 0, 0), (.55, .62, .55)), ell(x, y, z, (.17, 0, 0), (.55, .62, .55)), .2), -ell(x, y, z, (0, 0, .62), (.16, .16, .2)), .1), (-.9, -.8, -.7), (.9, .8, .7), am, .03, e)
        tube([(0, 0, .42), (.05, .03, .68), (.16, .08, .82)], .04, patty, e); ball((.28, .12, .72), (.22, .11, .03), lettuce, e, (0, 0, .5))
        face((0, -.34, .50), e, .6, (rad(28), 0, 0))
    apple(4.4, 1.3, '#e83340'); apple(4.3, .15, '#8fd13c')
    for x, y, t, k in ((-3.9, -8.3, .3, pancakes), (3.7, 7.6, -.4, burger), (-3.5, 8.6, .2, cupcake)):
        e = thing((x, y, .12), .72, t); pl = thing((x, y, .03), .72, t); plate(pl); k(e)
    basket = noisy('weave', '#c98a3e', None, 8., [(.35, '#a96a26'), (.65, '#e0a652')], .6, rough=.6)
    e = thing((3.6, -9.0, 0), 1., -.3)
    solid('bk', lambda x, y, z: smax(sup(x, y, z, (0, 0, .5), (1.6, 1.2, .7), 5.), -sup(x, y, z, (0, 0, 1.1), (1.35, .95, .7), 5.), .08), (-1.8, -1.4, -.3), (1.8, 1.4, 1.4), basket, .04, e)
    for k in (0, 1, 2): tube([(sup_x, -1.2 + 0, .2 + k * .35) for sup_x in np.linspace(-1.45, 1.45, 8)], .11, basket, e)
    tube([(-1.5, 0, .9), (-1.0, 0, 2.0), (0, 0, 2.3), (1.0, 0, 2.0), (1.5, 0, .9)], .13, basket, e)
    for x, y in ((-.6, .2), (.5, -.2), (.2, .45)): ball((x, y, .75), .45, tomato if x > 0 else cheesem, e)
    bread = thing((-.1, -.2, 1.0), 1., .7); solid('bread', lambda x, y, z: capsule(x, y, z, (-1.1, 0, 0), (1.1, 0, .1), .33, .33), (-1.6, -.5, -.5), (1.6, .5, .6), bun, .03, bread); bread.parent = e
    e = thing((-4.35, -3.6, .06), 1., .15)   # A napkin and a wooden fork.
    nap = Mat('nap', '#ff8d93', rough=.85)
    solid('nk', lambda x, y, z: sup(x, y, z, (0, 0, 0), (.62, 1.25, .06), 8.), (-.7, -1.35, -.1), (.7, 1.35, .1), nap, .025, e)
    wood = Mat('wood', '#e3b777', rough=.45, coat=.3)
    tube([(0, -.95, .16), (0, .2, .16)], .09, wood, e); ball((0, .42, .16), (.24, .3, .06), wood, e)
    for i in (-1, 0, 1): tube([(i * .14, .45, .16), (i * .15, .95, .16)], .048, wood, e)
    cookie = noisy('cookie', '#d69545', None, 4., [(.35, '#bd7a30'), (.65, '#e8ac58')], .6, rough=.6)
    for x, y in ((4.5, -2.9), (4.15, -3.7)):
        e = thing((x, y, .03), .5, x)
        disc(1.0, 0, .35, cookie, e, .02, 7)
        for i in range(10): a, q = R.uniform(0, 6.3), .75 * math.sqrt(R.random()); ball((q * math.cos(a), q * math.sin(a), .36), (.13, .12, .08), patty, e)

    cam.type = 'PERSP'; aim((0, 0, 0), rad(89.9), 40, 10.); cam.dof.use_dof = False
    setup(.4 if QUICK else 1.2, 24 if QUICK else 56); S.view_settings.exposure = -.18; render('puppy-table')
