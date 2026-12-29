"""PIGEON 05 kit r4 (shots 20-25): screamers, runners, loose hats, robber with one sock, loose shoe and sack"""
from world import *
import claybody as CB, clay
def hat_on(who, up=0, side=0, tip=0, spin=0):
    """hat of `who` that can jump off the head (head units, 1.95 cm)"""
    f = HATS[who]; h = clay.WHO[who]['hair']
    def g(F, M):
        if up > .01: F.blob((-3.0, 0, 4.4), (10.4, 9.9, 9.4), h, 3, .035, M, seed=3)          # her own hair under the hat
        f(F, M @ Tr(0, side, up) @ Rx(tip) @ Rz(spin))
    return g
def runner(t, who, x, y, yaw, v=2.4, st=.42, step=36, p=0, arms='up', f=None, name=None, wob=0, **kw):
    """panic run from (x, y) along yaw, feet planted (v = m/s)"""
    ph = t * v / (stride(step) / 100) + p; w = walk(ph, step, 17, 8, 61); q = pose(w); sw = w['_sw']; b = 5 * abs(math.sin(2 * math.pi * ph)); q['hip'] = (0, 0, q['hip'][2] + .3 * b); q['lean'] = 13; q['twist'] = -9 * sw
    if arms == 'up': hs = ((26 + 5 * sw, 31, 122 + 7 * wave(t, 3.1, p)), (26 - 5 * sw, -31, 122 + 7 * wave(t, 3.4, p + .4))); pl = ((1, 0, .2), (1, 0, .2)); g = (.05, .05); el = ((-.1, 1, -.3), (-.1, -1, -.3))
    else: hs = (swing(w, 0, 30, 76), swing(w, 1, 30, 76)); pl = (None, None); g = (.8, .8); el = None
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); d = t * v
    def g_(F): o = person(F, who, **(q | dict(hands=hs, palm=pl, grip=g, elbow=el, head=(9 * wave(t, 1.1, p), -9 + 3 * sw, 5 * wave(t, .9, p)), lid=0, brow=.9, st=st) | dress(who) | kw)); extra(F, who, o); f and f(F, o)
    put(name or who + str(p), g_, x + d * c, y + d * s, 0, yaw + wob * wave(t, .8, p))
def sock_foot(F, i0, i, col='#f4f1ea', band='#ff3f8e'):
    """turns shoe i (0 left, 1 right) of a person added since part i0 into a sock foot"""
    k = i0 + 4 * i; w, tr, c, m, r = F.P[k + 2]; z = r[:, 0]; C = np.where((np.floor((z - z.min()) / 5.2) % 2 == 0)[:, None], L(col), L(band)); F.P[k + 2] = (w, tr, C, m, r); w, tr, c, m, r = F.P[k + 3]; F.P[k + 3] = (w * 1.0 + (w.mean(0) - w) * .30 + [0, 0, 1.2], tr, np.broadcast_to(L(col), c.shape), m, r)
def shoe(F, M=np.eye(4), col='#c8ff3a'):
    """robber's loose shoe, sole on z = 0, toe +x, dark hole on top"""
    F.blob((3.5, 0, 5.0), (13, 6.4, 5.4), col, 2, .05, M, seed=6); F.blob((4, 0, 1.9), (14, 7.0, 2.2), '#dcdcd8', 2, .02, M, seed=7); F.tube([(-3.5, 0, 7), (-4.5, 0, 12.5)], (6.6, 6.2), col, 12, 1, M, lump=.02, ends=False, seed=3); F.tube([(-4.4, 0, 11.3), (-4.5, 0, 12.3)], (5.9, 6.0), '#1a1b20', 12, 1, M, lump=0, side=(0, 1, 0))
    for i in range(3): F.tube([(2.6 + 2.6 * i, -4.0, 9.2 - .9 * i), (3.0 + 2.6 * i, 0, 10.7 - 1.0 * i), (2.6 + 2.6 * i, 4.0, 9.2 - .9 * i)], .8, '#ffffff', 5, M=M, side=(1, 0, 0))
def floor_sack(F, sq=0, full=.45):
    """the sack on the floor, sq 0 = hanging shape .. 1 = slumped"""
    H = 40 - 14 * sq; b = 1 + .42 * sq; F.tube([(0, 0, 3), (0, 0, 10 - 3 * sq), (1 * sq, 0, H * .55), (3 * sq, 1, H * .86), (6 * sq, 2 * sq, H)], (10 * b, 14 * b, 12 * b, 5.0, 3.0), '#c9a26a', 13, .92, lump=.09, seed=4); F.tube([(3 * sq, 1, H * .84), (3.8 * sq, 1, H * .92)], 5.4, '#8a6a3a', 9, ends=False); F.tube([(5 * sq, 2 * sq, H * .97), (9 * sq, 3 * sq, H * 1.12)], (4, 7.5), '#c9a26a', 9, .7, lump=.14, ends=False, seed=8); F.tube([(9 * sq, 3 * sq, H * 1.11), (9.2 * sq, 3 * sq, H * 1.13)], 6.6, '#5a4428', 9, .7, lump=0)
BRIM = np.linalg.inv(Tr(-.9, 0, 1.4) @ Ry(-9)); BR = 18.5 * 1.95            # church hat about the middle of its brim, brim radius in cm
def loose_hat(F, who, x, y, head, ang, spin, lift=0):
    """hat on the floor at (x, y) cm. ang 90 = stands on the brim and rolls along `head` deg, 0 = lies flat, crown up; spin = rolled degrees"""
    a = math.radians(ang); i0 = len(F.P); HATS[who] and HATS[who](F, Tr(x, y, BR * .97 * abs(math.sin(a)) + .8 + 2 * abs(math.cos(a)) + lift) @ Rz(head) @ Rx(ang) @ Rz(-spin) @ Sc(1.95) @ Tr(1.5, 0, -6) @ BRIM)
    lo = min(p[0][:, 2].min() for p in F.P[i0:]) - lift - .3; F.P[i0:] = [(p[0] - [0, 0, lo],) + tuple(p[1:]) for p in F.P[i0:]]      # rests on the floor
def leaf(F, a, wood='#7a4526'):
    """church door leaf, hinge at 0, points along +y when a = 0, turns towards +x"""
    m = Rz(-a); bx(F, (0, 35.5, 108), (6, 70, 214), mix(wood, '#ffffff', .10), m, seed=5); [bx(F, (s * 3.6, 35.5, z), (2, 48, 66), wood, m, seed=6) for z in (62, 152) for s in (1, -1)]; [F.blob((s * 5.5, 63, 104), (3, 3, 3), '#f0b428', 2, .02, m, mat='horn') for s in (1, -1)]
