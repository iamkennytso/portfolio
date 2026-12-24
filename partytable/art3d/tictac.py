"""Candy Tac Toe: the sweet-shop table, the napkin, the pieces, the milkshake glass and the menu picture.
tictac.py [quick] [table|board|pieces|shake|menu|pack ...]   100 game units are 1 here."""
import sys; args = sys.argv[1:]; quick = 'quick' in args; sys.argv[1:] = ['none']
from sushi import *
from PIL import Image, ImageFilter
WHAT = [a for a in args if a != 'quick'] or ['table', 'board', 'pieces', 'shake', 'menu', 'pack']
for o in list(col.objects):
    if o is not C: bpy.data.objects.remove(o)

ink = Mat('ink2', '#2a0d1c', rough=.12, coat=1.); white = Mat('white2', '#ffffff', rough=.1, emit='#ffffff', power=.7)
blush = Mat('blush2', '#ff9db4', rough=.5); mouth = Mat('mouth2', '#5a0a22', rough=.35, coat=.5); drop_ = Mat('sweat', '#bfeaff', rough=.04, coat=1., emit='#7fd0ff', power=.25)
cherry = Mat('cherry', '#e00f2c', rough=.14, coat=1., sss=.3, sss_r=(1, .15, .1))
stick = Mat('stick', '#f0182f', rough=.2, coat=1.)
(cx_, cy_, _), _c = stick.xyz(); stick.color(stick.mix(stick.math('GREATER_THAN', stick.math('SINE', stick.math('MULTIPLY', stick.math('ADD', cx_, stick.math('MULTIPLY', cy_, .25)), 24.)), .78), '#f0182f', '#fff2ee'))      # Candy stripes.
knob = Mat('knob', '#ff3b45', rough=.14, coat=1.)
stem = Mat('stem', '#4f9a2c', rough=.4, coat=.3)
gummy = Mat('gummy', '#0f7dff', rough=.12, coat=1., sss=.35, sss_r=(.1, .5, 1))
sugar = Mat('sugar', '#d9f1ff', rough=.2, coat=1.)
cream = Mat('cream', '#fff1d8', rough=.8); line = Mat('line', '#4a1747', rough=.35, coat=.6)
chrome = Mat('chrome2', '#eceef2', rough=.12, metal=1.)
glass = Mat('glass2', '#e6fbff', rough=.02, coat=1.); glass.b.inputs['Transmission Weight'].default_value = .96; glass.b.inputs['IOR'].default_value = 1.2
pink = Mat('pink', '#ff6fae', rough=.22, coat=1.); teal = Mat('teal', '#2fc9c0', rough=.22, coat=1.); sun = Mat('sun', '#ffc93d', rough=.22, coat=1.); grape = Mat('grape', '#a86cf0', rough=.22, coat=1.)
whip = Mat('whip', '#fff7ec', rough=.55, sss=.3, sss_r=(1, .8, .7))

def wipe():
    for o in list(col.objects):
        if o is not C: bpy.data.objects.remove(o)
def world(c, k):
    n = w.node_tree.nodes['Background']; n.inputs[0].default_value = srgb(c); n.inputs[1].default_value = k
def catcher(z):
    o = obj('ground', [(-30, -30, z), (30, -30, z), (30, 30, z), (-30, 30, z)], [(0, 1, 2, 3)], Mat('g')); o.is_shadow_catcher = True
def studio(k=1.):
    area((-4., 3.5, 7.5), (0, 0, 0), 3., '#fff0dc', 750 * k); area((5., -3., 5.), (0, 0, 0), 2.5, '#ffb3c8', 280 * k)
    area((4.5, 4.5, 3.), (0, 0, 0), 2., '#b9a0ff', 260 * k); world('#6a4560', .55)
def box(at, r, mat, parent=None, p=6., step=.02):
    o = solid('b', lambda x, y, z: sup(x, y, z, (0, 0, 0), r, p), [-v - .06 for v in r], [v + .06 for v in r], mat, step, parent, 2); o.location = at; return o

