"""27: And every morning (.1-.85) our human (1.0-1.5) walk us back (1.5-2.1) to the dog park (2.1-2.95). Three in step; the pigeon walks out of his collar and stops where shot 01 starts; the dog tows the man off"""
from kit_r6 import *
T0 = 61.92; END = 3.54; SL = 2.06                                           # SL = he slips the collar
PX, PY, PYAW = .14, 1.28, -28; VP = .80
def crowd(t):
    """the park of shot 01 as it was just before its first frame; the bench waits for the old man"""
    b = t - END; put('bench0', bench, 1.62, 6.3, 0, -112); boss_stroller(b, -3.0, 9.4, 0, .55); sniffers(b, .62, 5.2, 185)
    put('bull', lambda F: dog(F, 'bulldog', dogpose('bulldog', 'sit'), wag=wave(b, 2), open=.35 + .1 * wave(b, 2.6), head=(20 * wave(b, .3), 0, 0), collar='#2f6fe0', st=.4), -1.62, 5.9, 0, -50)
    put('lady', lambda F: (person(F, 'lady', twist=10 * wave(b, .5), hands=((34, 26, 138 + 8 * wave(b, .5)), None), palm=((0, 0, 1), None), grip=(.5, .4), head=(0, 4, 0), smile=.6, st=.45), ball(F, (36, 26, 146 + 8 * wave(b, .5)))), 1.0, 9.0, 0, 215)
    put('spotty', lambda F: dog(F, 'spotty', dogpose('spotty', 'bow'), wag=wave(b, 3), open=.5, head=(0, -14, 0), st=.45), .12, 8.3, 0, 20)
    put('shiba', lambda F: (dog(F, 'shiba', dogpose('shiba', 'squat'), head=(-30, -6, 0), st=.45)), 2.45, 9.6, 0, 180)
    put('poopman', lambda F: (person(F, 'poopman', lean=16, hands=((26, 20, 92), None), palm=((0, 0, -1), None), head=(0, 14, 0), smile=.7, st=.45), bag(F, (28, 20, 86), 0)), 3.35, 9.8, 0, 185)
def path(s, x0, y0, turn_at, r, a1):
    """walk towards the camera (yaw -90), after turn_at metres a bend of radius r to yaw a1 (negative = to the picture's left)"""
    if s < turn_at: return x0, y0 - s, -90
    a = math.degrees((s - turn_at) / r); m = abs(a1 + 90); e = max(0, s - turn_at - r * math.radians(m)); a = min(a, m); q = math.radians(a); return x0 - r * (1 - math.cos(q)) - e * math.sin(math.radians(m)), y0 - turn_at - r * math.sin(q) - e * math.cos(math.radians(m)), -90 - a
def draw(t):
    crowd(t)
    # ---- the man and the dog: 0.8 m/s, then the dog has seen something
    s = .80 * t + .75 * max(0, t - 2.15) ** 1.6; pull = ease((t - 2.2) / .3)
    mx, my, ma = path(s, -.12, 4.55, 1.72, .55, -178); ph = s * 100 / stride(22) + .15; p = pose(walk(ph, 22)); p['lean'] = 3 + 10 * pull
    slip = ease((t - SL) / .22); drop = clamp((t - SL) / .46)
    rh = (27 + 2 * wave(ph, 1), 27, 80); lh = (30 + 14 * pull, -27, 82 + 4 * pull)      # his left hand (+y) = picture right = pigeon
    m = put('man', lambda F: person(F, 'oldman', **p, hands=(rh, lh), palm=((0, -.5, -1), (0, .5, -1)), grip=(.95, .95), head=(12 * wave(t, .45) * (1 - pull) - 10 * pull, 9 + 3 * wave(ph, 2), 0), smile=.9, lid=.1 + .85 * blink(t, .7, 2.0), st=.27), mx, my, 0, ma)
    sd = s + .36; dx, dy, da = path(sd, -.58, 4.55, 1.78, .5, -178); dph = sd * 100 / dstride('fluffy', False, .8)
    d = put('fluffy', lambda F: dog(F, 'fluffy', dogpose('fluffy', 'walk', dph, .8), wag=wave(t, 3), open=.75 + .15 * wave(t, 2.4), sway=2.5 * wave(t, 1.7), head=(8 * wave(t, .8), 0, 4 * wave(t, 1.2)), ear=.2 + .3 * wave(dph, 2), st=.3), dx, dy, 0, da)
    H1 = w3(m['hold'][1], mx, my, 0, ma); H0 = w3(m['hold'][0], mx, my, 0, ma); leash('rope_d', w3(d['collar'] + A3((-12, 0, 6)), dx, dy, 0, da), H1, 10 - 9 * pull)
    # ---- the pigeon: same step, then out of the collar and on to his mark
    te = 2.86; y1 = 3.42; v1 = .80; tt = min(t, te); L_ = y1 - PY; tb = 2.1; rest = L_ - v1 * tb; u = clamp((tt - tb) / (te - tb)); g = v1 * min(tt, tb) + v1 * (te - tb) * (u - u ** 2 / 2) * (rest / (v1 * (te - tb) / 2))
    y = y1 - g; x = PX + .04 * (1 - g / L_); k = 1 - ease((t - te + .12) / .16); w = pwalk(g * 100 / pstride(15), 15, k); yaw = -90 + 62 * ease((t - 2.5) / .4) * 1.0; tk = talk(T0 + t)['open']
    o1 = 2 - 4 * talk(0)['open']; tz = snap(t, 3.12)
    turn = (4 - 34 * snap(t, .35) + 62 * snap(t, 1.0) - 34 * snap(t, 1.6)) * (1 - tz) - 58 * tz + (20 * snap(t, 2.62) * (1 - tz)); b = 1 - tz
    lid = .36 + .16 * snap(t, 1.05) * (1 - snap(t, 1.6)) + .9 * blink(t, .37, 1.62, 3.12); fin = clamp((t - 3.12) / .12)
    h = put('hero', lambda F: pigeon(F, .5, pitch=-3 - 3 * b, head=(turn, (2 - 4 * tk) if t < END - .02 else o1, 0), lid=lid, gaze=(.1, 0), leash=t < SL, **w, open=tk if t < END - .02 else talk(0)['open']), x, y, 0, yaw)
    c = w3(h['collar'], x, y, 0, yaw)
    if t < SL: draw.c = c; leash('rope_p', c, H0, 12)
    else:                                                                    # the collar swings back under his hand: the EMPTY leash of shot 01
        yh = y1 - v1 * SL; c0 = A3((PX + .04 * (1 - v1 * SL / L_), yh + .06, .40)); up = A3((0, 0, .30 * math.sin(math.pi * min(1, drop * 1.25)))); e = H0 + [.05 * wave(t, 1.6) * drop, 0, -.62]; q = c0 + (e - c0) * ease(drop) + up
        leash('rope_p', H0, q + [0, 0, .06], 5 * (1 - drop) + 1); put('loop', lambda F: (ring(F, (0, 0, 0), 7.2, 1.3, '#e0342e', 'x', Rz(70 * wave(t, .7)) @ Ry(80 * (1 - drop)))), *q)
def cam(t):
    u = ease((t - 1.75) / 1.25); k = 1 - u
    aim((0, -.42 - .10 * k, .60 + .12 * k), (.075 - .24 * k, 1.28 + 1.9 * k, .405 + .37 * k), 74 + 14 * (1 - ease(t / 2.1)), 1.72 + 1.7 * (1 - ease((t - .2) / 2.5)), 7)
if __name__ == '__main__': W.run(27, draw, cam)
