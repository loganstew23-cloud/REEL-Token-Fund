"""kit r4 (shots 20 to 25). office(t) = THE CORNER OFFICE: windows behind and at the right, giant bossdesk, big red swivel, gold lamp, plant.
  desk top z .765, its front edge (towards us) at y = desk y - .55, hero on the desk: put(..., z=.765); hero on the chair: z = seat(up)"""
from world import *
from props5 import suit
CARPET = '#7a5aa6'; DESK = (0, 2.2); CHAIR = (0, 3.0); CK = 1.3; TOP = .765
def seat(up=0): return (48.0 + up) * CK / 100                              # top of the red chair's seat in metres
def desklamp(F): F.tube([(0, 0, 0), (0, 0, 2.5)], (9, 8), GOLD, 14, lump=0, mat='horn'); F.tube([(0, 0, 2), (0, 0, 30)], 1.2, GOLD, 8, lump=0, mat='horn'); F.tube([(0, 0, 28), (0, 0, 41)], (13, 8), '#1f9a5a', 16, lump=0, mat='horn')
def office(t, desk=DESK, chair=CHAIR, spin=0, up=22, wy=4.0, wx=2.3, pencil=1, lamp=1, rain=1, plants=1):
    """desk / chair / pencil = None or 0: leave it out. spin = deg, up = cm the seat is raised. wy / wx = distance of the back / right window wall"""
    floor(CARPET); back('win', wy, t, n=4, rain=rain, top=300); side(1, wx, 'win', t, y=wy - 3.5, n=4, rain=rain, top=300)
    if desk: put('bd', bossdesk, *desk, 0, -90)
    if chair: put('redchair', lambda F: swivel(F, spin, '#e0342e', CK, up), *chair, 0, -90)
    if desk and pencil: put('pcl', lambda F: pencil_(F, Tr(0, 0, 77.6) @ Rz(25)), desk[0] + .45, desk[1] - .2, 0, 0)
    if desk and lamp: put('lmp', desklamp, desk[0] - 1.05, desk[1] + .15, TOP, 0)
    put('rug', lambda F: [F.blob((0, 0, h), (r, r * .62, .5), c, 3, .01) for h, r, c in ((.9, 150, GOLD), (1.3, 142, '#ff4f9a'), (1.7, 104, '#5b2f8a'))], 0, desk[1] - 1.25 if desk else 1, 0, 0)
    if plants: put('pla', lambda F: plant(F, 1.7), wx - .5, wy - .55, 0); put('plb', lambda F: plant(F, 1.5, 4), -1.9, wy - .5, 0)
def loc(x, y, yaw, p, z=0):
    """world point p (m) -> local cm of a figure put at (x, y, z) with yaw"""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); a, b = p[0] - x, p[1] - y; return (100 * (a * c + b * s), 100 * (-a * s + b * c), 100 * (p[2] - z))
def bird_glasses(F, M, col='#ffffff'):
    """the boss's white glasses on the hero. M = his head matrix"""
    for s in (1, -1): F.tube([ap(M @ Tr(.66, .62 * s, .20) @ Rz(42 * s), (0, .56 * math.cos(a), .54 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 21)], 1.0, col, 7, lump=0, mat='horn', side=(1, 0, 0), ends=False)
    F.tube([ap(M, p) for p in ((.98, .22, .36), (1.10, 0, .44), (.98, -.22, .36))], .9, col, 7, lump=0, mat='horn')
def boss_extra(F, o, gl=1):
    if gl: return extra(F, 'boss', o)
    suit(F, o['torso'], fork=0, shirt='#fff4c8', tie='#ffd24a', lapel='#d62a70'); [F.blob(ap(o['head'], (.1, 7.9 * s, -3.7)), (1.6, 1.6, 1.6), GOLD, 2, .02, mat='horn') for s in (1, -1)]