# ---------- faces, looking straight up
def eye(e, x, y, z, mood, s=1.):
    if mood == 'happy':
        tube([(x - .13 * s, y - .04, z), (x - .06 * s, y + .07 * s, z + .03), (x + .06 * s, y + .07 * s, z + .03), (x + .13 * s, y - .04, z)], .035 * s, ink, e)
    elif mood == 'scared':
        blob((x, y, z), (.16 * s, .18 * s, .08), white, e); blob((x, y - .01, z + .075), (.062 * s, .072 * s, .035), ink, e); blob((x - .02, y + .02, z + .11), (.022, .022, .012), white, e)
    else:
        blob((x, y, z), (.115 * s, .14 * s, .08), ink, e); blob((x - .035 * s, y + .05 * s, z + .075), (.04 * s, .042 * s, .015), white, e); blob((x + .042 * s, y - .045 * s, z + .072), (.02 * s, .02 * s, .01), white, e)
def lips(e, x, y, z, mood):
    if mood == 'happy': blob((x, y - .01, z), (.16, .13, .06), mouth, e); blob((x, y - .075, z + .05), (.08, .045, .025), blush, e)
    elif mood == 'scared': tube([(x - .16, y - .04, z + .02), (x - .08, y + .03, z + .05), (x, y - .04, z + .06), (x + .08, y + .03, z + .05), (x + .16, y - .04, z + .02)], .03, ink, e)
    else: tube([(x - .10, y + .03, z + .02), (x - .04, y - .035, z + .05), (x + .04, y - .035, z + .05), (x + .10, y + .03, z + .02)], .03, ink, e)
def sweat(e, x, y, z):
    blob((x, y, z), (.11, .12, .1), drop_, e); v, f = lathe([(.095 * (1 - k ** 1.3) + 1e-4, .2 * k) for k in np.linspace(0, 1, 10)])
    o = obj('tip', v, f, drop_, e); o.location = (x + .02, y + .07, z); o.rotation_euler = (-math.pi / 2, 0, .35)

def xpiece(mood, e):
    """Two candy sticks crossed, a cherry sat where they meet."""
    for k, a in enumerate((math.radians(45), math.radians(135))):
        c, s = math.cos(a), math.sin(a)
        tube([(-c * .93, -s * .93, .16 + .06 * k), (0, 0, .16 + .06 * k), (c * .93, s * .93, .16 + .06 * k)], .17, stick, e)
        for q in (-1, 1): blob((q * c * .94, q * s * .94, .16 + .06 * k), (.235, .235, .22), knob, e)
    blob((0, 0, .46), (.60, .57, .46), cherry, e)
    tube([(.04, .42, .80), (.14, .66, .92), (.36, .80, .80)], .035, stem, e); blob((.46, .80, .76), (.2, .10, .04), stem, e, (0, 0, .25))
    for s in (-1, 1):
        eye(e, s * .21, .08, .87, mood)
        blob((s * .39, -.12, .80), (.085, .055, .04), blush, e, (0, s * .5, 0))
    lips(e, 0, -.19, .87, mood)
    if mood == 'scared': sweat(e, -.62, .42, .7)

def opiece(mood, e):
    """A glossy blue ring sweet. The face wraps the ring: eyes above the hole, mouth below."""
    v, f = lathe([(.70 + .33 * math.cos(t), .28 + .30 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48)], 96); obj('ring', v, f, gummy).parent = e
    r = random.Random(3)
    for i in range(46):
        a = r.uniform(0, 6.3); t = r.uniform(.55, 2.6)
        if abs(math.cos(a)) < .72: continue      # Keeps the sugar off the face.
        q = .70 + .33 * math.cos(t); s = r.uniform(.018, .032); blob((q * math.cos(a), q * math.sin(a), .28 + .30 * math.sin(t)), (s,) * 3, sugar, e)
    for s in (-1, 1):
        eye(e, s * .24, .66, .57, mood, .95)
        blob((s * .66, .26, .55), (.09, .065, .04), blush, e, (0, s * .25, s * -.4))
    lips(e, 0, -.70, .57, mood)
    if mood == 'scared': sweat(e, -.66, .66, .56)

def make(kind, mood, at=(0, 0, 0), turn=0., size=1.):
    e = empty(kind, at); e.rotation_euler.z = turn; e.scale = (size,) * 3
    (xpiece if kind == 'x' else opiece)(mood, e); return e

def top(crop, scale, spp, name, transparent=True):
    aim((0, 0, 0), math.radians(89.9), 40, 10.); cam.dof.use_dof = False
    setup(scale * (.4 if quick else 1.), 24 if quick else spp, transparent, crop); S.view_settings.exposure = 0; render(name)

