"""SHOT 09 (31.02-34.98 s): But at gate 17, Mervin sees the wing bending in the wind and freezes.
Gate 17, day. Camera behind Mervin (three-quarter from his left) at the window wall, the teal 17 sign above him. Mervin
floats up to the glass, smooshes his huge nose and mittens on it (greasy prints stay), giggles, watches the plane's wing
tip bob up and down in the gusts (windsock whipping outside), realises, jerks back and FREEZES stiff mid-step: one leg up,
arms out, eyes wide, the duck tower trembling.
usage: /opt/bpy/bin/python shot09.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP
import kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 51; KEYF = dict(a=1, b=22, c=FRAMES)
rad = math.radians

s = W.setup_inside(spp, pct)
gt = W.gate(); O = W.GATE; WY = gt['window_y']; pl = gt['plane']
T.anim_setup(FRAMES)
# world.Plane's near wing tip pokes 0.5 m through the window wall: move the plane back (+Y) and along (+X) so the tip
# hangs right outside the bay under the 17 sign
K.plane_clear(gt, 2.6); pl.root.location.x += 4.6
BX0, BX1 = O.x + 22 / 8 * 6 - 11 + 0.06, O.x + 22 / 8 * 7 - 11 - 0.06      # window bay between mullions 6 and 7
BXC = (BX0 + BX1) / 2
GLY = WY - 0.06
K.glass_pane('Q3_glass', BX0, BX1, GLY, 0.5, 3.55)

# ---- the wing bobs in the gusts the whole shot (stronger towards the freeze)
for f in range(1, FRAMES + 1, 2):
    g = 0.6 + 0.6 * min(1.0, f / 30)
    pl.bend(f, 6 + 13 * g * math.sin(f / 9.0 * 2 * math.pi) + 3 * math.sin(f * 1.7))
sock = K.windsock('Q3_sock', (O.x + 13.5, WY + 7.5, 0), rot_z=160)
K.sock_flap(sock, FRAMES, amp=22, period=4.5)

# ---- Mervin: floats to the glass, smooshes face + mittens on it, watches the wing, freezes mid-step
mv = W.mervin(); RZ = 180
P0 = Vector((BXC - 0.75, WY - 1.75, 0)); PG = Vector((BXC - 0.1, WY - 0.665, 0))    # PG: standing pressed to the glass
mv.walk(1, 11, P0, PG, rot_z=RZ, step=5, arms_swing=18, leg_swing=20,
        extra=lambda c, f: (c.expr('smile'), c.pose(lean=-2, nod=4, tilt=8 if (round(f) // 5) % 2 else -6,
                                                    arms={'L': (-15 if (round(f) // 5) % 2 else 15, 12, 25), 'R': (15 if (round(f) // 5) % 2 else -15, 12, 25)},
                                                    legs={'L': (16 if (round(f) // 5) % 2 else -16, 0, 14), 'R': (-16 if (round(f) // 5) % 2 else 16, 0, 14)})))
press = {'L': (92, 30, 88), 'R': (92, 30, 88)}
def P(f, loc=PG, lean=0, nod=0, turn=0, tilt=0, side=0, arms=press, legs=None, expr='smile', eyes=None, look=(0, 0), bob=0.0):
    mv.place(loc, RZ); mv.bob(bob); mv.pose(lean=lean, side=side, nod=nod, turn=turn, tilt=tilt, arms=arms, legs=legs)
    mv.expr(expr, eyes=eyes); mv.look_at(*look); mv.key(f)
P(13, lean=-8, nod=4, arms={'L': (80, 25, 40), 'R': (80, 25, 40)}, expr='smile')                       # leans in (lean<0 = forward)
P(15, lean=-16, nod=2, expr='open', look=(0, 0.2), bob=-0.02)                                        # SPLAT on the glass
P(17, lean=-14, nod=4, expr='smile', look=(0, 0.4))
for i, f in enumerate((19, 21, 23, 25)):                                                             # eyes + head follow the bobbing tip, giggling
    up = i % 2 == 0
    P(f, lean=-14, nod=8 if up else -2, tilt=6 if up else -4, expr='laugh' if i == 1 else 'smile', look=(0.1, 0.8 if up else -0.6), bob=0.01 if up else -0.01)
P(27, lean=-13, nod=10, expr='open', eyes='wide', look=(0.1, 0.9))                                    # ...the wing is bending...
P(29, lean=-10, nod=10, expr='wide', look=(0.1, -0.5))
P(31, loc=PG + Vector((0, -0.2, 0)), lean=8, nod=12, arms={'L': (60, 30, 20), 'R': (60, 30, 20)}, expr='wide', look=(0, 0.6), bob=0.03)   # recoils
FR = PG + Vector((0, -0.32, 0))
freeze = dict(lean=8, nod=10, tilt=3, arms={'L': (40, 70, 0), 'R': (40, 70, 0)}, legs={'L': (62, 6, 88), 'R': (0, 0, 0)}, expr='wide', look=(0, 0.6))
P(33, loc=FR, **{**freeze, 'legs': {'L': (40, 4, 60), 'R': (0, 0, 0)}, 'arms': {'L': (35, 55, 10), 'R': (35, 55, 10)}})   # mid-step...
P(34, loc=FR, **{**freeze, 'lean': 11, 'arms': {'L': (44, 78, 0), 'R': (44, 78, 0)}, 'legs': {'L': (68, 6, 94), 'R': (0, 0, 0)}}, bob=0.04)  # SNAP (overshoot)
P(35, loc=FR, **freeze, bob=0.02)
P(FRAMES, loc=FR, **freeze, bob=0.02)
K.tremble(mv.root, 36, FRAMES, amp=0.012, seed=5, rot=1.2)
for i, f in enumerate(range(1, 34, 3)):
    W.duck_wobble(mv, f, amp=(1.0 if i % 2 else -1.0) * 0.8, phase=i * 0.8)
for f in range(35, FRAMES + 1):                                                                       # duck tower trembles
    W.duck_wobble(mv, f, amp=(0.35 if f % 2 else -0.35), phase=1.0)

# ---- nose smoosh + greasy prints left on the glass
nr = bpy.data.objects['Mervin_noseR']
for f, sc in ((1, (1, 1, 1)), (14, (1, 1, 1)), (15, (1.35, 1.35, 0.5)), (17, (1.25, 1.25, 0.62)), (27, (1.25, 1.25, 0.62)), (30, (1, 1, 1)), (31, (1.1, 1.1, 0.9)), (32, (1, 1, 1))):
    nr.scale = sc; nr.keyframe_insert('scale', frame=f)
s.frame_set(17); bpy.context.view_layer.update()
nose = bpy.data.objects['Mervin_nosetip'].matrix_world.translation; hl = K.hand_world(mv, 'L'); hr = K.hand_world(mv, 'R')
for nm, p, sz in (('Q3_smNose', nose, (0.2, 0.14)), ('Q3_smL', hl, (0.13, 0.17)), ('Q3_smR', hr, (0.13, 0.17))):
    o = K.smudge(nm, (p.x, GLY - 0.014, p.z), sz)
    K.key_vis(o, 1, False); K.key_vis(o, 15, True)
if os.environ.get('Q3NORENDER'): print('touch check: nose y', round(nose.y, 3), 'hands y', round(hl.y, 3), round(hr.y, 3), 'glass y', round(GLY, 3)); sys.exit()
print('touch check: nose y', round(nose.y, 3), 'hands y', round(hl.y, 3), round(hr.y, 3), 'glass y', round(GLY, 3))

# ---- light: warm window light on Mervin's face
LP.area('Q3_winKey', Vector((BXC + 1.5, WY + 2.5, 3.2)), Vector((BXC, WY - 0.7, 2.0)), energy=300, rgb=(1.0, 0.9, 0.72), size=3)

# ---- camera: behind Mervin, three-quarter from his left, the 17 sign above; slow push, snap-zoom at the freeze
cam = LP.camera((0, 0, 0), (0, 0, 0), 20)
LP.cam_key(cam, 1, Vector((BXC - 3.1, WY - 3.8, 2.0)), Vector((BXC - 0.1, WY + 0.9, 2.3)), lens=19)
LP.cam_key(cam, 20, Vector((BXC - 2.8, WY - 3.1, 2.05)), Vector((BXC + 0.3, WY + 1.2, 2.45)), lens=20)
LP.cam_key(cam, 33, Vector((BXC - 2.7, WY - 2.95, 2.05)), Vector((BXC + 0.3, WY + 1.0, 2.35)), lens=20)
LP.cam_key(cam, 35, Vector((BXC - 2.65, WY - 2.9, 2.05)), Vector((BXC + 0.65, WY + 0.3, 2.2)), lens=23)
LP.cam_key(cam, FRAMES, Vector((BXC - 2.6, WY - 2.85, 2.05)), Vector((BXC + 0.65, WY + 0.3, 2.2)), lens=24)

LP.finish()
if os.environ.get('Q3CHECK'):
    K.screen({'head': lambda: mv.head.matrix_world.translation, 'boot': lambda: mv.leg['L'][2].matrix_world.translation,
              'tip': lambda: pl.wing[-1][-1].matrix_world.translation, 'sign': gt['sign17'].location, 'sock': Vector((O.x + 13.5, WY + 7.5, 3.9))},
             [1, 15, 22, 34, FRAMES], cam)
if os.environ.get('Q3NORENDER2'): sys.exit()
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
