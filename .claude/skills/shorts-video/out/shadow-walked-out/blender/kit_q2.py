"""Kit of build agent q2 (shots 05-08).   import kit_q2 as Q
dance(c, f0, hero_f)  the shadow's dance: keys ONLY the pose + LOCAL root of a figure (c.root), so it works standing (put c.rig where you want it) and flat (W.lay(..., tilt=90): all moves read in the figure's x-z plane).
"""
import bpy, math, random
from mathutils import Vector, Matrix, Euler
import world as W, toolkit as T, blocky as B, blocky_act as A
rad = math.radians

# ==================================================================================== DANCE
def _low(c):
    """Lowest point of soles and knees under the root (root-local z), pure maths: works for a rig that lies flat."""
    U = c.U; P = Matrix.Translation(c.pelvis.location) @ c.pelvis.rotation_euler.to_matrix().to_4x4(); z = 9e9; out = {}
    for sd, sx in (('L', 1), ('R', -1)):
        h = P @ Matrix.Translation((sx * .5 * U, 0, 0)) @ c.hip[sd].rotation_euler.to_matrix().to_4x4(); k = h @ Matrix.Translation((0, 0, -U)) @ c.kn[sd].rotation_euler.to_matrix().to_4x4()
        pts = [k @ Vector((x * U, y * U, -U)) for x in (-.46, .46) for y in (-.56, .44)] + [k @ Vector((x * U, y * U, 0)) for x in (-.4, .4) for y in (-.5,)]
        out[sd] = k @ Vector((0, 0, -U)); z = min([z] + [p.z for p in pts])
    return z, out
def move(c, f, x=0, y=0, rz=0, ll=(0, 5), rl=(0, 5), lk=0, rk=0, body=(0, 0, 0), la=(0, 8), ra=(0, 8), le=0, re=0, lo=0, ro=0, head=(0, 0, 0), up=0, pin=None, loc0=(0, 0, 0)):
    """One dance key. Leg angles are given against the FLOOR (the body lean is taken out). le/re = elbow bend forward, lo/ro = elbow bend in the frontal plane (+ = on outward / upward). up = height over the floor. pin = ('L'|'R', x, y): that foot stands on this local spot."""
    l = (ll[0] + body[0], ll[1] + body[2]); r = (rl[0] + body[0], rl[1] - body[2]); c.pose(la=la, ra=ra, le=le, re=re, ll=l, rl=r, lk=lk, rk=rk, head=head, body=body)
    c.el['L'].rotation_euler.y = rad(-lo); c.el['R'].rotation_euler.y = rad(ro); z, ft = _low(c); c.pelvis.location.z += up - z; c.root.rotation_euler = (0, 0, rad(rz))
    if pin: q = Matrix.Rotation(rad(rz), 3, 'Z') @ ft[pin[0]]; x, y = pin[1] - q.x, pin[2] - q.y
    c.root.location = Vector(loc0) + Vector((x, y, 0)); c.key(f); return c
