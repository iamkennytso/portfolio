"""The smelly sardine in Pizza Roulette. sardine.py [quick] renders sardine-smug, sardine-puff and sardine-blow, seen from the front."""
import sys; quick = 'quick' in sys.argv; sys.argv[1:] = ['none']
import os
from sushi import *
from PIL import Image
for o in list(col.objects):
    if o is not C: bpy.data.objects.remove(o)
area((-3.5, -6, 5.), (0, 0, 0), 3., '#fff6e8', 560); area((5, -4, 1.5), (0, 0, 0), 2.6, '#c8ff8a', 220); area((-3, 5, 3), (0, 0, .3), 2.4, '#7ad8ff', 700); area((4, 5, 1), (0, 0, 0), 2.4, '#c9a0ff', 520)
w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#cfeaf5'); w.node_tree.nodes['Background'].inputs[1].default_value = .4

# Pale silver face and belly, a blue back with darker ripples over the top and down the sides.
skin = Mat('sardine', rough=.15, coat=1., metal=.25, sss=.2, sss_r=(.5, .8, 1), coat_rough=.04); (x, _, z), _c = skin.xyz()
edge = skin.math('ADD', skin.math('ABSOLUTE', x), skin.math('MULTIPLY', z, .62))
ripple = skin.math('SINE', skin.math('ADD', skin.math('MULTIPLY', z, 17.), skin.math('MULTIPLY', skin.math('SINE', skin.math('MULTIPLY', x, 9.)), 1.6)))
back = skin.mix(skin.ramp(ripple, [(.45, '#000000'), (.75, '#ffffff')]), '#3f8fc8', '#1c4a86')
silver = skin.ramp(skin.math('MULTIPLY_ADD', z, .5, .5), [(.05, '#9fc4d4'), (.45, '#e8f4f6'), (.8, '#cfe7ee')])
skin.color(skin.mix(skin.ramp(edge, [(.76, '#000000'), (1.08, '#ffffff')]), silver, back))
fin = Mat('fin', '#4fc3c9', rough=.22, coat=1., sss=.6, sss_r=(.4, 1, .9)); lip = Mat('lip', '#ff8d9d', rough=.18, coat=1., sss=.3)
lidm = Mat('lidm', '#8fbfd6', rough=.18, coat=1., metal=.2); tooth = Mat('tooth', '#fffaf0', rough=.15, coat=1.)
gas = Mat('gas', '#9be22d', rough=.4, emit='#7ac414', power=1.1); scale_ = Mat('spot', '#24507f', rough=.2, coat=1.)

def shape(mood):
    puff = mood == 'puff'
    def f(x, y, z):
        s = ell(x, y, z, (0, 0, .42), (.94, .76, .92))
        s = smin(s, capsule(x, y, z, (0, 0, .1), (0, .02, -.62), .80, .44), .28)
        s = smin(s, capsule(x, y, z, (0, .02, -.62), (.12, .04, -1.18), .44, .17), .16)
        s = smin(s, capsule(x, y, z, (0, 0, .75), (0, 0, 1.38), .48, .12), .22)      # The pointed snout of a head.
        if puff:
            for k in (-1, 1): s = smin(s, ell(x, y, z, (k * .58, -.44, -.02), (.40, .32, .34)), .10)
        return s
    return f
def on(f, x, z):
    """How far forward the skin is at x, z."""
    y = np.linspace(-1.4, .2, 1601); return float(y[np.argmax(f(np.full_like(y, x), y, np.full_like(y, z)) < 0)])
def leaf(at, size, rot, parent, ribs=3):
    """A flat fin with raised ribs."""
    e = empty('fin', at); e.rotation_euler = rot; e.parent = parent
    blob((size[0] * .8, 0, 0), size, fin, e)
    for i in range(ribs):
        t = (i - (ribs - 1) / 2) * .9; tube([(.05, -size[1] * .8, 0), (size[0] * 1.55, -size[1] * .8, t * size[2] * .6)], .022, fin, e)
