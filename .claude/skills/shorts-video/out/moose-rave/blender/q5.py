"""Beats 29-37: floss, heel spin, dive onto the antlers, headspin, antler freeze, kick-up."""
from show import *
ez = lambda b, a, c, p=1.: min(1., max(0., (b - a) / (c - a))) ** p
# ---- floss: the hands travel round the body on an arc (outside -> across in front -> outside -> across behind), so they never cut through it
def swing(q):
    """Half beat clock: value of the swing side, +1 on even q, -1 on odd; waits, then whips into the hit, tiny overshoot after it."""
    n = math.floor(q); t = q - n; s = 1 if n % 2 == 0 else -1; m = ez(t, .22, 1, 1.7); m = m * m * (3 - 2 * m) * .5 + m * .5; return s * (1 - 2 * m) * (1 + .07 * math.exp(-t * 9) * math.sin(t * 14))
def floss(b, low=0.):
    q = b * 2; s = swing(q); k = q % 4; n = pul(q, 4)
    def arm(sd):
        a = (1 - sd * s) / 2; j = (k + (0 if sd > 0 else 3)) % 4; f = -1 if j < 2 else 1; th = math.radians(98 * a) * f      # a 0 = own side, 1 = across; f -1 front, +1 behind
        w = max(0, a) ** 3; return V(sd * ((1.0 - .24 * a) * math.cos(th) + (.12 if f < 0 else .16) * w), (.60 if f < 0 else .58) * math.sin(th), -.60 + .06 * w), V(sd * (1 - .3 * w), f * (.25 + 1.0 * a), .1 - .1 * a)
    (hl, el), (hr, er) = arm(1), arm(-1); return P(hip=(-.27 * s, 0, -.09 - .06 * n - .20 * low), hroll=-12 * s, lean=5 + 6 * low, side=11 * s, cyaw=-5 * s, head=(0, 2 + 6 * pul(b), -5 * s), hl=hl, hr=hr, el=el, er=er, cl=1, cr=1, fl=(.30, 0, 0, 18, 0), fr=(-.30, 0, 0, -18, 0))