HAT_L = dict(la=(14, 132), lo=88); HAT_R = dict(ra=(14, 132), ro=88)                    # hand at the hat brim
HIP_L = dict(la=(0, 52), lo=-104); HIP_R = dict(ra=(0, 52), ro=-104)                    # hand on the hip
STEPS = [   # (frames before the hero pose, key)
    (-42, dict(x=0, ll=(0, 12), rl=(0, 12), **HIP_L, **HAT_R, head=(10, 0, 6), body=(0, 0, -4))),
    (-39, dict(x=.05, ll=(14, 14), lk=26, rl=(0, 12), **HIP_L, **HAT_R, head=(14, 0, 8), body=(0, 0, -8))),
    (-36, dict(x=0, ll=(0, 12), rl=(0, 12), **HIP_L, **HAT_R, head=(8, 0, 4), body=(0, 0, 5))),
    (-33, dict(x=-.15, ll=(6, 26), lk=20, rl=(6, 6), rk=10, la=(0, 60), lo=-60, ra=(0, 60), ro=60, body=(0, 0, 8), head=(0, 0, -8), up=.03)),
    (-30, dict(x=-.55, ll=(0, 40), rl=(30, 24), rk=52, la=(0, 100), ra=(0, 60), ro=-112, body=(0, 0, 10), head=(4, 30, 0))),                         # side lunge, arm shoots out
    (-27, dict(x=-.20, ll=(6, 10), rl=(6, 26), rk=20, lk=10, la=(0, 60), lo=60, ra=(0, 60), ro=-60, body=(0, 0, -6), head=(0, 0, 6), up=.03)),
    (-24, dict(x=.45, rl=(0, 42), ll=(30, 24), lk=52, ra=(0, 100), la=(0, 60), lo=-112, body=(0, 0, -12), head=(4, -30, 0))),                          # other side
    (-21, dict(x=.35, ll=(10, 6), rl=(10, 8), lk=24, rk=24, la=(20, 30), ra=(20, 30), lo=-60, ro=-60, body=(8, 0, 0), head=(16, 0, 0))),
    (-18, dict(x=-.75, ll=(0, 52), rl=(38, 20), rk=74, la=(0, 122), **HAT_R, body=(0, 0, 16), head=(6, 24, 6))),                                       # HIT: long low slide, hat held, arm up
    (-16.5, dict(x=-.60, rz=40, ll=(0, 20), rl=(12, 6), rk=30, la=(20, 60), lo=-70, **HAT_R, body=(0, 0, 4), head=(8, 0, 0))),
    (-15, dict(x=-.45, rz=190, ll=(24, 4), lk=72, rl=(0, 3), la=(40, 0), le=70, **HAT_R, head=(8, 0, 0), up=.02)),                                     # spin on one foot, hat held
    (-13.5, dict(x=-.40, rz=370, ll=(30, 4), lk=80, rl=(0, 3), la=(40, 0), le=70, **HAT_R, head=(8, 0, 0))),
    (-12, dict(x=-.35, rz=430, ll=(120, 0), lk=0, rl=(-10, 4), rk=6, la=(-50, 14), ra=(100, 0), body=(-26, 0, 0), head=(14, 0, 0))),                     # HIT: high kick
    (-10.6, dict(x=-.30, rz=446, ll=(36, 3), lk=0, rl=(8, 3), rk=60, la=(-52, 8), le=20, ra=(52, 8), re=50, body=(18, 0, 0), head=(-2, 0, 0))),
    (-9.2, dict(x=-.68, rz=450, rl=(36, 3), rk=0, ll=(8, 3), lk=60, ra=(-52, 8), re=20, la=(52, 8), le=50, body=(18, 0, 0), head=(6, 0, 0))),          # moonwalk: faces +x, glides to -x
    (-7.8, dict(x=-1.02, rz=450, ll=(36, 3), lk=0, rl=(8, 3), rk=60, la=(-52, 8), le=20, ra=(52, 8), re=50, body=(18, 0, 0), head=(-2, 0, 0))),
    (-6.8, dict(x=-.80, rz=400, ll=(30, 10), rl=(10, 10), lk=70, rk=70, la=(20, 40), ra=(20, 40), body=(6, 0, 0), head=(0, 0, 0))),
    (-6, dict(x=-.40, y=-.25, rz=378, ll=(8, 24), rl=(8, 24), lk=98, rk=98, la=(0, 104), ra=(0, 104), body=(-14, 0, 0), head=(-16, 0, 0))),             # HIT: knee slide, arms wide
    (-4, dict(x=.05, y=-.55, rz=365, ll=(16, 26), rl=(16, 26), lk=106, rk=106, la=(0, 128), ra=(0, 128), body=(-24, 0, 0), head=(-22, 0, 0))),
    (-3, dict(x=.08, y=-.55, rz=410, ll=(20, 6), rl=(20, 6), lk=46, rk=46, la=(50, -14), ra=(50, -14), le=80, re=80, body=(4, 0, 0), head=(6, 0, 0))),
    (-2, dict(x=.06, y=-.55, rz=540, ll=(4, 2), rl=(20, 2), rk=60, la=(56, -20), ra=(56, -20), le=92, re=92, head=(0, 0, 0), up=.05)),                  # full spin, arms in
    (-1, dict(x=.04, y=-.55, rz=664, ll=(4, 4), rl=(20, 6), rk=50, la=(50, -4), ra=(50, 20), le=80, re=60, head=(0, 0, 0), up=.03)),
    (0, dict(x=0, y=-.55, rz=720, rl=(0, 42), ll=(34, 18), lk=62, la=(0, 166), **HIP_R, body=(0, 0, 15), head=(-3, 30, 12))),                        # HERO: legs wide, one arm up to the sky, hand on the hip
    (2, dict(x=0, y=-.55, rz=720, rl=(0, 38), ll=(32, 17), lk=56, la=(0, 160), **HIP_R, body=(0, 0, 12), head=(0, 26, 9))),
    (6, dict(x=0, y=-.55, rz=720, rl=(0, 41), ll=(34, 18), lk=61, la=(0, 166), **HIP_R, body=(0, 0, 15), head=(-3, 30, 12))),
    (12, dict(x=0, y=-.55, rz=720, rl=(0, 39), ll=(32, 17), lk=57, la=(0, 163), **HIP_R, body=(0, 0, 13), head=(-1, 27, 10)))]
def dance(c, f0, hero_f, loc=(0, 0, 0)):
    """Key the dance on figure c (a W.shade) from f0 on; the hero pose lands on hero_f and is held 12 frames. Hits fall on hero_f - 30, -24, -18, -12, -6, 0 (the 6-frame beat).
    f0 earlier than hero_f - 42: it stands cool and taps on the beat until then. loc = offset of the local root. Travel: x -1.0 .. +.5, y -.55 .. 0 (metres at 1.64 m height)."""
    t0 = f0 - hero_f; cool = dict(STEPS[0][1])
    if t0 < -42:
        t = -42 - 6 * math.ceil((-42 - t0) / 6)
        while t < -42:
            for d, k in ((0, 0), (3, 1)): move(c, hero_f + t + d, loc0=loc, **STEPS[k][1])
            t += 6
    elif t0 > -42: move(c, f0, loc0=loc, **cool)
    for t, k in STEPS:
        if t >= t0 + (2 if t0 > -42 else 0): move(c, hero_f + t, loc0=loc, **k)
    return c