def sardine(mood):
    e = empty('sardine', (0, 0, 0)); f = shape(mood); solid('body', f, (-1.6, -1.2, -1.45), (1.6, 1.1, 1.65), skin, .02, e, 5)
    q = lambda x, z, out=0.: (x, on(f, x, z) - out, z)
    for k in (-1, 1):
        up = -.55 if mood == 'blow' else .25
        leaf((k * .78, -.1, -.18), (.34, .07, .22), (0, up if k > 0 else math.pi - up, 0), e)
        leaf((.12, .04, -1.18), (.3, .08, .16), (0, .75 if k > 0 else math.pi - .75, 0), e, 2)      # Tail.
        # Gills, and the row of spots every sardine has.
        tube([q(k * .63, .62, .012), q(k * .72, .28, .012), q(k * .66, -.08, .012)], .022, scale_, e)
        for i in range(3): blob(q(k * (.55 - i * .07), -.36 - i * .2, .005), (.04, .03, .04), scale_, e)
    for i, (px, pz, r) in enumerate(((-.2, 1.16, .5), (.0, 1.34, .1), (.2, 1.16, -.3))):
        blob((px, .06, pz + .1), (.09, .07, .24), fin, e, (0, -r + .1, 0))      # A quiff of a fin.
    for k in (-1, 1):
        ex, ez = k * .36, .52
        if mood == 'puff':      # Squeezed shut with the effort.
            tube([q(ex + k * .17, ez + .13, .03), q(ex - k * .12, ez, .05), q(ex + k * .17, ez - .13, .03)], .042, ink, e)
        else:
            y = on(f, ex, ez)
            blob((ex, y + .02, ez), (.26, .14, .27), white, e)
            blob((ex - k * .05, y - .11, ez - (.07 if mood == 'smug' else .01)), (.11, .05, .13), ink, e); blob((ex - k * .09, y - .165, ez + (.0 if mood == 'smug' else .06)), (.038, .018, .044), white, e)
            if mood == 'smug':      # Heavy lids.
                cut = ez + .035
                solid('lid', lambda a, b, c: np.maximum(ell(a, b, c, (ex, y + .01, ez), (.29, .18, .30)), cut - c), (ex - .34, y - .22, cut - .05), (ex + .34, y + .22, ez + .34), lidm, .012, e, 2)
                tube([(ex - .28, y - .09, cut), (ex, y - .185, cut), (ex + .28, y - .09, cut)], .03, ink, e)
        lift = .10 if (mood == 'smug' and k > 0) else 0.
        tilt = .10 if mood != 'puff' else .14
        tube([q(ex + k * .24, ez + .36 + tilt * .5 + lift, .05), q(ex, ez + .34 + lift, .13), q(ex - k * .2, ez + .34 - tilt + lift, .12)], .048, ink, e)
        if mood != 'puff': blob(q(k * .63, .10), (.14, .05, .09), blush, e)
        else: blob(q(k * .66, .00, -.01), (.17, .07, .11), blush, e)
    if mood == 'smug':
        pts = [(-.34, -.04), (-.14, -.17), (.12, -.17), (.38, .08)]
        tube([q(a, b, .05) for a, b in pts], .075, lip, e); tube([q(a, b, .12) for a, b in pts], .022, ink, e)
        blob(q(-.06, -.24, .08), (.05, .03, .07), tooth, e)
    elif mood == 'puff':
        blob(q(0, -.08, .03), (.10, .06, .09), ink, e)
        tube([(.13 * math.cos(a), on(f, 0, -.08) - .09, -.08 + .12 * math.sin(a)) for a in np.linspace(0, 6.28, 12, endpoint=False)], .065, lip, e, True)
    else:
        y = on(f, 0, -.18)
        blob((0, y + .02, -.18), (.34, .1, .34), ink, e); blob((0, y - .06, -.21), (.21, .05, .20), gas, e)
        tube([(.36 * math.cos(a), on(f, .3 * math.cos(a), -.18 + .3 * math.sin(a)) - .1, -.18 + .36 * math.sin(a)) for a in np.linspace(0, 6.28, 16, endpoint=False)], .085, lip, e, True)
    return e
for m in ('smug', 'puff', 'blow'):
    e = sardine(m); aim((0, 0, .08), math.radians(6), 14, 3.3); cam.dof.use_dof = False
    setup(.45 if quick else .7, 32 if quick else 96, True, (-500, -500, 500, 500)); S.view_settings.exposure = 0; render('sardine-' + m)
    for o in list(col.objects):
        if o is not C and o.type != 'LIGHT': bpy.data.objects.remove(o)
if not quick:
    H = os.path.dirname(os.path.abspath(__file__))
    for m in ('smug', 'puff', 'blow'): Image.open(f'{H}/out/sardine-{m}.png').convert('RGBA').save(f'{H}/../public/art/sardine-{m}.webp', quality=88, method=5)
