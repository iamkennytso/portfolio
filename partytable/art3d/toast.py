"""The name on the menu, with a slice of toast for its O, and the same slice as the app's icon.
toast.py [quick] [title|icon|pack ...]"""
import sys; mine = sys.argv[1:]; sys.argv[1:] = ['none']
from tictac import *
quick = 'quick' in mine
WHAT = [a for a in mine if a != 'quick'] or ['title', 'icon', 'pack']
HERE = os.path.dirname(os.path.abspath(__file__))

crust = Mat('crust', '#a8561c', rough=.5, coat=.35, sss=.1)
crumb = Mat('crumb', rough=.6, coat=.15, sss=.25, sss_r=(1, .6, .25)); cn = crumb.add('ShaderNodeTexNoise', i_Scale=3., i_Detail=5.)
crumb.color(crumb.ramp(cn.outputs[0], [(.35, '#ffd98a'), (.7, '#f3ae4c')])); fine = crumb.add('ShaderNodeTexNoise', i_Scale=24., i_Detail=4.); crumb.bump(fine.outputs[0], .35, .03)
butter = Mat('butter', '#fff07a', rough=.2, coat=1., sss=.3, sss_r=(1, .8, .3))

def slice_(e):
    """About 2 across, lying on its back with its face up."""
    def bread(x, y, grow):      # A square with two soft shoulders along the top.
        body = sup(x, y, 0 * x, (0, -.22, 0), (.88 + grow, .78 + grow, 1.), 5.)
        lobes = np.minimum(np.hypot((np.abs(x) - .46) / 1.12, y - .42) - (.52 + grow), np.hypot(x, y - .45) - (.52 + grow))
        return smin(body, lobes, .12)
    solid('crust', lambda x, y, z: smax(bread(x, y, .06), np.abs(z - .3) - .30, .16), (-1.3, -1.3, -.1), (1.3, 1.3, .75), crust, .02, e, 3)
    solid('crumb', lambda x, y, z: smax(bread(x, y, -.10), np.abs(z - .36) - .32, .12), (-1.3, -1.3, -.1), (1.3, 1.3, .8), crumb, .02, e, 3)
    pat = solid('butter', lambda x, y, z: sup(x, y, z, (0, 0, 0), (.24, .2, .09), 4.), (-.35, -.35, -.2), (.35, .35, .2), butter, .012, e, 2)
    pat.location = (.30, .62, .74); pat.rotation_euler.z = .35
    for s in (-1, 1): eye(e, s * .34, .06, .68, 'calm', 1.35); blob((s * .60, -.22, .67), (.13, .085, .04), blush, e)
    blob((0, -.27, .66), (.19, .16, .06), mouth, e); blob((0, -.35, .71), (.11, .06, .025), blush, e)

if 'title' in WHAT:
    wipe(); area((-4., -5., 7.5), (0, 0, .5), 3.2, '#ffdcae', 1100); area((5., 4.5, 5.), (0, 0, .5), 2.5, '#ffb066', 616); area((-5.6, 3.6, 3.6), (0, 0, .6), 2.2, '#c98bff', 462); area((3., -6., 3.5), (0, 0, .5), 4., '#ffe9d0', 220); world('#5a3520', .55); cam.dof.use_dof = False
    font = bpy.data.fonts.load(os.path.join(HERE, '..', '..', 'node_modules', '@fontsource', 'lilita-one', 'files', 'lilita-one-latin-400-normal.woff'))
    face = Mat('face', rough=.18, coat=1.); (_, ty, _z), _c = face.xyz(); face.color(face.ramp(face.math('MULTIPLY_ADD', ty, .95, .5), [(.1, '#ff8a00'), (.5, '#ffc400'), (.9, '#fff06a')]))
    back = Mat('back', '#6d1230', rough=.25, coat=1.)
    def word(body, align, x, mat, grow, depth, z):
        c = bpy.data.curves.new('t', 'FONT'); c.body = body; c.font = font; c.align_x = align; c.align_y = 'CENTER'; c.size = 1.47; c.space_character = 1.04
        c.extrude = depth; c.bevel_depth = .055; c.bevel_resolution = 6; c.offset = grow; c.resolution_u = 24
        o = bpy.data.objects.new('t', c); col.objects.link(o); c.materials.append(mat.m); o.location = (x, 0, z); bpy.context.view_layer.update()
        xs = [(o.matrix_world @ Vector(k)).x for k in o.bound_box]; return o, min(xs), max(xs)
    W = 4.33      # Half the whole name.
    for mat, grow, depth, z in ((back, .13, .16, 0.), (face, 0., .10, .30)):
        _, _, right = word('T', 'LEFT', -W, mat, grow, depth, z); _, left, _ = word('AST PARTY', 'RIGHT', W, mat, grow, depth, z)
    room = left - right; print('room for the O', round(room, 2))
    k = .74; e = empty('slice', ((left + right) / 2, .02, .18)); slice_(e); e.scale = (k,) * 3; e.rotation_euler.z = math.radians(5)
    aim((0, 0, .2), math.radians(74), 16, 9.4)
    setup(.6 if quick else 1., 24 if quick else 96, True, (-500, -160, 500, 160)); render('menu-title')

if 'icon' in WHAT:
    # Everything that matters stays inside the middle, since phones cut the corners off in their own shapes.
    wipe(); studio(1.15)
    table_ = Mat('red', '#ff4d5e', rough=.5, coat=.2); (x, y, _), co = table_.xyz()
    stripe = table_.math('GREATER_THAN', table_.math('SINE', table_.math('MULTIPLY', table_.math('ADD', x, y), 3.4)), 0.); table_.color(table_.mix(stripe, '#ff5a68', '#f03a52'))
    obj('t', [(-16, -16, 0), (16, -16, 0), (16, 16, 0), (-16, 16, 0)], [(0, 1, 2, 3)], table_)
    e = empty('slice', (0, 0, .05)); slice_(e); e.scale = (1.12,) * 3; e.rotation_euler.z = math.radians(6)
    aim((0, .02, 0), math.radians(89.9), 40, 3.7); setup(.512, 24 if quick else 96, False, (-500, -500, 500, 500)); S.view_settings.exposure = 0; render('icon')

if 'pack' in WHAT:
    P = os.path.join(HERE, '..', 'public')
    Image.open(os.path.join(OUT, 'menu-title.png')).convert('RGBA').save(f'{P}/art/menu-title.webp', quality=90, method=6)
    i = Image.open(os.path.join(OUT, 'icon.png')).convert('RGB').resize((512, 512), Image.LANCZOS)
    for n in (512, 192): i.resize((n, n), Image.LANCZOS).quantize(256, dither=Image.Dither.FLOYDSTEINBERG).save(f'{P}/icon-{n}.png', optimize=True)
