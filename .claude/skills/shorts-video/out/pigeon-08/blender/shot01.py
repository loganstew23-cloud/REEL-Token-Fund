"""01: God went on break (T0 0, 1.25 s). LOOK of the film. Hero big on God's golden desk yells at us; behind him God walks off over the clouds with his suitcase and waves; wall of little TVs, all happy, only GARY frowns. Shot 43 ends on this picture at t = 0 (look_cam, office, god_, bird)"""
from world import *
T0 = 0; HERO = (-.02, 2.00, DTOP)
def look_cam(t): k = t / 1.25; aim((.06 - .03 * k, .50 + .10 * k, 1.40 - .02 * k), (.045, 2.2, 1.215), 47 + 2 * k, 1.54, 9)
def office(t): heaven(hole=(-20, 420, 230)); desk_(0, 2.1); tvs(t, .56, 3.1, .92, cols=2, rows=3, who=('gary', 'lady', 'gran', 'teen', 'poopman', 'staff'), dx=.43); put('rb', lambda F: redbutton(F), .37, 1.98, DTOP, -90)
def god_(t, wave_=1):
    """God seen from behind at an angle, walks away to the left, looks back over his shoulder and waves"""
    ph = .15 + t * .8 / (stride(24) / 100); w = walk(ph, 24)
    def g(F): o = person(F, 'god', **(pose(w) | dict(twist=0, hands=((12, 50, 74), (6, -36, 134 + 5 * wave(t, 2.2))), palm=((0, -1, 0), (-1, -.2, 0)), grip=(.9, .05), head=(-84, -2, 0), smile=.9, lid=.1, st=.34))); extra(F, 'god', o, 1); godhalo(F, o['head']); suitcase(F, Tr(*o['hold'][0]) @ Rz(0))
    put('god', g, -.52 - .05 * t, 3.9 + .55 * t, 0, 100, k=.0115)
def bird(t, m): j = snap(t, .12, .10) * (1 - snap(t, .95, .14)); return dict(pitch=-3 - 6 * m, head=(4 - 30 * snap(t, .40) + 34 * snap(t, .62), 2 - 8 * m, 0), hx=(0, 2 * m), wings=(-55 + 82 * j, -55 + 82 * j) if j > .02 else None, lid=.36 - .32 * snap(t, .10), st=.045, open=m, puff=1 + .03 * m)
def draw(t):
    office(t); god_(t); put('hero', lambda F: hero(F, .5, **bird(t, talk(T0 + t)['open'])), *HERO, -86)
if __name__ == '__main__': import world as W; W.run(1, draw, look_cam)
