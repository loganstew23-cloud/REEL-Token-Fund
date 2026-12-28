"""helpers of agent r4 (shots 15-18): small busy groups. st = mesh step; all are functions of time"""
from world import *
def boss(t, x, y, yaw=-70, v=0, st=.3, step=24, sway=1, staff=True, sst=None, p_head=(0, 6, 0), lift=0, **k):
    """(x, y) = place of the ugly dog at t = 0; the stroller rolls v m/s along yaw. k = head, lid, gaze, open ... of the dog"""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); d = t * v; ph = d / (stride(step) / 100) + .1; k = dict(head=(0, 0, 0), open=.12) | k
    def f(F):
        if staff:
            p = pose(walk(ph, step)) if v else dict(hip=(0, 0, 61.5 + .4 * wave(t, .4)), feet=((3, 9, 0, 0), (-4, -9, 0, 0)))
            p['lean'] = 11; person(F, 'staff', **p, hands=((29, 12, 92), (29, -12, 92)), grip=(.95, .95), palm=((.2, 0, -1),) * 2, head=p_head, lid=.08 + .9 * blink(t % 2.7, .7), smile=.25, st=sst or st)
        F.M = Tr(83, 0, 0); stroller(F, -d / .094); F.M = Tr(85, 0, 46 + (.35 * wave(t, 3.1) if v else 0) + lift) @ Rx(1.2 * sway * wave(t, .7)); dog(F, 'ugly', dogpose('ugly', 'sit'), wag=wave(t, 1.5), sweater='#e0342e', st=st, **k); F.M = np.eye(4)
    put('boss', f, x + (d - .87) * c, y + (d - .87) * s, 0, yaw)
def ball_pair(t, x, y, yaw=0, st=.42, T=1.7, p0=0):
    """lady throws a ball up and catches it; spotty bows and follows it with his head (dog in front of her, along yaw)"""
    u = ((t + p0) % T) / T; up = clamp((u - .25) / .6); z = 118 + 62 * 4 * up * (1 - up); hz = 112 + 8 * math.sin(math.pi * clamp(u / .25)) - 4 * (up == 0)
    def f(F): person(F, 'lady', lean=4, twist=6 * wave(t, .5), feet=((4, 10, 0, 0), (-4, -9, 0, 0)), hands=((34, 12, hz), (22, -25, 88)), palm=((0, 0, 1), None), grip=(.35, .4), head=(0, -14 * (z > 140) + 4, 0), smile=.6, st=st); ball(F, (34, 12, z), spin=400 * u)
    put('lady', f, x, y, 0, yaw); c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    put('spotty', lambda F: dog(F, 'spotty', dogpose('spotty', 'bow'), wag=wave(t, 3), open=.55, head=(0, -26 - 12 * (z > 140), 0), st=st), x + 1.15 * c, y + 1.15 * s, 0, yaw + 180)
def sitter(t, breed, x, y, yaw, st=.42, collar='#2f6fe0', p=0, mode='sit', **k):
    put(breed, lambda F: dog(F, breed, dogpose(breed, mode), wag=wave(t, 2.2, p), collar=collar, st=st, **(dict(open=.35 + .1 * wave(t, 2.6, p), head=(18 * wave(t, .35, p), 0, 0)) | k)), x, y, 0, yaw)
def wing_hero(F, t, **k): return pigeon(F, .5, **(dict(lid=.36) | k))
def biscuit(F, M):
    """bone-shaped dog biscuit, 9 cm, along x"""
    F.tube([(-3, 0, 0), (3, 0, 0)], 1.35, '#d9a35a', 8, .8, M, lump=.03)
    for x in (-3.6, 3.6):
        for y in (-1.3, 1.3): F.blob((x, y, 0), (1.6, 1.6, 1.2), '#d9a35a', 2, .03, M)
def to_world(p, x, y, yaw): return A3((x, y, 0)) + .01 * (Rz(yaw)[:3, :3] @ A3(p))
def to_local(w, x, y, yaw): return Rz(-yaw)[:3, :3] @ (A3(w) - (x, y, 0)) * 100
