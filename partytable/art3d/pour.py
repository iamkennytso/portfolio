"""Perfect Pour's diner, glass, soda tap and faces. pour.py diner|glass|tap|menu|pack [quick], handle|bobber <player 0-7> [quick]. 100 game units are 1 here."""
import sys; job = sys.argv[1]; quick = 'quick' in sys.argv; who = next((int(a) for a in sys.argv[2:] if a.isdigit()), None); sys.argv[1:] = ['none']
from sushi import *
import colorsys
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(H, '..', 'public', 'art')
for o in list(col.objects):
    if o is not C: bpy.data.objects.remove(o)
R = random.Random(5)
# Each player's soda as (hue in degrees, lightness), from PLAYERS in table.ts. The scene derives its shades the same way.
# Yellow is pushed to lemon, because a golden one looks like the wrong drink for this party.
SODAS = ((355, .58), (208, .58), (57, .56), (139, .48), (264, .64), (24, .57), (330, .72), (177, .44))
def shade(h, l, s=1.): return '#%02x%02x%02x' % tuple(round(255 * v) for v in colorsys.hls_to_rgb(h / 360, l, s))
def bg(c, k):
    n = w.node_tree.nodes['Background']; n.inputs[0].default_value = srgb(c); n.inputs[1].default_value = k
def box(c, r, mat, bevel=.05):
    (x, y, z), (a, b, d) = c, r
    v = [(x + i * a, y + j * b, z + k * d) for k in (-1, 1) for j in (-1, 1) for i in (-1, 1)]
    o = obj('box', v, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6)], mat, smooth=False)
    m = o.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = 3; return o
def flat(at, across, wpx, hpx, spp, name, elev=0.):
    """A straight-on picture with no perspective, so a game unit is a game unit all over it."""
    cam.type = 'ORTHO'; cam.ortho_scale = across; cam.dof.use_dof = False
    C.location = (at[0], -20 * math.cos(elev), at[2] + 20 * math.sin(elev)); C.rotation_euler = (math.pi / 2 - elev, 0, 0); cam.sensor_fit = 'AUTO'
    setup(1., spp, True); S.render.resolution_x = wpx // (2 if quick else 1); S.render.resolution_y = hpx // (2 if quick else 1); S.view_settings.exposure = 0
    render(name)