# ---- heel spin -> dive -> headspin -> freeze -> kick-up. Turns to his right (yaw goes down).
OPEN = P(hip=(.02, 0, -.10), lean=0, side=-6, head=(0, 0, 0), hl=(.88, -.12, .10), hr=(-.88, -.12, .10), el=(0, .4, -1), er=(0, .4, -1), cl=.1, cr=.1, fl=(.12, -.20, .16, 14, 22), fr=(-.02, -.17, 0, -4, -14))
TUCK = merge(OPEN, hip=(.04, 0, -.05), side=0, hl=(-.06, -.46, .02), hr=(.06, -.42, -.12), el=(1, -.3, -.5), er=(-1, -.3, -.5), cl=.9, cr=.9, fl=(.10, -.26, .46, 26, 30))
STOMP = P(hip=(0, .03, -.26), lean=16, head=(0, 0, 0), hl=(.80, -.30, .16), hr=(-.80, -.30, .16), el=(.2, .4, -1), er=(-.2, .4, -1), cl=.05, cr=.05, fl=(.40, 0, 0, 26, 0), fr=(-.40, 0, 0, -26, 0))
COIL = merge(STOMP, hip=(0, .10, -.50), lean=36, head=(0, -14, 0), hl=(.62, .34, -.42), hr=(-.62, .34, -.42), el=(.5, .8, .3), er=(-.5, .8, .3), cl=.8, cr=.8)
PUSH = merge(STOMP, hip=(0, 0, .02), lean=10, head=(0, -10, 0), hl=(.45, -.40, .55), hr=(-.45, -.40, .55), el=(1, 0, 0), er=(-1, 0, 0), fl=(.38, .04, .045, 22, 34), fr=(-.38, .04, .045, -22, 34))
BALL = P(hip=(0, 0, 0), lean=14, head=(0, 0, 0), hl=(.62, -.40, .20), hr=(-.62, -.40, .20), el=(1, .2, -.3), er=(-1, .2, -.3), cl=.5, cr=.5, fl=(.28, -.30, .52, 12, 30), fr=(-.28, -.30, .52, -12, 30))
HEAD = (0, 5, 0)
UP = dict(lean=0, head=HEAD, el=(0, .5, .6), er=(0, .5, .6), cl=.05, cr=.05)
SPLIT = P(**UP, hl=(.86, -.10, -.02), hr=(-.86, -.10, -.02), fl=(1.04, 0, .52, 35, 30), fr=(-1.04, 0, .52, -35, 30))       # wide open legs (whole beats)
SCIS = P(**UP, hl=(.80, -.18, -.24), hr=(-.80, -.18, -.24), fl=(.12, -.80, .36, 4, 20), fr=(-.12, .74, .30, -4, 40))         # one leg front, one back (half beats)
SCIS2 = P(**UP, hl=(.80, -.18, -.24), hr=(-.80, -.18, -.24), fl=(.12, .74, .30, 4, 40), fr=(-.12, -.80, .36, -4, 20))
FREEZE = P(**{**UP, 'cr': .7, 'er': (-1, 0, .3)}, hip=(0, 0, 0), hl=(.88, -.05, .06), hr=(-.40, -.46, -.42), fl=(.34, -.42, .62, 30, 25), fr=(-.62, .10, .12, -25, 35))
LAND = merge(STOMP, hip=(0, .06, -.38), lean=24, head=(0, -8, 0), hl=(.74, -.34, -.10), hr=(-.74, -.34, -.10))
KEYS = [(32, OPEN), (32.35, OPEN), (32.62, TUCK), (32.86, TUCK), (33, STOMP), (33.12, STOMP), (33.36, COIL), (33.50, PUSH), (33.72, BALL), (33.80, BALL), (34, SPLIT), (34.5, SCIS), (35, SPLIT), (35.5, SCIS2), (36, FREEZE), (36.2, FREEZE), (36.36, merge(BALL, head=HEAD, lean=4)), (36.62, BALL), (36.70, BALL), (36.86, LAND), (37, STOMP)]
J0, J1, K0, K1 = 33.50, 34., 36.36, 36.86
def body(b):
    p = seq(b, KEYS, .3); f = b
    if f < 33: yaw = 24 * (1 - ez(f, 32, 32.12)) - 720 * ez(f, 32.04, 33, .92)
    elif f < J0: yaw = -720
    elif f < J1: yaw = -720 - 180 * ez(f, J0, J1)
    elif f < 36: yaw = -900 - 720 * ez(f, 34, 35.97)
    elif f < K0: yaw = -1620 + 7 * math.exp(-(f - 36) * 9) * math.sin((f - 36) * 26) - 14 * ez(f, 36.12, K0)
    else: yaw = -1634 - 166 * ez(f, K0, K1 - .04)
    pit = 0 if f < J0 else 180 * ez(f, J0, J1) if f < J1 else 180 if f < K0 else 180 + 180 * ez(f, K0, K1)
    return merge(p, spin=(yaw, pit, 0))
_A = {}
def lowest(S):
    """Lowest z of the antlers for the pose just set."""
    if not _A:
        d = bpy.context.evaluated_depsgraph_get(); v = []
        for q in (-1, 1): o = bpy.data.objects[f'Antler{q}']; me = o.evaluated_get(d).to_mesh(); B = o.matrix_basis; v += [tuple(B @ w.co) for w in me.vertices]
        _A['v'] = np.array(v)
    M = np.array(S.M.hd.matrix_world); return float((_A['v'] @ M[2, :3]).min() + M[2, 3])
