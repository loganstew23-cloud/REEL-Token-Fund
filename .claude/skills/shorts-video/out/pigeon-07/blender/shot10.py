"""10: I slept through the whole shit (T0 17.67, 1.75 s). Hero asleep in the cookie plate on the meeting table; the snore bubble grows, everybody follows it with the eyes, on 'shit' (1.21) it pops, all flinch, he sleeps on"""
from kit_r2 import *
T0 = 17.67; X, Y, Z, YAW = -.13, 1.42, .74, -62; POP = 1.21
def size(t):
    if t < POP: return .030 + .030 * ease(t / .42) - .026 * ease((t - .46) / .22) + .066 * ease((t - .70) / .50)
    return .010 + .030 * ease((t - POP - .22) / .35)
def draw(t):
    m = talk(T0 + t)['open']; meetroom(4.4, 2.2); put('table', lambda F: longtable(F, 210, 150), 0, Y + .55, 0, 0); jump = snap(t, POP, .06) * (1 - ease((t - POP - .25) / .3)); r = size(t); w = r / .10; out = []
    def h(F): o = sleeper(F, t, m=.75 * m, lid=.97 - .25 * jump, dy=2.5 * jump); out.append(ap(o['head'], (1.55, .20, .10)))
    put('hero', h, X, Y, Z, YAW); n = world_(out[0], X, Y, Z, YAW); a = math.radians(YAW + 24); c = (n[0] + .92 * r * math.cos(a), n[1] + .92 * r * math.sin(a), n[2] + .30 * r)
    if t < POP or t > POP + .24: bubble(c, r)
    if POP <= t < POP + .5:
        def burst(F):
            q = np.random.RandomState(5); u = t - POP
            for i in range(26): d = unit(q.normal(0, 1, 3)); v = q.uniform(45, 150); k = q.uniform(.35, .95) * (1 - .8 * ease(u / .5)); p = d * (9 + v * u) + [0, 0, -320 * u * u]; F.blob(p, (k, k, k), '#cfeaff', 1, .02, mat='wet')
        put('burst', burst, c[0] + .0, c[1], c[2] + .03)
    for i, (who, x, y, a, g) in enumerate((('tourist', -.42, 2.62, -78, 1), ('auntie', .30, 2.66, -100, -1), ('hr', .92, 2.3, -150, -1), ('teen', -1.0, 2.2, -30, 1))):
        n_ = 0 if t > POP else max(0, wave(t, 1.9)); sitter(t, who, x, y, a, .3, .3 * i, name='s%d' % i, lean=15 - 12 * jump, hands=((38, 13, 78 + 9 * jump), (38, -13, 78 + 9 * jump)), head=(g * 10, 14 + 5 * n_ - 14 * jump, g * (4 + 4 * w)), gaze=(0, -.5), lid=.04 + .9 * blink(t, .3 + .13 * i), brow=.9 * w, smile=.2); put('ch%d' % i, lambda F: swivel(F, 0, CLOTH[i]), x, y, -.02, a)
    put('cal', lambda F: (calendar(F, 0), [ring(F, (3.6, 0, 0), q, 1.5, '#e0342e', 'x', n=26) for q in (24, 12)]), .0, 4.34, 1.66, -90, k=.0135); put('mg', lambda F: (mug(F, (-36, 34, 0), 30, CLOTH[0]), mug(F, (44, 40, 0), 200, CLOTH[3])), 0, Y, Z)
def cam(t): k = t / 1.75; aim((.22 - .10 * k, .10 + .08 * k, 1.12), (.03, 1.45, .905), 62 + 4 * k, 1.25, 7)
if __name__ == '__main__': import world as W; W.run(10, draw, cam)
