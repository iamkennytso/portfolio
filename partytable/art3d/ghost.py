"""The ghost pepper in Pizza Roulette. ghost.py [quick] renders ghost-sly, ghost-puff and ghost-roar, seen from the front."""
import sys; quick = 'quick' in sys.argv; sys.argv[1:] = ['none']
from sushi import *
for o in list(col.objects):
    if o is not C: bpy.data.objects.remove(o)
area((-3.5, -6, 5.), (0, 0, 0), 3., '#fff0dc', 620); area((5, -4, 1.5), (0, 0, 0), 2.6, '#ffb27a', 260); area((-3, 5, 3), (0, 0, .3), 2.4, '#ff9ad0', 700); area((4, 5, 1), (0, 0, 0), 2.4, '#ffd070', 520)
w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#ffc9b0'); w.node_tree.nodes['Background'].inputs[1].default_value = .4
red = Mat('pepper', rough=.16, coat=1., sss=.35, sss_r=(1, .25, .1), coat_rough=.04); (_, _, pz), _c = red.xyz()
red.color(red.ramp(red.math('MULTIPLY_ADD', pz, .42, .55), [(.05, '#ffb52e'), (.32, '#ff5a1c'), (.62, '#ea1c1c'), (1., '#c90a1c')]))
stem = Mat('stem', '#5fbf3a', rough=.35, coat=.6, sss=.2, sss_r=(.4, 1, .2)); hot = Mat('hot', '#ffb347', rough=.4, emit='#ff7a1a', power=2.2); tooth = Mat('tooth', '#fffaf0', rough=.15, coat=1.)

def shape(mood):
    puff = mood == 'puff'
    def f(x, y, z):
        s = ell(x, y, z, (0, 0, .38), (.98 if puff else .90, .74, .78))
        s = smin(s, capsule(x, y, z, (0, 0, .1), (-.06, 0, -.62), .72, .40), .25)
        s = smin(s, capsule(x, y, z, (-.06, 0, -.62), (.34, 0, -1.12), .38, .19), .16)
        s = smin(s, capsule(x, y, z, (.34, 0, -1.12), (.78, 0, -1.10), .19, .05), .10)
        up = .30 if mood == 'roar' else .0
        for k in (-1, 1): s = smin(s, capsule(x, y, z, (k * .72, -.12, .12), (k * 1.20, -.34, .22 + up), .20, .15), .14)
        if puff:
            for k in (-1, 1): s = smin(s, ell(x, y, z, (k * .52, -.46, .10), (.34, .30, .30)), .10)
        # The wrinkles of a real ghost pepper, left off the face.
        a = np.arctan2(x, -y); calm = np.clip((np.abs(a) - .75) / .5, 0, 1) + np.clip((-.25 - z) / .3, 0, 1)
        return s + .022 * np.sin(a * 9 + 2 * np.sin(z * 3)) * np.sin(z * 7 + a * 2) * np.clip(calm, 0, 1) + .10 * np.exp(-(x ** 2 + y ** 2) / .06) * (z > .8)
    return f
def on(f, x, z):
    """How far forward the skin is at x, z."""
    y = np.linspace(-1.4, .2, 1601); return float(y[np.argmax(f(np.full_like(y, x), y, np.full_like(y, z)) < 0)])
def ghost(mood):
    e = empty('ghost', (0, 0, 0)); f = shape(mood); solid('body', f, (-1.6, -1.2, -1.5), (1.6, 1.1, 1.35), red, .02, e, 5)
    top = 1.10
    for i in range(6):
        a = i * math.pi / 3 + .3; blob((.24 * math.cos(a), .24 * math.sin(a), top + .01), (.26, .13, .06), stem, e, (0, .30, a))
    tube([(0, 0, top), (.02, 0, top + .2), (.12, 0, top + .38), (.30, 0, top + .46)], .085, stem, e)
    q = lambda x, z, out=0.: (x, on(f, x, z) - out, z)
    for k in (-1, 1):
        ex, ez = k * .31, .46
        if mood == 'puff':      # Squeezed shut with the effort.
            tube([q(ex + k * .14, ez + .10, .02), q(ex - k * .10, ez, .04), q(ex + k * .14, ez - .10, .02)], .035, ink, e)
        else:
            tall = .21 if mood == 'sly' else .23
            blob(q(ex, ez), (.18, .07, tall), white, e); blob(q(ex - k * .04, ez - .03, .055), (.085, .035, .115), ink, e); blob(q(ex - k * .07, ez + .03, .09), (.03, .014, .036), white, e)
        tube([q(ex + k * .24, ez + .34, .03), q(ex, ez + .24, .07), q(ex - k * .19, ez + .12, .07)], .045, ink, e)
        if mood != 'puff': blob(q(k * .60, .16), (.13, .04, .08), blush, e)
    if mood == 'sly':
        tube([q(-.27, .10, .02), q(-.10, -.03, .03), q(.12, -.03, .03), q(.33, .17, .02)], .036, ink, e)
        blob(q(.17, .02, .03), (.05, .025, .075), tooth, e, (math.pi, 0, 0))
    elif mood == 'puff': blob(q(0, .02), (.08, .05, .07), ink, e); blob(q(0, .02, .03), (.045, .04, .038), hot, e)
    else:
        blob(q(0, -.06), (.34, .09, .29), ink, e); blob(q(0, -.13, .07), (.23, .06, .16), hot, e)
        for k in (-1, 1): blob(q(k * .17, .13, .06), (.055, .03, .10), tooth, e)
    return e
S.view_settings.exposure = 0
for m in ('sly', 'puff', 'roar'):
    e = ghost(m); aim((0, 0, .06), math.radians(6), 14, 3.3); cam.dof.use_dof = False
    setup(.45 if quick else .8, 40 if quick else 96, True, (-500, -500, 500, 500)); S.view_settings.exposure = 0; render('ghost-' + m)
    for o in list(col.objects):
        if o is not C and o.type != 'LIGHT': bpy.data.objects.remove(o)
