"""Noodle Jump. rope.py cats|things|room|menu [quick] [names], then rope.py pack. Seen from straight above, 100 game units are 1 in the room."""
import sys, os
job = sys.argv[1]; quick = 'quick' in sys.argv; ONLY = [a for a in sys.argv[2:] if a != 'quick']; sys.argv[1:] = ['none']
HERE = os.path.dirname(os.path.abspath(__file__))
# The players' colours, in the order of PLAYERS, a touch deeper so the lit side keeps its hue.
FUR = ['#f0334a', '#2b90f5', '#ffe21a', '#38bd5e', '#9d62f5', '#ff8414', '#ff74b8', '#12b8b0']
POSES = ('calm', 'happy', 'shock', 'head')

def pack():
    import numpy as np
    from PIL import Image, ImageFilter
    O = os.path.join(HERE, 'out'); P = os.path.join(HERE, '..', 'public', 'art')
    save = lambda i, n, q: i.save(f'{P}/{n}.webp', quality=q, method=6)
    im = lambda n, m='RGBA': Image.open(f'{O}/{n}.png').convert(m)
    for c in range(8):
        for p in POSES: save(im(f'rope-cat{c}-{p}'), f'rope-cat{c}-{p}', 78)
    for n in ('rope-moustache', 'rope-wrap', 'rope-chef', 'rope-bowl'): save(im(n), n, 84)
    save(im('menu-rope'), 'menu-rope', 88)
    # The room, see-through at the sides where only a wide window ever shows, darker towards the ends, and its blurred copy.
    c = im('rope-room', 'RGB'); w, h = c.size; x = (np.arange(w) + .5) / w * 1350 - 675; y = (np.arange(h) + .5) / h * 2300 - 1150; X, Y = np.meshgrid(x, y)
    a = np.asarray(c, float) * (1 - .45 * np.clip((np.hypot(X, Y * .72) - 500) / 480, 0, 1) ** 1.3)[..., None]
    save(Image.fromarray(np.dstack([a, 255 * np.clip((675 - np.abs(X)) / 100, 0, 1)]).clip(0, 255).astype('uint8'), 'RGBA'), 'rope-room', 68)
    save(c.crop((0, (h - w) // 2, w, (h + w) // 2)).resize((64, 64)).filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * .55)), 'rope-room-far', 80)
    f = [f for f in os.listdir(P) if f.startswith(('rope-', 'menu-rope'))]; print(sum(os.path.getsize(f'{P}/{q}') for q in f) // 1024, 'KB in', len(f))

if job == 'pack': pack(); sys.exit()

from sushi import *
from shapes import smin, smax, ell, capsule
import math, random, numpy as np
R = random.Random(11)

def clear(lights=False):
    for o in list(col.objects):
        if o is not C and (lights or o.type != 'LIGHT'): bpy.data.objects.remove(o)
def sky(color, k):
    n = w.node_tree.nodes['Background']; n.inputs[0].default_value = srgb(color); n.inputs[1].default_value = k
def studio():
    clear(True)
    area((-3.5, 2.5, 6), (0, 0, .5), 3., '#fff2e0', 420); area((4.5, -2.5, 3.5), (0, 0, .5), 3., '#ffd9c0', 150); area((3.5, 4.5, 2.5), (0, 0, .5), 2.4, '#c9e4ff', 260); area((-4.5, -3, 2.), (0, 0, .5), 2.4, '#ffc4e4', 130)
    sky('#fff0ea', .55)
def shot(name, across, px, spp, tilt=89.9, look=(0, 0, 0)):
    aim(look, math.radians(tilt), 16, across); cam.dof.use_dof = False
    setup(px / 1000, 16 if quick else spp, True, (-500, -500, 500, 500)); S.view_settings.exposure = 0; render(name)

def plush(name, color, rough=.55):
    m = Mat(name, color, rough=rough, coat=.25, coat_rough=.3, sss=.15, sss_r=(1, .6, .4)); m.b.inputs['Sheen Weight'].default_value = .35
    n = m.add('ShaderNodeTexNoise', i_Scale=34.); m.bump(n.outputs[0], .25, .02); return m
cream = plush('rcream', '#fff3e2'); pink = plush('rpink', '#ff8fa8'); eyeink = Mat('reye', '#1e0f1c', rough=.08, coat=1.)
glint = Mat('rglint', '#ffffff', rough=.1, emit='#ffffff', power=1.); cheek = Mat('rcheek', '#ff6f94', rough=.6)
noodle = Mat('rnoodle', '#ffd868', rough=.22, coat=.9, sss=.25, sss_r=(1, .7, .3))
tongue = Mat('rtongue', '#ff6f8b', rough=.35, coat=.6); mouth_in = Mat('rmouth', '#8a1f38', rough=.4)

# A head is built facing -y, as if seen from the front, then tipped back to look up at the camera.
HX, HY, HZ = .80, .66, .66
def face_y(x, z): return -HY * math.sqrt(max(.04, 1 - (x / HX) ** 2 - (z / HZ) ** 2))
def on(x, z, out=0.): return (x, face_y(x, z) - out, z)
def head_empty(at=(0, -.30, .92), tip=-66):
    h = empty('head', (0, 0, 0)); h.location = at; h.rotation_euler = (math.radians(tip), 0, 0); return h
def eyes(h, kind, line=eyeink, gx=.31, gz=.06):
    for s in (-1, 1):
        x = s * gx
        if kind == 'happy': tube([on(x + dx, gz + dz, .025) for dx, dz in ((-.15, -.04), (-.08, .09), (.08, .09), (.15, -.04))], .042, line, h)
        elif kind == 'shock':
            blob(on(x, gz + .02, -.015), (.20, .09, .22), glint, h); blob(on(x - s * .02, gz + .01, .075), (.075, .04, .085), eyeink, h); blob(on(x - .03, gz + .05, .112), (.022, .012, .026), glint, h)
            tube([on(x + s * dx, gz + dz, .05) for dx, dz in ((.18, .27), (.04, .34), (-.12, .36))], .034, line, h)
        else:
            blob(on(x, gz, .0), (.135, .075, .165), eyeink, h); blob(on(x - .05, gz + .06, .068), (.050, .02, .056), glint, h); blob(on(x + .04, gz - .06, .066), (.022, .012, .026), glint, h)
def muzzle(h, kind, fur=cream):
    for s in (-1, 1): blob(on(s * .13, -.20, -.04), (.19, .11, .14), fur, h)
    blob(on(0, -.10, .10), (.085, .06, .058), pink, h)
    if kind == 'happy': blob(on(0, -.33, .035), (.15, .07, .12), mouth_in, h); blob(on(0, -.37, .082), (.09, .04, .06), tongue, h)
    elif kind == 'shock': blob(on(0, -.36, .05), (.11, .07, .13), mouth_in, h)
    else:
        for s in (-1, 1): tube([on(0, -.17, .11), on(s * .06, -.27, .10), on(s * .15, -.26, .09), on(s * .20, -.19, .08)], .022, eyeink, h)
    for s in (-1, 1): blob(on(s * .55, -.15, -.01), (.12, .045, .075), cheek, h, (0, 0, s * .6))

def cat(c, pose, body=True):
    fur = plush(f'fur{c}{pose}', FUR[c]); dark = plush(f'dark{c}{pose}', '#' + ''.join(f'{int(int(FUR[c][i:i + 2], 16) * .62):02x}' for i in (1, 3, 5)))
    h = head_empty(); kind = 'happy' if pose == 'head' else pose
    def f(x, y, z):
        ax = np.abs(x); s = ell(x, y, z, (0, 0, 0), (HX, HY, HZ))
        s = smin(s, ell(ax, y, z, (.46, -.1, -.22), (.44, .46, .36)), .14)
        return smin(s, capsule(ax, y, z, (.48, .02, .40), (.74, .04, .86), .27, .055), .07)
    solid('head', f, (-1.2, -1., -1.), (1.2, 1., 1.15), fur, .022, h)
    for s in (-1, 1): blob((s * .585, -.185, .58), (.12, .05, .20), pink, h, (0, s * .55, 0))
    for x, z0, z1 in ((0, .34, .60), (-.18, .38, .57), (.18, .38, .57)): tube([on(x * (1 + .2 * k), z0 + (z1 - z0) * k, .0) for k in (0, .5, 1)], .038, dark, h)
    eyes(h, kind); muzzle(h, kind)
    for s in (-1, 1):
        for dz in (-.13, -.27): tube([on(s * .56, dz, .03), (s * .86, face_y(.56, dz) - .08, dz - .01), (s * 1.06, face_y(.56, dz) - .02, dz - .02 - (dz + .13) * .5)], .012, cream, h)
    if pose == 'shock':
        drop_ = Mat('sweat', '#8fdcff', rough=.05, coat=1., emit='#8fdcff', power=.25); blob(on(.64, .30, .08), (.09, .07, .11), drop_, h)
    if not body: return
    solid('body', lambda x, y, z: ell(x, y, z, (0, .46, .40), (.70, .76, .48)), (-.9, -.5, -.2), (.9, 1.4, 1.), fur, .022)
    for y in (.72, .98): tube([(.69 * math.sqrt(max(0, 1 - ((y - .46) / .76) ** 2)) * math.cos(a), y, .40 + .47 * math.sqrt(max(0, 1 - ((y - .46) / .76) ** 2)) * math.sin(a)) for a in np.linspace(.8, math.pi - .8, 9)], .05, dark, None)
    tube([(.30, 1.05, .25), (.62, 1.30, .28), (.98, 1.14, .34), (1.02, .76, .40), (.90, .62, .44)], .15, fur, None); blob((.90, .62, .44), (.17, .17, .17), cream, None)
    for s in (-1, 1):
        blob((s * .40, -1.04, .26), (.23, .27, .18), cream, None)
        for t in (-.075, .075): tube([(s * .40 + t, -1.28, .30), (s * .40 + t, -1.20, .42), (s * .40 + t, -1.10, .44)], .014, dark, None)
        blob((s * .66, .50, .14), (.22, .32, .17), cream if s < 0 else cream, None)

def holdout():
    for o in col.objects:
        if o.type in ('MESH', 'CURVE'): o.is_holdout = True
def moustache(h, fat=.12):
    for s in (-1, 1):
        pts = [on(s * .02, -.18, .18), on(s * .24, -.20, .22), on(s * .48, -.34, .20), on(s * .70, -.30, .22), on(s * .80, -.10, .22), on(s * .66, .00, .24), on(s * .58, -.14, .25)]
        tube(pts, fat, noodle, h)
def wrap():
    """Coils round the cat like a burrito, and one that has landed on its head."""
    for i, y in enumerate((.12, .42, .72, 1.00)):
        k = math.sqrt(max(.1, 1 - ((y - .46) / .76) ** 2)); lean = .12 if i % 2 else -.12
        tube([((.74 * k + .07) * math.cos(a), y + lean * math.cos(a) + .03 * math.sin(a * 5), .40 + (.52 * k + .07) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 30, endpoint=False)], .085, noodle, None, True)
    tube([(.90 * math.cos(a), -.90 + .12 * math.cos(a) + .02 * math.sin(a * 6), .50 + .80 * math.sin(a)) for a in np.linspace(0, math.pi, 24)], .09, noodle, None)
    tube([(-.80, .02, .9), (-.55, .10, 1.42), (0, .16, 1.55), (.50, .06, 1.46), (.82, -.12, 1.0), (.98, -.55, .5), (.82, -.90, .3)], .075, noodle, None)

LOOK_CAT = (0, .10, 0)
def cats():
    studio()
    for c in range(8):
        for pose in POSES:
            if ONLY and f'{c}-{pose}' not in ONLY: continue
            clear(); cat(c, pose, pose != 'head'); shot(f'rope-cat{c}-{pose}', 3.1, 232 if pose == 'head' else 300, 32, look=LOOK_CAT)
    # The things worn over a cat are rendered with the cat as a hole, so they line up exactly.
    if not ONLY or 'moustache' in ONLY:
        clear(); cat(0, 'happy', False); holdout(); moustache(head_empty()); shot('rope-moustache', 3.1, 232, 48, look=LOOK_CAT)
    if not ONLY or 'wrap' in ONLY:
        clear(); cat(0, 'shock'); holdout(); wrap(); shot('rope-wrap', 3.1, 300, 48, look=LOOK_CAT)

# ---------- the panda who swings the noodle, facing down the sprite, both paws holding the end
def chef():
    studio(); white = plush('wht', '#fbf7f0'); black = plush('blk', '#2a2230'); red = plush('rred', '#e8304a', .4)
    solid('body', lambda x, y, z: ell(x, y, z, (0, .16, .34), (.90, .70, .46)), (-1.1, -.7, -.2), (1.1, 1.1, 1.), white, .022)
    h = head_empty((0, -.14, .92), -64)
    solid('head', lambda x, y, z: smin(ell(x, y, z, (0, 0, 0), (HX, HY, HZ)), ell(np.abs(x), y, z, (.42, -.1, -.2), (.44, .46, .38)), .14), (-1.1, -1., -1.), (1.1, 1., 1.), white, .022, h)
    for s in (-1, 1):
        blob((s * .66, .06, .50), (.26, .16, .26), black, h)
        blob(on(s * .32, .05, -.045), (.23, .09, .26), black, h, (0, -s * .5, 0))
    for s in (-1, 1): blob(on(s * .30, .07, .05), (.12, .06, .14), glint, h); blob(on(s * .28, .05, .10), (.085, .045, .10), eyeink, h); blob(on(s * .28 - .03, .09, .14), (.028, .012, .032), glint, h)
    muzzle(h, 'happy', white)
    for x, y, z, r in ((0, .50, 1.24, .46), (-.42, .60, 1.12, .34), (.42, .60, 1.12, .34), (-.2, .92, 1.08, .36), (.2, .92, 1.08, .36)): blob((x, y, z), (r, r, r * .85), white, None)
    tube([(.58 * math.cos(a), .50 + .34 * math.sin(a), 1.50 + .10 * math.sin(a)) for a in np.linspace(math.pi * 1.0, math.pi * 2.0, 14)], .10, red, None)
    tube([(.66 * math.cos(a), -.20 + .46 * math.sin(a), .42) for a in np.linspace(0, 2 * math.pi, 30, endpoint=False)], .11, red, None, True)
    tube([(0, -.98, .34), (0, -1.45, .28)], .15, noodle, None)
    for s in (-1, 1):
        tube([(s * .72, -.05, .42), (s * .52, -.72, .40), (s * .26, -1.02, .40)], .18, white, None); blob((s * .19, -1.12, .46), (.20, .22, .18), black, None)
    shot('rope-chef', 3.2, 320, 64)

def bowl_parts(z0=0.):
    """A ramen bowl with a face, toppings floating round the edge and room in the middle for somebody."""
    red = Mat('bred', '#e02a3c', rough=.2, coat=1.); white = Mat('bwhite', '#fff6e8', rough=.25, coat=.8); gold = Mat('bgold', '#ffc53d', rough=.25, metal=.7)
    broth = Mat('broth', '#f0a83a', rough=.12, coat=1., sss=.3, sss_r=(1, .6, .2)); bn = broth.add('ShaderNodeTexNoise', i_Scale=2.2, i_Detail=2.); broth.color(broth.ramp(bn.outputs[0], [(.35, '#dd8420'), (.55, '#f0a83a'), (.75, '#ffd070')]))
    e = empty('bowl', (0, 0, z0))
    for prof, m in (([(1e-3, 0), (1.35, 0), (1.45, .08), (1.82, .36), (1.97, .74), (2.01, 1.20), (2.02, 1.38)], red), ([(2.02, 1.38), (1.94, 1.48), (1.82, 1.44), (1.72, 1.20), (1.55, .95)], white)):
        v, fa = lathe(prof, 120); obj('b', v, fa, m).parent = e
    v, fa = lathe([(1.66, 1.08), (1e-3, 1.10)], 120); obj('soup', v, fa, broth).parent = e
    tube([(1.93 * math.cos(a), 1.93 * math.sin(a), 1.49) for a in np.linspace(0, 2 * math.pi, 60, endpoint=False)], .045, gold, e, True)
    for k in range(3):      # Loose noodles in the soup.
        a0 = k * 2.1 + .6; tube([((1.25 + .16 * math.sin(a * 6)) * math.cos(a), (1.25 + .16 * math.sin(a * 6)) * math.sin(a), 1.12) for a in np.linspace(a0, a0 + 1.5, 16)], .055, noodle, e)
    # Fish cake with its swirl.
    def fishcake(x, y, t):
        blob((x, y, 1.16), (.36, .36, .09), white, e)
        tube([(x + (.04 + .028 * a) * math.cos(a + t), y + (.04 + .028 * a) * math.sin(a + t), 1.255) for a in np.linspace(0, 9, 40)], .026, pink, e)
    fishcake(-1.05, .72, .4); fishcake(1.22, -.35, 2.2)
    for x, y in ((.92, .95), (-1.28, -.30)): blob((x, y, 1.14), (.34, .42, .12), white, e, (0, 0, x)); blob((x, y, 1.23), (.18, .22, .07), Mat('yolk', '#ff9a14', rough=.2, coat=1.), e, (0, 0, x))
    nori_ = Mat('rnori', '#12342a', rough=.6); o = obj('nori', [(-.5, 1.28, 1.0), (.42, 1.34, 1.0), (.46, 1.62, 1.95), (-.46, 1.56, 1.95)], [(0, 1, 2, 3)], nori_, smooth=False); o.parent = e
    onion = Mat('onion', '#59c23a', rough=.35, coat=.5)
    for i in range(16):
        a = R.uniform(0, 6.3); q = R.uniform(1.05, 1.5); x, y = q * math.cos(a), q * math.sin(a)
        tube([(x + .08 * math.cos(b), y + .08 * math.sin(b), 1.16) for b in np.linspace(0, 2 * math.pi, 10, endpoint=False)], .035, onion, e, True)
    # The face, on the near side.
    def front(a, z, out=0.): r = float(np.interp(z, (.36, .74, 1.20, 1.38), (1.82, 1.97, 2.01, 2.02))) + out; return (r * math.sin(a), -r * math.cos(a), z + z0)
    for s in (-1, 1):
        blob(front(s * .30, .86, -.01), (.17, .10, .19), eyeink, None); blob(front(s * .30 - .03, .94, .10), (.055, .02, .06), glint, None)
        blob(front(s * .56, .62, -.02), (.19, .07, .11), pink, None, (0, 0, s * .5))
    tube([front(a, z, .05) for a, z in ((-.13, .70), (-.06, .55), (.06, .55), (.13, .70))], .045, eyeink, None)

def things():
    if not ONLY or 'chef' in ONLY: chef()
    if not ONLY or 'bowl' in ONLY:
        studio(); clear(); bowl_parts(); shot('rope-bowl', 4.5, 520, 64, 46, (0, 0, .8))

def menu():
    clear(True); sky('#5a3520', 1.)
    area((-4., -5., 7.5), (0, 0, .5), 3.2, '#ffdcae', 950); area((5., 4.5, 5.), (0, 0, .5), 2.5, '#ffb066', 520); area((-5.6, 3.6, 3.6), (0, 0, .6), 2.2, '#c98bff', 380); area((3., -6., 3.5), (0, 0, .5), 4., '#ffe9d0', 260)
    bowl_parts(-.55)
    g = empty('g', (0, 0, 0)); cat(5, 'head', False); h = [o for o in col.objects if o.name.startswith('head') and o.type == 'EMPTY'][-1]
    moustache(h, .07); h.location = (0, -.05, 1.30); h.scale = (1.22,) * 3; h.rotation_euler.x = math.radians(-36)
    for s in (-1, 1): blob((s * .80, -.92, 1.00), (.27, .30, .20), cream, None)
    # One long noodle flung over the top, as if it has just been jumped.
    tube([(-2.75, -.8, .3), (-2.6, -.1, 1.7), (-1.9, .7, 2.3), (-1.2, 1.1, 3.1), (-.4, 1.3, 2.4), (.4, 1.3, 2.9), (1.2, 1.1, 2.3), (1.9, .7, 3.0), (2.6, -.1, 1.7), (2.75, -.8, .3)], .15, noodle, None)
    catch = obj('ground', [(-30, -30, -.57), (30, -30, -.57), (30, 30, -.57), (-30, 30, -.57)], [(0, 1, 2, 3)], Mat('g')); catch.is_shadow_catcher = True
    shot('menu-rope', 6.0, 1000, 96, 50, (0, .1, .9))

# ---------- the floor of the noodle shop
def room():
    clear(True)
    area((-7, 9, 13), (0, 0, 0), 5., '#ffe6c4', 2600); area((9, -7, 8), (0, 0, 0), 4., '#ff9a86', 700); area((8, 10, 7), (0, 0, 0), 4., '#9fd8ff', 600); sky('#ffdcb8', .45)
    woods = [Mat(f'wood{i}', c, rough=.38, coat=.35, coat_rough=.25) for i, c in enumerate(('#8d4f2a', '#7c4222', '#96582f', '#723c1f'))]
    for m in woods:
        (x, y, z), co = m.xyz(); mp = m.add('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (14., 1.1, 1.); m.link(co, mp.inputs[0])
        n = m.add('ShaderNodeTexNoise', i_Scale=1., i_Detail=4.); m.link(mp.outputs[0], n.inputs['Vector']); m.bump(n.outputs[0], .35, .03)
    for i in range(-9, 10):
        y = -15 + R.uniform(0, 3)
        while y < 14:
            L = R.uniform(3.5, 7); x = i * .92
            o = obj('plank', [(x - .44, y, 0), (x + .44, y, 0), (x + .44, y + L - .05, 0), (x - .44, y + L - .05, 0), (x - .44, y, -.2), (x + .44, y, -.2), (x + .44, y + L - .05, -.2), (x - .44, y + L - .05, -.2)],
                    [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], R.choice(woods), smooth=False)
            b = o.modifiers.new('b', 'BEVEL'); b.width = .035; b.segments = 2; y += L
    # A round rug, deep teal so every cat and the noodle stand out on it.
    def mat_(n, c): m = Mat(n, c, rough=.9, sss=.05); m.b.inputs['Sheen Weight'].default_value = .4; t = m.add('ShaderNodeTexNoise', i_Scale=30.); m.bump(t.outputs[0], .5, .03); return m
    teal, teal2, sand, red = mat_('rt', '#1d6e74'), mat_('rt2', '#238086'), mat_('rs', '#ffe4bc'), mat_('rr', '#d63a46')
    def disc(r, z, m):
        v, fa = lathe([(r, 0), (r, z - .02), (r - .03, z), (1e-3, z)], 160); obj('rug', v, fa, m, smooth=False)
    disc(4.85, .05, sand); disc(4.70, .07, red); disc(4.45, .09, teal)
    for r in (1.7, 3.1): tube([(r * math.cos(a), r * math.sin(a), .085) for a in np.linspace(0, 2 * math.pi, 90, endpoint=False)], .035, teal2, None, True)
    for k in range(16):
        a = k * math.pi / 8; tube([(2.0 * math.cos(a + q), 2.0 * math.sin(a + q), .09) for q in (0,)] + [(r * math.cos(a), r * math.sin(a), .09) for r in (2.4, 2.8)], .03, teal2, None)
    # A fish cake swirl in the middle, under the chef.
    disc(1.30, .11, sand); tube([((.05 + .058 * a) * math.cos(a), (.05 + .058 * a) * math.sin(a), .12) for a in np.linspace(0, 19, 160)], .085, mat_('rp', '#ff86a2'), None)
    # Supper set down round the edges, mostly where a tall screen shows.
    def bowl_at(x, y, s, t):
        before = set(col.objects); bowl_parts()
        e = empty('at', (0, 0, 0))
        for o in set(col.objects) - before - {e}:
            if o.parent is None: o.parent = e
        e.location = (x, y, 0); e.scale = (s,) * 3; e.rotation_euler.z = t
    bowl_at(-2.7, 7.6, .85, .5); bowl_at(2.9, -8.1, .95, -.4)
    plate = Mat('plate', '#f6f1e8', rough=.2, coat=.8); dough = plush('gyoza', '#f6d9a0', .4); crisp = plush('crisp', '#c9823a', .4); stick = Mat('stick', '#3a1a14', rough=.25, coat=.9); tip = Mat('tip', '#ffc53d', rough=.25, metal=.7)
    def gyoza(x, y, t):
        e = empty('gz', (x, y, 0)); e.rotation_euler.z = t
        v, fa = lathe([(1e-3, .08), (1.15, .10), (1.42, .28), (1.50, .24), (1.2, 0)], 100); obj('p', v, fa, plate).parent = e
        for i in range(4):
            px = -.66 + i * .44; blob((px, 0, .34), (.24, .62, .28), dough, e, (0, .15, 0)); blob((px + .06, 0, .28), (.22, .64, .16), crisp, e)
            tube([(px - .05, q, .34 + .25 * math.sqrt(max(0, 1 - (q / .62) ** 2)) + .04 * (k % 2)) for k, q in enumerate(np.linspace(-.5, .5, 9))], .045, dough, e)
    gyoza(2.5, 7.4, -.35); gyoza(-2.6, -7.7, .55)
    for px, py, t in ((0, 9.6, 1.45), (.2, -9.8, 1.7), (-5.9, 1.0, .12), (5.9, -1.2, -.1)):
        for d in (-.14, .14):
            u = Vector((-math.sin(t), math.cos(t), 0)); q = Vector((math.cos(t), math.sin(t), 0)); a = Vector((px, py, .1)) + q * d - u * 1.5
            tube([a, a + u * 1.5 + q * d * .2, a + u * 3.0 + q * d * .4], .075, stick, None); tube([a + u * 2.6 + q * d * .35, a + u * 3.0 + q * d * .4], .082, tip, None)
    for x, y in ((-5.9, 5.6), (6.0, 5.9), (-6.1, -5.8), (5.8, -5.6), (-.9, 7.0), (1.0, -6.9), (-4.6, 10.2), (4.8, -10.4)):
        blob((x, y, .14), (.55, .55, .14), Mat('cake', '#fff6ee', rough=.3, coat=.6), None)
        tube([(x + (.05 + .045 * a) * math.cos(a), y + (.05 + .045 * a) * math.sin(a), .29) for a in np.linspace(0, 9, 50)], .04, pink, None)
    aim((0, 0, 0), math.radians(89.9), 40, 10.); cam.dof.use_dof = False
    setup(.45 if quick else 1., 20 if quick else 48); S.view_settings.exposure = 0; render('rope-room')

{'cats': cats, 'things': things, 'room': room, 'menu': menu}[job]()