# ---------- the napkin
def napkin(z=0.):
    paper = Mat('paper2', '#fbf1e2', rough=.82, sss=.05); pn = paper.add('ShaderNodeTexNoise', i_Scale=9., i_Detail=6.); paper.bump(pn.outputs[0], .22, .04)
    for k, (turn, dz) in enumerate(((.045, -.09), (0., 0.))):
        W = 3.82; n = 26; pts = []
        for side in range(4):      # A scalloped edge all the way round.
            a = side * math.pi / 2
            for i in range(n * 8):
                t = -W + 2 * W * i / (n * 8); d = W + .06 * abs(math.sin(math.pi * i / 8))
                pts.append((t * math.cos(a) + d * math.sin(a), t * math.sin(a) - d * math.cos(a)))
        m = len(pts); v = [(x, y, z + dz) for x, y in pts] + [(x, y, z + dz - .07) for x, y in pts]
        f = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(i, i + m, (i + 1) % m + m, (i + 1) % m) for i in range(m)]
        o = obj('nap', v, f, paper, smooth=False); o.rotation_euler.z = turn
    for i in range(64):      # Pressed dimples in from the edge.
        t = -3.55 + 7.1 * (i % 16) / 16; a = (i // 16) * math.pi / 2
        blob((t * math.cos(a) + 3.55 * math.sin(a), t * math.sin(a) - 3.55 * math.cos(a), z - .005), (.075, .075, .03), cream, None)
    r = random.Random(4)
    for s in (-1, 1):      # Ruled by a steady enough hand.
        for flip in (False, True):
            pts = [(s * 1.15 + r.uniform(-.025, .025), t) for t in np.linspace(-3.25, 3.25, 8)]
            tube([((y, x) if flip else (x, y)) + (z + .015,) for x, y in pts], .085, line, None)

# ---------- milkshakes
def straw(parent, a, b, mat):
    """Striped, from a to b."""
    a, b = Vector(a), Vector(b)
    for i in range(10): tube([tuple(a.lerp(b, i / 10 + k / 20)) for k in range(3)], .09, mat if i % 2 else cream, parent)

def shake(parent, body, milk, topped=True):
    """A tall fountain glass on z = 0: a round foot and a long flared body with ribs."""
    for prof in ([(1e-3, .02), (.66, .03), (.62, .12), (.24, .22), (.20, .42)], [(.20, .42), (.50, .62), (.58, 1.2), (.72, 2.0), (.90, 2.55), (.84, 2.55), (.66, 2.0), (.50, 1.2), (1e-3, .7)]):
        v, f = lathe(prof, 72); obj('g', v, f, body).parent = parent
    for r, z in ((.90, 2.55), (.62, 1.45), (.69, 1.85)): tube([(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], .045, whip, parent, True)
    if milk:
        v, f = lathe([(1e-3, 2.3), (.80, 2.35), (1e-3, 2.36)], 72); obj('m', v, f, milk).parent = parent
    if topped:      # Whipped cream, a cherry and a straw.
        for k, (q, n, z, sz) in enumerate(((.55, 9, 2.48, .34), (.30, 6, 2.72, .30), (0, 1, 2.90, .30))):
            for i in range(n): a = i * 2 * math.pi / n + k; blob((q * math.cos(a), q * math.sin(a), z), (sz, sz, sz * .75), whip, parent)
        blob((.05, .02, 3.18), (.24, .24, .22), cherry, parent); straw(parent, (.35, -.3, 2.4), (1.15, -.95, 3.3), pink)

def lolly(at, turn, a, b):
    e = empty('lolly', at); e.rotation_euler.z = turn
    tube([(0, -.5, .1), (0, -2.0, .08)], .07, cream, e); blob((0, 0, .14), (.8, .8, .14), a, e)
    tube([((.06 + .056 * t) * math.cos(t), (.06 + .056 * t) * math.sin(t), .27) for t in np.linspace(0, 12, 70)], .07, b, e)

def wrapped(at, turn, mat):
    e = empty('sweet', at); e.rotation_euler.z = turn; blob((0, 0, .22), (.42, .3, .24), mat, e)
    for s in (-1, 1):
        obj('twist', [(s * .36, 0, .22), (s * .72, .24, .12), (s * .66, 0, .2), (s * .72, -.24, .12)], [(0, 1, 2), (0, 2, 3)], mat, smooth=False).parent = e

if 'table' in WHAT:
    wipe()
    # A sweet-shop tablecloth: soft mint and cream gingham.
    cloth = Mat('cloth', rough=.75, coat=.05); (x, y, _), co = cloth.xyz()
    check = lambda v: cloth.math('GREATER_THAN', cloth.math('SINE', cloth.math('MULTIPLY', v, math.pi / .8)), 0.)
    cloth.color(cloth.ramp(cloth.math('MULTIPLY', cloth.math('ADD', check(x), check(y)), .5), [(0., '#a9ded0'), (.5, '#63bfae'), (1., '#2f9c8d')], False))
    weave = cloth.add('ShaderNodeTexNoise', i_Scale=30.); cloth.link(co, weave.inputs['Vector']); cloth.bump(weave.outputs[0], .2, .02)
    obj('cloth', [(-16, -16, 0), (16, -16, 0), (16, 16, 0), (-16, 16, 0)], [(0, 1, 2, 3)], cloth)
    area((-6, 6, 10), (0, 0, 0), 5., '#fff0dc', 1500); area((9, -7, 8), (0, 0, 0), 4., '#ffb3c8', 600); area((7, 10, 7), (0, 0, 0), 4., '#ffe2b0', 500); world('#ffdcc8', .35)

    body = Mat('soda', '#bfeaff', rough=.05, coat=1.); body.b.inputs['Transmission Weight'].default_value = .5
    for px, py, flavour in ((-3.0, 6.9, '#ff8fc0'), (3.1, -7.3, '#8a5232')):
        e = empty('s', (px, py, 0)); shake(e, body, Mat('milk' + flavour, flavour, rough=.35, coat=.4))
    paper = Mat('doily', '#fff6ec', rough=.8)
    for px, py in ((2.7, 6.5), (-2.4, -7.5), (6.3, 1.2)):
        v, f = lathe([(1e-3, .02), (1.25, .02), (1.22, .06), (1e-3, .07)], 96); obj('d', v, f, paper).location = (px, py, 0)
        for i in range(24): a = i * 2 * math.pi / 24; blob((px + 1.24 * math.cos(a), py + 1.24 * math.sin(a), .03), (.17, .17, .03), paper, None)
    # Cookies on two of them, a swirl of sweets on the third.
    dough = Mat('dough', '#d9974a', rough=.65, sss=.2, sss_r=(1, .6, .3)); dn = dough.add('ShaderNodeTexNoise', i_Scale=9.); dough.bump(dn.outputs[0], .5, .04)
    choc = Mat('choc', '#4a2418', rough=.3, coat=.5)
    r = random.Random(11)
    for px, py in ((2.7, 6.5), (-2.4, -7.5)):
        blob((px, py, .2), (.85, .85, .2), dough, None)
        for i in range(11): a, q = r.uniform(0, 6.3), .65 * math.sqrt(r.random()); blob((px + q * math.cos(a), py + q * math.sin(a), .38 - q * q * .15), (.11, .1, .07), choc, None, (0, 0, a))
    wrapped((6.1, 1.0, 0), .5, pink); wrapped((6.6, 1.7, .1), 2.2, sun)
    lolly((1.2, 8.7, 0), 2.4, pink, cream); lolly((-6.3, 3.0, 0), -.7, sun, pink); lolly((.2, -9.4, 0), .9, grape, cream); lolly((-6.0, -2.0, 0), .5, teal, cream)
    sweets = (pink, sun, grape, cherry, whip)
    for cx, cy, n in ((.0, 6.1, 9), (.4, -6.6, 6), (6.0, -4.5, 8), (-5.9, 6.0, 7)):
        for i in range(n): blob((cx + r.uniform(-1., 1.), cy + r.uniform(-.55, .55), .12), (.2, .2, .17), sweets[i % 5], None)
    for px, py, a, m in ((-1.2, 7.9, .4, pink), (1.7, -8.6, 1.2, sun), (6.2, 4.5, .7, grape), (-.7, -7.1, 2.2, teal), (-.3, 7.5, 1.0, sun), (-6.2, -5.4, .4, pink)): wrapped((px, py, 0), a, m)
    top(None, 1., 64, 'tictac-table', False)

if 'board' in WHAT:
    wipe(); area((-6, 6, 10), (0, 0, 0), 4., '#ffeed8', 1500); area((8, -6, 8), (0, 0, 0), 4., '#ffb8c8', 500); world('#8a6a70', .55)
    napkin(); catcher(-.2); top((-410, -410, 410, 410), 1.25, 64, 'tictac-board')

if 'pieces' in WHAT:
    for kind in 'xo':
        for mood in ('calm', 'scared', 'happy'):
            wipe(); studio(); make(kind, mood); catcher(0.); top((-130, -130, 130, 130), 1.5, 80, f'tictac-{kind}' + ('' if mood == 'calm' else '-' + mood))

if 'shake' in WHAT:
    wipe(); studio(1.2)
    e = empty('g', (0, 0, 0))
    frost = Mat('frost', '#d6f4ff', rough=.08, coat=1., emit='#8fc8e8', power=.2); frost.b.inputs['Transmission Weight'].default_value = .4
    shake(e, frost, None, False); straw(e, (.1, -.1, 1.0), (.75, -.75, 3.7), pink)
    # Lying on its side, mouth toward the bottom of the screen and a little up to the camera.
    e.rotation_euler = (math.radians(62), 0, 0); e.location = (0, 1.15, 1.0)
    top((-180, -180, 180, 180), 1.5, 80, 'tictac-shake')

if 'menu' in WHAT:
    wipe()
    area((-4., -5., 7.5), (0, 0, .5), 3.2, '#ffe6c4', 850); area((5., 4.5, 5.), (0, 0, .5), 2.5, '#ff9ac0', 420); area((-5.6, 3.6, 3.6), (0, 0, .6), 2.2, '#b98bff', 380); world('#6a4560', .5)
    e = empty('nap', (0, 0, 0)); before = set(col.objects); napkin()
    for o in set(col.objects) - before:
        if o.parent is None: o.parent = e
    e.scale = (.8,) * 3; e.rotation_euler.z = math.radians(-9)
    a = math.radians(-9)
    def spot(cx, cy): x, y = cx * 2.3 * .8, cy * 2.3 * .8; return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), .02)
    make('x', 'happy', spot(-1, 1), a, .9); make('x', 'calm', spot(0, 0), a, .9); make('x', 'happy', spot(1, -1), a, .9)
    make('o', 'scared', spot(1, 1), a, .9); make('o', 'calm', spot(-1, -1), a, .9)
    catcher(-.2); aim((0, -.1, .1), math.radians(58), 22, 7.1); cam.dof.use_dof = False
    setup(.45 if quick else 1., 24 if quick else 96, True, (-500, -500, 500, 500)); render('menu-tictac')