def diner():
    bg('#4a2438', .6)
    top = Mat('top', '#f3d9bc', rough=.14, coat=.8); n = top.add('ShaderNodeTexNoise', i_Scale=14., i_Detail=3.); top.color(top.ramp(n.outputs[0], [(.35, '#e2bd9c'), (.6, '#f6dfc4')]))
    red = Mat('red', '#b51f45', rough=.22, coat=.9); dark = Mat('dark', '#6d0f2c', rough=.4)
    chrome = Mat('chrome', '#e8ecf2', rough=.14, metal=1.); wood = Mat('mint', '#8fe0c8', rough=.3, coat=.6)
    box((0, .55, -.19), (9, 1.75, .19), top, .1)
    box((0, .2, -7), (9, 1.1, 6.7), dark)
    for i in range(-20, 21): tube([(i * .46, -.95, -.55), (i * .46, -.95, -13)], .2, red, None)
    for z, r in ((-.2, .09), (-.62, .14), (-3.85, .12)): tube([(x, -1.25 if z > -.5 else -1.12, z) for x in (-9, -3, 3, 9)], r, chrome, None)
    # Tiled wall, with a buttery round window straight behind the glass so the pink has something to glow against.
    wall = Mat('wall', '#0f4f55', rough=.5); box((0, 9.6, 3), (16, .2, 16), wall)
    tiles = [Mat('tile%d' % k, c, rough=.18, coat=.8) for k, c in enumerate(('#1d7d80', '#23898a'))]
    for i in range(-11, 12):
        for k in range(-3, 15): box((i * 1.0, 9.4, k * 1.0), (.46, .1, .46), tiles[(i + k) % 2], .06)
    glow = Mat('glow', '#000000', emit='#c9772e', power=.55); (gx, _, gz), _c = glow.xyz()
    d = glow.math('SQRT', glow.math('ADD', glow.math('POWER', glow.math('DIVIDE', gx, 2.3), 2.), glow.math('POWER', glow.math('DIVIDE', glow.math('SUBTRACT', gz, .8), 3.4), 2.)))
    glow.link(glow.ramp(d, [(.0, '#ffd488'), (.55, '#e0a06a'), (1., '#8a5a6a')]), glow.b.inputs['Emission Color'])
    v = [(2.45 * math.cos(a), 0, 2.2 + 2.45 * math.sin(a)) for a in np.linspace(0, math.pi, 40)] + [(-2.45, 0, -1.5), (2.45, 0, -1.5)]
    o = obj('arch', v, [tuple(range(len(v)))], glow, smooth=False); o.location = (0, 9.1, 0)
    tube([(2.55, 9., -1.5)] + [(2.55 * math.cos(a), 9., 2.2 + 2.55 * math.sin(a)) for a in np.linspace(0, math.pi, 20)] + [(-2.55, 9., -1.5)], .16, Mat('frame', '#ff86b4', rough=.2, coat=1.), None)
    # Shelves of sweets either side of it.
    cols = ('#ff5c8a', '#ffc93d', '#6fd86f', '#4fb8ff', '#b07cff', '#ff8c3a', '#e8163c')
    candy = [Mat('c' + c, c, rough=.15, coat=1., emit=c, power=.05) for c in cols]
    cream = Mat('cream', '#fff2da', rough=.45, sss=.3); pink = Mat('pink', '#ff86b4', rough=.25, coat=.8); cake = Mat('cake', '#c97b34', rough=.6)
    clear = see_through('jar', 25, 200)
    def ring(x, y, z, r, t, m): tube([(x + r * math.cos(a), y + r * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)], t, m, None, True)
    def jar(x, z):
        m = R.choice(candy); other = R.choice(candy)
        for k in range(46): a = R.uniform(0, 6.3); q = .38 * math.sqrt(R.random()); blob((x + q * math.cos(a), 8.6 + q * math.sin(a), z + .12 + k * .022), (.13,) * 3, m if k % 3 else other, None)
        v, f = lathe([(.5, 0), (.56, .15), (.56, 1.2), (.4, 1.38)], 32); obj('jar', v, f, clear).location = (x, 8.6, z)
        ring(x, 8.6, z + 1.38, .38, .07, chrome); blob((x, 8.6, z + 1.45), (.36, .36, .16), m, None); blob((x, 8.6, z + 1.65), (.12,) * 3, chrome, None)
    def cupcake(x, z):
        v, f = lathe([(1e-3, 0), (.3, .02), (.44, .48), (1e-3, .5)], 32); obj('cup', v, f, R.choice(candy)).location = (x, 8.6, z)
        ice = R.choice((pink, cream, cream))
        for k, (r, h) in enumerate(((.36, .56), (.25, .78), (.14, .96))): blob((x, 8.6, z + h), (r + .08, r + .08, .17), ice, None)
        blob((x, 8.6, z + 1.14), (.13,) * 3, candy[6], None)
    def sundae(x, z):
        v, f = lathe([(.3, 0), (.32, .05), (.07, .12), (.06, .4), (.45, .95)], 32); obj('dish', v, f, clear).location = (x, 8.6, z)
        for dx, dz, m in ((-.18, .86, pink), (.18, .86, cake), (0, 1.14, cream)): blob((x + dx, 8.6, z + dz), (.27,) * 3, m, None)
        blob((x, 8.6, z + 1.46), (.12,) * 3, candy[6], None)
    def donuts(x, z):
        for k in range(3): ring(x, 8.6, z + .17 + k * .3, .34, .17, cake); ring(x, 8.56, z + .25 + k * .3, .34, .13, pink if k % 2 else R.choice(candy))
    for z in (-.7, 2.3, 5.3, 8.3):
        for side in (-1, 1):
            box((side * 6.0, 8.8, z - .12), (3.15, .55, .12), wood)
            x = 3.45
            while x < 9:
                R.choice((jar, jar, cupcake, sundae, donuts))(side * x, z); x += R.uniform(1.15, 1.35)
    # Hanging lamps, a neon heart and stars, and a string of little bulbs.
    shade = Mat('shade', '#ff6f9f', rough=.2, coat=1.); bulb = Mat('bulb', '#000000', emit='#ffd27a', power=9.)
    for x in (-3.5, 3.5):
        tube([(x, 6, 20), (x, 6, 7.4)], .04, chrome, None)
        v, f = lathe([(.12, 7.5), (.3, 7.35), (.95, 6.7), (.9, 6.65), (.1, 7.2)], 48); obj('lamp', v, f, shade).location = (x, 6, 0)
        blob((x, 6, 6.8), (.3, .3, .3), bulb, None)
    hot = Mat('neon', '#000000', emit='#ff3f8e', power=5.); sun = Mat('neon2', '#000000', emit='#ffd23f', power=5.)
    tube([(.075 * 16 * math.sin(a) ** 3, 9.1, 7.1 + .075 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], .09, hot, None, True)
    for x in (-2.3, 2.3):
        for a in (0, math.pi / 2, math.pi / 4, -math.pi / 4):
            r = .45 if a in (0, math.pi / 2) else .22
            tube([(x - r * math.cos(a), 9.1, 6.4 - r * math.sin(a)), (x + r * math.cos(a), 9.1, 6.4 + r * math.sin(a))], .05, sun, None)
    tiny = [Mat('t%d' % i, '#000000', emit=c, power=7.) for i, c in enumerate(('#ffd27a', '#ff86b4', '#9ff0dc'))]
    for i in range(40):
        x = -9 + i * .47; z = 11.2 - .55 * abs(math.sin((i * .47) * math.pi / 3.6))
        blob((x, 8.2, z), (.11,) * 3, tiny[i % 3], None)
    area((-6, -8, 9), (0, 0, 1), 5., '#ffe4c8', 1500); area((8, -5, 4), (0, 0, 0), 4., '#ff9ab0', 500)
    area((0, 6.6, 7.5), (0, 9, 1), 3., '#ffd08a', 400, False); area((-7, 4, 6), (-5, 9, 2), 3., '#8fd0ff', 250, False); area((0, -12, 0), (0, 0, -3), 8., '#ffc0b0', 350, False)
    look, elev, dist = Vector((0, 0, 2.4)), math.radians(10), 30.
    C.location = look + dist * Vector((0, -math.cos(elev), math.sin(elev))); C.rotation_euler = (look - C.location).to_track_quat('-Z', 'Y').to_euler()
    cam.sensor_fit = 'HORIZONTAL'; cam.angle = 2 * math.atan(13.5 / 2 / dist); cam.dof.use_dof = True; cam.dof.focus_distance = dist; cam.dof.aperture_fstop = .11
    setup(.35 if quick else 1., 24 if quick else 64); S.view_settings.exposure = 0; render('pour-diner')

def see_through(name, face, edge, tint='#ffffff'):
    """Glass that is nearly nothing face on and shines towards its sides, so what is behind it shows."""
    m = Mat(name, tint, rough=.05); t = m.add('ShaderNodeBsdfTransparent'); mix = m.add('ShaderNodeMixShader'); lw = m.add('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5
    m.b.inputs['Emission Color'].default_value = srgb('#e8fbff'); m.b.inputs['Emission Strength'].default_value = .3
    m.link(m.ramp(lw.outputs['Facing'], [(.35, '#%02x%02x%02x' % ((face,) * 3)), (1., '#%02x%02x%02x' % ((edge,) * 3))], False), mix.inputs[0])
    m.link(t.outputs[0], mix.inputs[1]); m.link(m.b.outputs[0], mix.inputs[2]); m.link(mix.outputs[0], m.n['Material Output'].inputs['Surface']); return m

def wide(f):
    """Half the glass's inside at f up it, 0 the floor and 1 the rim. The scene fills to the same curve."""
    return 1.0 + .6 * f ** 1.5

def glass():
    """A fountain glass: floor at z .32 (game y 208), rim at z 4.72 (game y -232)."""
    bg('#9ab0c0', .5)
    wall = see_through('wall', 12, 190); thick = see_through('thick', 90, 225)
    v, f = lathe([(wide(k) + .06, .32 + 4.4 * k) for k in np.linspace(0, 1, 30)], 128); obj('wall', v, f, wall)
    v, f = lathe([(1e-3, 0), (1.1, 0), (1.18, .05), (1.1, .1), (.72, .15), (.66, .2), (.86, .26), (1.07, .33), (1.0, .3), (1e-3, .29)], 128); obj('foot', v, f, thick)
    tube([(1.62 * math.cos(a), 1.62 * math.sin(a), 4.74) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], .075, see_through('rim', 120, 240), None, True)
    # Tall soft lamps make the upright streaks that say "glass".
    for x, y, c, e, sz in ((-5, -5, '#ffffff', 420, .7), (6, -4, '#ffd8a0', 300, 1.6), (-7, 2, '#9fe0ff', 500, 1.), (7, 3, '#ffb0e0', 400, 1.)):
        l = bpy.data.lights.new('s', 'AREA'); l.shape = 'RECTANGLE'; l.size = sz; l.size_y = 9; l.color = srgb(c)[:3]; l.energy = e
        o = bpy.data.objects.new('s', l); o.location = (x, y, 2.4); o.rotation_euler = (Vector((0, 0, 2.4)) - Vector((x, y, 2.4))).to_track_quat('-Z', 'Y').to_euler(); col.objects.link(o)
    flat((0, 0, 2.4), 5.2, 840, 1040, 32 if quick else 96, 'pour-glass')

def lamps(k=1.):
    bg('#8a5a48', .7)
    area((-4., -5., 7.5), (0, 0, 2), 3.2, '#ffe2c0', 700 * k); area((5., 3., 5.), (0, 0, 2), 2.5, '#ffb066', 450 * k)
    area((-5.6, 3.6, 3.6), (0, 0, 2), 2.2, '#c98bff', 300 * k); area((3., -6., 3.5), (0, 0, 2), 4., '#fff0e0', 160 * k)

chrome = Mat('chrome', '#dfe2e8', rough=.16, metal=1.); gold = Mat('gold', '#ff6f9f', rough=.2, coat=1.)
def tapbody():
    """The spout ends at game (0, -275); the handle stands on (0, -335)."""
    z = lambda gy: (240 - gy) / 100
    tube([(-3.0, 0, z(-318)), (-1.5, 0, z(-318)), (-.3, 0, z(-318))], .17, chrome, None)
    for x, r in ((-3.0, .5), (-2.82, .3)): o = blob((x, 0, z(-318)), (.12, r, r), gold, None)
    blob((0, 0, z(-318)), (.36, .34, .3), chrome, None)
    v, f = lathe([(1e-3, z(-277)), (.17, z(-276)), (.23, z(-274)), (.23, z(-284)), (.17, z(-288)), (.19, z(-318))], 48); obj('spout', v, f, chrome)
    v, f = lathe([(.21, z(-338)), (.23, z(-330)), (.16, z(-322))], 48); obj('collar', v, f, gold)
def tap():
    lamps(1.2); bg('#c8d4e8', .9); area((0, -6, 8), (-1, 0, 5.5), 3., '#ffffff', 300); tapbody(); flat((-1.3, 0, 5.85), 4.4, 880, 320, 32 if quick else 96, 'pour-tap', .12)
def handle():
    """A strawberry to pull, standing on (0, -335)."""
    lamps(1.); z0 = (240 + 335) / 100
    tube([(0, 0, z0), (0, 0, z0 + .2)], .075, chrome, None)
    h, l = SODAS[who]
    red = Mat('red', shade(h, l - .02), rough=.18, coat=1., sss=.2, sss_r=colorsys.hls_to_rgb(h / 360, .6, 1.))
    leaf = Mat('leaf', '#1f7a3c' if h == 139 else '#3fae48', rough=.4, coat=.4); seed = Mat('seed', '#fffbe8' if h == 57 else '#ffe58a', rough=.3, coat=.5)
    prof = [(1e-3, .12), (.14, .17), (.27, .32), (.37, .52), (.39, .68), (.33, .8), (.18, .87), (1e-3, .85)]
    v, f = lathe([(r, z0 + z) for r, z in prof], 64); obj('berry', v, f, red)
    for z, r in ((.28, .235), (.44, .33), (.72, .378)):
        for k in range(-3, 4):
            a = k * .46 + (.23 if z == .44 else 0)
            if not (z == .72 and abs(k) < 2): blob((r * math.sin(a), -r * math.cos(a), z0 + z), (.018, .012, .028), seed, None)
    for k in range(7):
        a = k * 2 * math.pi / 7 + .2
        blob((.19 * math.cos(a), .19 * math.sin(a), z0 + .87), (.2, .08, .035), leaf, None, (0, .35, a))
    tube([(0, 0, z0 + .86), (.02, 0, z0 + 1.0)], .035, leaf, None)
    ink = Mat('ink', '#2a1420', rough=.12, coat=1.); shine = Mat('shine', '#ffffff', emit='#ffffff', power=1.)
    for s in (-1, 1): blob((s * .13, -.36, z0 + .6), (.062, .04, .078), ink, None); blob((s * .13 - .02, -.4, z0 + .63), (.022, .012, .025), shine, None)
    tube([(-.08, -.37, z0 + .47), (0, -.385, z0 + .43), (.08, -.37, z0 + .47)], .02, ink, None)
    flat((0, 0, z0 + .5), 1.1, 220, 220, 32 if quick else 96, 'pour-handle-%d' % who)

def float_glass(oops, h=334, l=.62):
    """A chubby glass of soda with a face, for the menu and for the one that ends up swimming."""
    mid = shade(h, l); warm = h == 57
    soda = Mat('soda', mid, rough=.08, coat=1., sss=.3, sss_r=colorsys.hls_to_rgb(h / 360, .6, 1.), emit=mid, power=.18 if warm else .12); (_, _y, bz), _c = soda.xyz()
    soda.color(soda.ramp(soda.math('MULTIPLY', bz, .27), [(.05, shade(h - 3 if warm else h, l * (.92 if warm else .72))), (.5, mid), (.95, shade(h, l + (1 - l) * .42))]))
    clear = Mat('clear', '#e4f8ff', rough=.05, coat=1.); clear.b.inputs['Transmission Weight'].default_value = .7; clear.b.inputs['IOR'].default_value = 1.15
    foam = Mat('foam', '#f2f8ff' if warm else shade(h, .92), rough=.55, sss=.6, sss_r=colorsys.hls_to_rgb(h / 360, .8, 1.), coat=.2)
    rad = lambda z: 1.3 + .45 * ((z - .5) / 3.0) ** 1.5
    v, f = lathe([(1e-3, .5)] + [(rad(z), z) for z in np.linspace(.52, 3.45, 24)] + [(1e-3, 3.45)], 96); obj('body', v, f, soda)
    v, f = lathe([(1e-3, 0), (1.25, 0), (1.35, .08), (1.2, .16), (.7, .24), (.75, .34), (1.35, .55), (1e-3, .5)], 96); obj('foot', v, f, clear)
    tube([(1.78 * math.cos(a), 1.78 * math.sin(a), 3.5) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], .11, clear, None, True)
    for k in range(40):
        a = k * 2.399; q = 1.5 * math.sqrt((k + .5) / 40); s = R.uniform(.45, .6)
        blob((q * math.cos(a), q * math.sin(a), 3.55 + .6 * (1 - (q / 1.5) ** 2) + R.uniform(-.08, .08)), (s, s, s * .85), foam, None)
    for x, z, s in ((-1.25, 3.15, .28), (-1.28, 2.78, .2), (1.2, 3.2, .25)):
        blob((x, -math.sqrt(rad(z) ** 2 - x * x) - .02, z), (s, s * .7, s * 1.15), foam, None)
    for x, z, s in ((-.8, .95, .07), (-.45, 1.15, .045), (.95, 2.3, .06), (.75, .95, .09), (1.1, 1.4, .045)):
        blob((x, -math.sqrt(rad(z) ** 2 - x * x) - .01, z), (s,) * 3, Mat('bub', shade(h, .86), rough=.1, coat=1.), None)
    # A cherry on top, slipping off when surprised, and a striped straw.
    cherry = Mat('cherry', '#d80f2c', rough=.08, coat=1.); stem = Mat('stem', '#3f8f2c', rough=.4)
    cx, cz = (-.75, 4.45) if oops else (-.35, 4.6)
    blob((cx, -.5, cz), (.45, .45, .43), cherry, None); tube([(cx, -.5, cz + .38), (cx + .08, -.5, cz + .8), (cx + .4, -.5, cz + 1.05)], .045, stem, None)
    red = Mat('s1', '#ff3f5c', rough=.2, coat=.8); white = Mat('s2', '#fff6e6', rough=.2, coat=.8)
    a, b = Vector((.35, .2, 3.6)), Vector((1.3, .2, 5.6))
    for k in range(8): tube([tuple(a.lerp(b, k / 8)), tuple(a.lerp(b, (k + 1) / 8))], .15, red if k % 2 else white, None)
    ink = Mat('ink', '#2a1420', rough=.12, coat=1.); shine = Mat('shine', '#ffffff', emit='#ffffff', power=.9); blush = Mat('blush', '#ff9ab8', rough=.6); mouth = Mat('mouth', '#7a0f34', rough=.3, coat=.6); tongue = Mat('tongue', '#ff6f8b', rough=.3, coat=.6)
    fy = lambda x, z: -math.sqrt(rad(z) ** 2 - x * x)
    for s in (-1, 1):
        x = s * .55; y = fy(x, 2.2)
        if oops:
            blob((x, y - .02, 2.25), (.36, .13, .42), Mat('white', '#fffdf4', rough=.1, coat=1.), None)
            blob((x - s * .06, y - .15, 2.22), (.14, .05, .16), ink, None); blob((x - s * .06 - .05, y - .2, 2.28), (.045, .02, .05), shine, None)
            tube([(x - .24, y - .08, 2.78 - s * .03), (x, y - .1, 2.92), (x + .24, y - .08, 2.78 + s * .03)], .055, ink, None)
        else:
            blob((x, y, 2.15), (.24, .14, .31), ink, None); blob((x - .08, y - .13, 2.27), (.085, .03, .095), shine, None); blob((x + .08, y - .12, 2.03), (.04, .02, .045), shine, None)
        blob((s * .98, fy(.98, 1.66), 1.66), (.24, .06, .15), blush, None, (0, 0, s * .66))
    if oops:
        blob((0, fy(0, 1.35) + .02, 1.35), (.27, .12, .34), mouth, None); blob((0, fy(0, 1.2) - .08, 1.17), (.17, .07, .11), tongue, None)
    else:
        blob((0, fy(0, 1.55) + .02, 1.55), (.34, .12, .06), mouth, None); blob((0, fy(0, 1.42), 1.42), (.3, .12, .2), mouth, None); blob((0, fy(0, 1.3) - .08, 1.3), (.19, .07, .09), tongue, None)

def bobber():
    lamps(); float_glass(True, *SODAS[who]); flat((.1, 0, 2.85), 6.4, 640, 640, 32 if quick else 96, 'pour-bobber-%d' % who, .2)
def menu():
    lamps(); float_glass(False)
    e = empty('tilt', (0, 0, 0))
    for o in list(col.objects):
        if o.type in ('MESH', 'CURVE') and not o.parent: o.parent = e
    e.rotation_euler.y = -.09
    o = obj('ground', [(-30, -30, -.02), (30, -30, -.02), (30, 30, -.02), (-30, 30, -.02)], [(0, 1, 2, 3)], Mat('g')); o.is_shadow_catcher = True
    flat((.1, 0, 2.75), 6.4, 1000, 1000, 32 if quick else 128, 'menu-pour', .25)

def pack():
    out = lambda n: os.path.join(OUT, n + '.png')
    save = lambda i, n, q: i.save(f'{P}/{n}.webp', quality=q, method=6)
    c = Image.open(out('pour-diner')).convert('RGB'); wd, ht = c.size
    x = (np.arange(wd) + .5) / wd * 1350 - 675; y = (np.arange(ht) + .5) / ht * 2300 - 1150; X, Y = np.meshgrid(x, y)
    v = 1 - .55 * np.clip((np.hypot(X, Y * .72) - 440) / 500, 0, 1) ** 1.3
    a = np.asarray(c, float) * v[..., None]
    save(Image.fromarray(np.dstack([a, 255 * np.clip((675 - np.abs(X)) / 110, 0, 1)]).clip(0, 255).astype('uint8'), 'RGBA'), 'pour-diner', 80)
    save(c.crop((0, (ht - wd) // 2, wd, (ht + wd) // 2)).resize((64, 64)).filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .6)), 'pour-diner-far', 80)
    for n, q in (('pour-glass', 84), ('pour-tap', 88), *((f'pour-handle-{i}', 90) for i in range(8)), *((f'pour-bobber-{i}', 80) for i in range(8)), ('menu-pour', 88)):
        i = Image.open(out(n)).convert('RGBA')
        if n == 'menu-pour':   # Fades the shadow out before the edge, so no square shows.
            a = np.asarray(i).astype(float); Y, X = np.mgrid[-1:1:a.shape[0] * 1j, -1:1:a.shape[1] * 1j]; f = np.clip((1 - np.hypot(X, Y)) / .42, 0, 1); f = f * f * (3 - 2 * f); k = np.clip((a[..., 3] / 255 - .6) / .3, 0, 1)
            a[..., 3] *= f + (1 - f) * k; i = Image.fromarray(a.round().astype('uint8'), 'RGBA')
        save(i, n, q)
    print({f: os.path.getsize(f'{P}/{f}') // 1024 for f in os.listdir(P) if 'pour' in f}, 'KB')

{'diner': diner, 'glass': glass, 'tap': tap, 'handle': handle, 'bobber': bobber, 'menu': menu, 'pack': pack}[job]()