def hs(S, p): S.M.pose(merge(p, root=(0, 0, 0)), 0, S.b); return .004 - lowest(S)
def spin(S, b):
    p = body(b); x = 0.; z = .16 * math.sin(math.pi * ez(b, 32.82, 33))      # small hop out of the spin into the stomp
    if J0 <= b < J1: t = ez(b, J0, J1); z = hs(S, body(J1)) * t + 4 * .45 * t * (1 - t); x = .45 * math.sin(math.pi * t)
    elif J1 <= b < K0: z = hs(S, p)
    elif K0 <= b < K1: t = ez(b, K0, K1); z = hs(S, body(K0 - 1e-6)) * (1 - t) + 4 * .18 * t * (1 - t); x = .75 * math.sin(math.pi * t)
    S.moose(merge(p, root=(x, 0, z)), yaw=0, jaw=.9 if J0 < b < 34.6 or b > 36 else .35 * pul(b)); inv = ez(b, J0 + .2, J1) * (1 - ez(b, K0, K1 - .1))
    if inv > 0: M = S.M.ck.matrix_world.copy(); S.M.ck.matrix_world = M @ Matrix.Rotation(-inv * .75, 4, 'X')      # chain swings outward instead of sticking to the chest
def fire(S, b, a):
    """Both pairs of jets at height a (0..1)."""
    for me, co, L, sd, k, e in S.W.fire: h = -co[:, 2] / L; v = co.copy(); r = np.abs(co[:, :2]).max(); an = np.arctan2(co[:, 1], co[:, 0]); g = (np.sin(np.pi * np.clip(h, 0, 1) ** .55) * 1.3 + .1) * (1 - .35 * np.sin(h * 9 - b * 14 + sd) * h); v[:, 0] = np.cos(an) * r * g + .12 * np.sin(h * 6 - b * 11 + sd) * h; v[:, 1] = np.sin(an) * r * g; v[:, 2] *= .15 + .85 * a; me.vertices.foreach_set('co', v.ravel()); me.update()
    setv('fire0', a); setv('fire1', a); [setattr(l.data, 'energy', 300 * a) for l in S.W.fl]
SP = [(-1.22, -1.0, 0, 200, .8), (1.24, -1.15, 0, 20, .8), (-1.75, .35, 0, 100, 1.), (1.8, .3, 0, 300, .9), (-2.6, 1.0, 0, 50, 1.), (2.65, 1.1, 0, 160, 1.05), (-2.5, -.6, 0, 250, 1.), (2.45, -.7, 0, 30, 1.), (-3.3, .2, 0, 10, 1.), (3.3, .3, 0, 190, 1.)]      # beside him, never between the lens and his feet
def s_floss(S, b, u):
    S.moose(floss(b, ez(b, 30.6, 31) * (1 - ez(b, 31.5, 32))), yaw=0, jaw=.5 * pul(b)); S.fish(0, f_rock(b), (-1.4, 1.75), 14); S.fish(1, f_rock(b), (1.4, 1.75), -14)
    S.floppers('q5a', spots=SP); S.spot((0, .2, 1.6), 900); return (0, -5.75 + .2 * u, 1.5), (0, .2, 1.72), 36
def s_spin(S, b, u):
    spin(S, b); S.fish(0, f_rock(b), (-1.72, 1.75), 24); S.fish(1, f_rock(b), (1.72, 1.75), -24); S.floppers('q5b', spots=SP[2:]); S.spot((0, .2, 1.4), 2400)
    if b > 33.9: S.punch = 1.5; fire(S, b, max(.12, ez(b, 33.9, 34) * math.exp(-max(0, b - 34.3) * 2)))
    return (-.9 + .3 * u, -5.75 + .1 * u, .9), (.02, .2, 1.82), 30
def s_head(S, b, u):
    spin(S, b); S.fish(0, f_rock(b), (-1.85, 1.75), 24); S.fish(2, f_rock(b), (1.42, 1.75), -24); S.floppers('q5c', spots=SP[2:]); S.spot((0, .2, 1.2), 2400); w = smooth((b - 35.2) / 1.1)
    fire(S, b, max(.12, math.exp(-(b - 35) * 2.2), ez(b, 35.9, 36) * math.exp(-max(0, b - 36.5) * 2))); S.punch = 1.35
    return (.9 - .5 * w, -4.5 - 1.5 * w, .32 + .25 * w), (0, .2, 1.45 + .4 * w), 29
SHOTS = [(29, 32, s_floss), (32, 35, s_spin), (35, 37, s_head)]
