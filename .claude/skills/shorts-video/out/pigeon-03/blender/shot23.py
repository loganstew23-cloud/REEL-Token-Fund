"""23: put a little string on me (.15-1.1) so he don't get lost (1.2-2.1). The pigeon walks the old man; the camera opens from the string to the man on its other end"""
from kit_r6 import *
T0 = 54.83; V_ = .36; YAW = 78
def draw(t):
    d = t * V_ - .72; q = math.radians(YAW); x, y = .10 + d * math.cos(q), .05 + d * math.sin(q); w = pwalk(d * 100 / pstride(11), 11)
    turn = 26 - 38 * snap(t, .62) + 50 * snap(t, 1.2) - 20 * snap(t, 1.75)
    o = put('hero', lambda F: pigeon(F, .5, pitch=-7, head=(turn, -5 - 4 * talk(T0 + t)['open'], 0), lid=.36 + .22 * snap(t, 1.8) + .9 * blink(t, .64, 1.77), leash=True, tail=6, **w, **talk(T0 + t)), x, y, 0, YAW)
    mx, my = x - 1.12 * math.cos(q) - .27, y - 1.12 * math.sin(q); ph = d * 100 / stride(14); p = pose(walk(ph, 14, 7)); p['lean'] = 9
    m = put('man', lambda F: person(F, 'oldman', **p, hands=((37, 10 , 88 + 2.5 * wave(ph, 2)), (12 + 7 * wave(ph, 1), -29, 62)), palm=((0, -.6, -1), None), grip=(.95, .4), head=(4 + 5 * wave(t, .5), 21, 4 * wave(t, .7)), smile=1, brow=.7, gaze=(.15, -.7), lid=.05 + .85 * blink(t, .3, 1.5), st=.27), mx, my, 0, YAW)
    a = w3(o['collar'], x, y, 0, YAW); b = w3(m['hold'][0], mx, my, 0, YAW); leash('string', a, b, 7 + 3 * wave(ph, 2)); put('tail_', lambda F: rope(F, A3(b) * 100, A3(b) * 100 + [2, 3, -17], 0, .75, '#2f6fe0'), 0, 0)
def cam(t):
    u = ease((t - .55) / .65); d = t * V_ - .72; y = .05 + d
    aim((.02 - .10 * u, y + 1.12 + .14 * u, .46 + .10 * u), (.04 + d * .2 - .10 * u, y, .37 + .19 * u), 84 - 27 * u, 1.05 + .15 * u, 6 + 5 * u)
if __name__ == '__main__': W.run(23, draw, cam, place='home')
