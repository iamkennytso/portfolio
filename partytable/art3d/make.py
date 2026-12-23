"""python make.py plate|pressed|eyes|bite|chew [names]|single N  renders one set of pictures into out/."""
from scene import *
import json
from bpy_extras.object_utils import world_to_camera_view
EYES, MOUTH = (-300, -450, 300, -200), (-370, -210, 370, 440)
CALM, UNSURE, SCARED = (-.02, .0), (.05, -.18), (.09, -.34)
what = sys.argv[1]
HI = 1.5
if what == 'plate':
    setup(HI, 80); pose(lid=CALM[0], anger=CALM[1])
    dg = bpy.context.evaluated_depsgraph_get(); spots = []
    for i, t in enumerate(teeth):
        way = 1 if i < LOW else -1
        p = [world_to_camera_view(S, C, t.matrix_world @ Vector((0, 0, z * way))) for z in (0, .2, .4)]
        spots.append([[round((q.x - .5) * UNIT_W, 1), round((.5 - q.y) * UNIT_H, 1)] for q in p])
    json.dump({'teeth': spots, 'eyes': EYES, 'mouth': MOUTH}, open(os.path.join(OUT, 'spots.json'), 'w'))
    render('plate')
if what == 'pressed':
    setup(HI, 80, crop=MOUTH); pose(lid=CALM[0], anger=CALM[1], down=range(N_TEETH)); render('pressed')
if what == 'eyes':
    setup(HI, 64, crop=EYES)
    for name, (lid, anger) in (('calm', CALM), ('unsure', UNSURE), ('scared', SCARED)):
        for side, look in (('l', (-.42, -.25)), ('c', (0, -.25)), ('r', (.42, -.25))):
            pose(lid=lid, anger=anger, look=look); render(f'eyes-{name}-{side}')
    pose(lid=1.02, anger=.0); render('eyes-shut'); pose(lid=-.2, anger=.0); render('eyes-wide')
if what == 'bite':
    #        jaw  cam   up   fwd  lid  anger
    keys = [(53, .00, .00, .00, -.2, .0), (60, .00, .02, .10, -.2, .0), (62, .06, .10, .10, .1, .2), (36, .40, .42, -.35, .4, .3), (4, .92, .20, -.50, 1.0, .1),
            (11, 1.08, .06, -.25, 1.02, .0), (4, 1.02, .0, -.08, 1.02, .0), (3, 1., .0, .0, 1.0, .0), (3, 1., .0, .0, .5, .0), (3, 1., .0, .0, .0, -.1)]
    end = dict(look=Vector((0, -.50, .98)), elev=math.radians(31), dist=11., across=3.45)
    def step(f):
        jaw, k, up, fwd, lid, anger = keys[f]
        m = lambda a, b: a + (b - a) * k
        aim(LOOK.lerp(end['look'], k), m(ELEV, end['elev']), m(DIST, end['dist']), m(4.75, end['across']))
        croc.location.y = fwd; pose(jaw=jaw, lid=lid, anger=anger, bob=up, look=(.45, .4) if f > 7 else (0, 0))
        for o, ps in [(head, ['rotation_euler']), (croc, ['location']), (C, ['location', 'rotation_euler']), (throat, ['scale']), (cam, ['lens'])] + [(e, ['location', 'rotation_euler']) for e in eyes] + [(l, ['rotation_euler']) for l in lids]:
            for p in ps: o.keyframe_insert(p, frame=f)
    for f in range(len(keys)): step(f)
    setup(.62, 72); S.render.use_motion_blur = True; S.render.motion_blur_shutter = .55
    for f in range(len(keys)):
        if f == len(keys) - 1: setup(HI, 80); S.render.use_motion_blur = False
        S.frame_set(f); render(f'bite{f}')
if what == 'chew':
    # After the bite, from where its camera ends: mouth full to one side, then the other, shut, and a wink.
    aim(Vector((0, -.50, .98)), math.radians(31), 11., 3.45); setup(HI, 80)
    for name, jaw, lid, turn, up in (('chew0', 13, 1.02, .045, .05), ('chew1', 13, 1.02, -.045, .05), ('chew2', 3, 1.0, .0, .0), ('wink', 5, .0, .0, .02)):
        if sys.argv[2:] and name not in sys.argv[2:]: continue
        croc.rotation_euler.z = turn; pose(jaw=jaw, lid=lid, anger=-.1 if name == 'wink' else .0, bob=up, look=(.45, .4) if name == 'wink' else (0, 0))
        if name == 'wink': lids[0].rotation_euler = (math.radians(-38 + 118), 0, 0)
        render(name)
if what == 'single':
    # Each tooth pushed in on its own; the argument picks every third one.
    setup(HI, 64, crop=MOUTH)
    for i in range(int(sys.argv[2]), N_TEETH, 3): pose(lid=CALM[0], anger=CALM[1], down=(i,)); render(f'single{i}')
