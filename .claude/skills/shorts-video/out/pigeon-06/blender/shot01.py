"""01: This motherfucker in a black dress hit the table with a hammer (T0 0, 3.0 s). LOOK of the film. Shot 36 repeats this picture (look_cam, swing, people): there the hero is the judge"""
from world import *
T0 = 0; JY = 4.3; HERO = (-.20, .98, 1.22); HIT = 1.82                     # JY = bench front behind the sill; hero stands on the sill
def look_cam(t): k = t / 3; aim((-.02 - .05 * k, -.10 + .06 * k, 1.66), (.015, 1.2, 1.485), 58 + 4 * k, 1.12, 9)
def swing(t):
    """hammer arm: 0 = high over the head .. 1 = on the block. At t = 0 it is UP (shot 36 ends there), hits at HIT, bounces twice"""
    up = 1 - ease((t - HIT + .10) / .10); b = max(0, t - HIT); return 1 - up - .22 * abs(math.sin(9 * b)) * math.exp(-5 * b) * (t > HIT) - .10 * ease((t - 1.35) / .3) * up
def hands(q): return ((38, 20, 63), (40 + 3 * q, -20, 106 - 41 * q))
def ham(F, o, q): hammer(F, Tr(*o['hold'][1]) @ Rz(16) @ Ry(-68 * (1 - q)))
def hands1(q): return ((38, 20, 63), (39 - 2 * q, -24 - 9 * q, 106 - 41 * q))      # for this shot: the head lands on the block in the middle of the desk
def ham1(F, o, q): hammer(F, Tr(*o['hold'][1]) @ Rz(16 + 56 * q) @ Ry(-68 * (1 - q)))
def people(t, y=JY):
    """seen from behind, between the sill and the bench"""
    stander(t, 'blue', -.62, y - 1.05, 70, st=.4, p=.3); stander(t, 'orange', .66, y - 1.1, 112, st=.4, p=1.1); sitter(t, 'typist', -1.62, y - .30, -90, st=.45, f=lambda F, o: nails(F, o), hands=((26, 8, 80 + 2 * wave(t, 3.5)), (26, -8, 80 - 2 * wave(t, 3.5))))
    put('ty', lambda F: typer(F, (0, 0, 74), t, .5), -1.62, y - .75, 0, -90)
def draw(t):
    q = swing(t); m = talk(T0 + t)['open']; j = max(0, 1 - abs(t - HIT - .05) / .10); sill_(); court(y=JY); people(t); put('blk', lambda F: block(F, (0, 0, 0)), -.06, JY + .03, 1.58)
    judge(t, y=JY, up=.35 + .25 * (1 - q), lean=4 + 10 * q, hands=hands1(q), head=(-6, 4 + 8 * q, 0), brow=-.6, lid=.25, smile=-.6, f=lambda F, o: ham1(F, o, q), elbow=(None, (-.3, -1, -.2)))
    turn = -4 + 74 * snap(t, .28) - 74 * snap(t, .82) + 70 * snap(t, HIT - .18) - 70 * snap(t, 2.42); w = snap(t, .30, .14) * (1 - ease((t - .80) / .18))
    def h(F): o = hero(F, .5, z=4 * j, pitch=-3 - 4 * m, head=(turn, 3 - 6 * m, 5 * snap(t, 2.42)), hx=(0, 1.5 * m), wings=(-60 + 92 * w, -62) if w > .02 else None, lid=.36 - .3 * (snap(t, HIT) - snap(t, 2.5)) + .9 * blink(t, .82, 2.42), st=.045, open=m); crumbs(F, o['body'])
    put('hero', h, *HERO, -80); put('bag', lambda F: breadbag(F, (0, 0, 2 * j), .78), .20, 1.10, 1.22, -60)
if __name__ == '__main__': import world as W; W.run(1, draw, look_cam)