if 'pack' in WHAT:
    H = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(H, '..', 'public', 'art')
    im = lambda n, m='RGBA': Image.open(os.path.join(OUT, n + '.png')).convert(m)
    def save(i, n, q=86): i.save(f'{P}/{n}.webp', quality=q, method=6)
    c = im('tictac-table', 'RGB'); cw, ch = c.size; X, Y = np.meshgrid((np.arange(cw) + .5) / cw * 1350 - 675, (np.arange(ch) + .5) / ch * 2300 - 1150)
    shade = 1 - .55 * np.clip((np.hypot(X, Y * .72) - 480) / 480, 0, 1) ** 1.3
    a = np.dstack([np.asarray(c, float) * shade[..., None], 255 * np.clip((675 - np.abs(X)) / 110, 0, 1)])
    save(Image.fromarray(a.clip(0, 255).astype('uint8'), 'RGBA'), 'tictac-table', 82)
    save(c.crop((0, (ch - cw) // 2, cw, (ch + cw) // 2)).resize((64, 64)).filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .6)), 'tictac-table-far')
    def soft(t):
        """Fades a shadow out before the edge of its picture, so no square shows."""
        a = np.asarray(t).astype(float); h, w_ = a.shape[:2]; Y, X = np.mgrid[0:h, 0:w_]
        a[..., 3] = np.clip((a[..., 3] - 26) * 255 / 229, 0, 255)      # The catcher leaves a faint haze everywhere.
        edge = np.clip(np.minimum(np.minimum(X, w_ - 1 - X), np.minimum(Y, h - 1 - Y)) / (w_ * .08), 0, 1); k = a[..., 3] / 255
        a[..., 3] *= edge + (1 - edge) * np.clip((k - .6) / .3, 0, 1)
        return Image.fromarray(a.round().astype('uint8'), 'RGBA')
    for n in ['tictac-board', 'tictac-shake', 'menu-tictac'] + [f'tictac-{k}{m}' for k in 'xo' for m in ('', '-scared', '-happy')]: save(soft(im(n)), n, 88)
    print({f: os.path.getsize(f'{P}/{f}') // 1024 for f in sorted(os.listdir(P)) if 'tictac' in f}, 'KB')
