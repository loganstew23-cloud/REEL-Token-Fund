"""Dance moves: every function takes the beat number b (float; 0, 1, 2 = on the beat) and returns a pose for cast.Biped."""
from cast import *
def pul(b, k=5.): f = b % 1; return math.exp(-f * k) + (max(0, f - .72) / .28) ** 2        # 1 on the beat, falls fast, swells into the next
def tri(b): return math.cos(b * math.pi)                                                  # +1 / -1 on alternate beats
def snapc(b, p=.35): c = math.cos(b * math.pi); return math.copysign(abs(c) ** p, c)      # same, but held (hits)
def merge(p, **k): q = dict(p); q.update({a: np.asarray(v, float) if not np.isscalar(v) else float(v) for a, v in k.items()}); return q
# ---- moose
def m_sit(b):
    """Slouched on the throne, ankle on knee, cheek on fist, fingers and foot keep the beat, head nods."""
    n = pul(b); return P(hip=(0, .10, -.42), lean=-10, side=-9, cyaw=8, head=(-4, 8 + 13 * n, 14), hr=(-.35, -.52, .12), er=(-.7, -.2, -1), cr=1., hl=(.62, -.44, -.44 + .05 * n), el=(1, .5, -.3), cl=.25 + .5 * n, fr=(-.3, -.62, .0, -16, -14 * (1 - n)), fl=(-.12, -.72, .52 + .03 * n, 62, -10 + 20 * n))
def m_perk(b): return merge(m_sit(b), side=0, cyaw=0, lean=6, head=(0, 2 + 10 * pul(b), 0), hr=(-.62, -.44, -.44), hl=(.62, -.44, -.44), cr=.9, cl=.9, fl=(.3, -.62, 0, 16, 0), fr=(-.3, -.62, 0, -16, 0))
def m_stand(b): n = pul(b); return P(hip=(0, 0, -.06 - .05 * n), lean=-4, head=(0, -6 + 14 * n, 0), hl=(.85, -.15, .32), hr=(-.85, -.15, .32), el=(.6, .4, -1), er=(-.6, .4, -1), cl=.1, cr=.1, fl=(.3, 0, 0, 20, 0), fr=(-.3, 0, 0, -20, 0))
def m_bounce(b):
    n, s = pul(b), tri(b); return P(hip=(.10 * s, 0, -.08 - .10 * n), hroll=7 * s, lean=8 + 6 * n, side=-9 * s, cyaw=16 * s, head=(-10 * s, 14 * n, 7 * s), hl=(.5, -.42, -.12 + .16 * s), hr=(-.5, -.42, -.12 - .16 * s), cl=.9, cr=.9, fl=(.3, 0, .0, 18, 0), fr=(-.3, 0, 0, -18, 0))
def m_run(b):
    """Running man, one knee per beat: the stamping foot slides back while the other knee punches up."""
    def foot(ph):
        ph %= 2
        if ph < 1: return .34 * ph - .22, 0., 0.                      # planted, slides back
        u = ph - 1; return .12 - .34 * u ** .7 if u < 1 else 0, .50 * math.sin(math.pi * u) ** .8, 35 * math.sin(math.pi * u)
    n = pul(b); (y1, z1, p1), (y2, z2, p2) = foot(b), foot(b + 1); a = math.sin(b * math.pi)
    return P(hip=(0, -.03, -.10 - .07 * n + .05 * abs(a)), lean=12, cyaw=-22 * a, hyaw=10 * a, head=(14 * a, -4 + 14 * n, 0), hl=(.42, -.38 - .25 * a, -.2 + .32 * a), hr=(-.42, -.38 + .25 * a, -.2 - .32 * a), cl=1, cr=1, fl=(.2, y1, z1, 8, p1), fr=(-.2, y2, z2, -8, p2))
def m_wave(b):
    """Arm wave: it runs from the right hand through the shoulders to the left hand in 2 beats and back; body rolls under it."""
    q = b % 4; w = (q / 2 if q < 2 else 2 - q / 2) * 2 - 1; g = lambda c: math.exp(-((w - c) / .34) ** 2); n = pul(b)
    return P(hip=(.09 * w, 0, -.12 - .06 * n), hroll=-9 * w, lean=2 + 8 * math.sin(b * math.pi), side=9 * w, cyaw=6 * w, head=(26 * w, 4, 9 * w), hl=(.92, -.16, -.18 + .62 * g(1) - .18 * g(.3)), hr=(-.92, -.16, -.18 + .62 * g(-1) - .18 * g(-.3)), el=(0, .2, 1 - 2.2 * g(.95)), er=(0, .2, 1 - 2.2 * g(-.95)), cl=.05 + .5 * g(.7), cr=.05 + .5 * g(-.7), fl=(.36, 0, 0, 22, 0), fr=(-.36, 0, 0, -22, 0))
def m_floss(b):
    """Floss, two swings a beat: hips one way, both arms the other, one arm in front and one behind."""
    s = snapc(b * 2, .6); fr = math.cos(b * math.pi); return P(hip=(.23 * s, 0, -.10 - .05 * abs(s)), hroll=13 * s, lean=5, side=10 * s, head=(0, 5, -7 * s), hl=(.34 - .66 * s, -.12 - .40 * min(1, max(-1, fr * 3)), -.50), hr=(-.34 - .66 * s, -.12 + .40 * min(1, max(-1, fr * 3)), -.50), el=(.8, .1, .1), er=(-.8, .1, .1), cl=1, cr=1, fl=(.27, 0, 0, 14, 0), fr=(-.27, 0, 0, -14, 0))
T1 = P(hip=(.10, 0, -.12), hroll=8, side=-12, cyaw=-14, head=(26, 4, 0), hl=(.78, -.12, .40), hr=(-.10, -.44, .02), el=(.8, .3, -1), er=(-1, 0, .5), cl=0, cr=0, fl=(.42, 0, 0, 30, 0), fr=(-.24, 0, 0, -10, 0))
def mirror(p):
    q = dict(p); fx = lambda v: v * V(-1, 1, 1); ft = lambda v: v * V(-1, 1, 1, -1, 1); q.update(hl=fx(p['hr']), hr=fx(p['hl']), el=fx(p['er']), er=fx(p['el']), cl=p['cr'], cr=p['cl'], fl=ft(p['fr']), fr=ft(p['fl']), hip=fx(p['hip']), head=p['head'] * V(-1, 1, -1), hyaw=-p['hyaw'], hroll=-p['hroll'], side=-p['side'], cyaw=-p['cyaw']); return q
T2 = P(hip=(0, 0, -.30), lean=10, head=(0, 12, 0), hl=(.30, -.52, .14), hr=(-.30, -.52, -.32), el=(1, -.1, .1), er=(-1, -.1, .1), cl=0, cr=0, fl=(.46, 0, 0, 38, 0), fr=(-.46, 0, 0, -38, 0))
DAB = P(hip=(-.08, 0, -.14), hroll=-6, side=16, cyaw=20, lean=10, head=(42, 22, 0), hl=(.80, -.12, .46), hr=(.22, -.42, .20), el=(0, .4, -1), er=(-.8, -.3, .6), cl=.1, cr=.2, fl=(.40, 0, 0, 25, 0), fr=(-.36, 0, 0, -25, 0))
def m_hits(b): b %= 4; p = seq(b, [(0, T1), (1, mirror(T1)), (2, T2), (3, DAB), (4, T1)], .42); return merge(p, hip=p['hip'] - V(0, 0, .06 * pul(b, 8)))
def m_spin(b): """One turn on one heel in 2 beats."""; u = smooth(b / 2); p = m_bounce(0); return merge(p, spin=(-360 * u, 0, 0), hip=(0, 0, -.04), hl=(.26, -.44, -.02), hr=(-.26, -.44, -.08), fl=(.12, 0, 0, 5, 0), fr=(-.12, -.10 * math.sin(math.pi * u), .28 * math.sin(math.pi * u), -5, 20 * math.sin(math.pi * u)))
def m_headspin(b, turn=1.):
    """Upside down on the antlers, one turn per beat, legs open and close like scissors. Root z puts the antlers on the floor."""
    k = b * math.pi; o = .5 + .5 * math.cos(k); return P(root=(0, 0, HS), spin=(360 * turn * b, 180, 0), lean=0, head=(0, -26, 0), hl=(.82, -.1, -.05), hr=(-.82, -.1, -.05), el=(0, .3, 1), er=(0, .3, 1), cl=.1, cr=.1, fl=(.22 + .55 * o, .32 * math.sin(k), .10 + .32 * o, 20, 40), fr=(-.22 - .55 * o, -.32 * math.sin(k), .10 + .32 * o, -20, 40))
HS = .62
def m_freeze(b): return merge(m_stand(b), hip=(-.10, 0, -.10), hroll=-7, side=8, lean=-6, cyaw=14, head=(-8, 2 + 6 * pul(b), 8), hl=(.20, -.44, -.18), hr=(-.16, -.50, -.10), el=(1, -.3, -.4), er=(-1, -.3, -.2), cl=.6, cr=.6, fl=(.42, -.1, 0, 32, 0), fr=(-.26, 0, 0, -12, 0))
# ---- cool fish: arms stay crossed
X_ = dict(hl=(-.20, -.47, -.27), hr=(.20, -.42, -.13), el=(1, -.5, -.55), er=(-1, -.5, -.55), cl=.75, cr=.75)
def f_rock(b): n, s = pul(b), tri(b); return P(**X_, hip=(.09 * s, 0, -.05 - .10 * n), hroll=9 * s, lean=2 - 5 * n, side=-10 * s, cyaw=20 * s, head=(-16 * s, 10 * n, 8 * s), fl=(.2, 0, .0, 22, 0), fr=(-.2, 0, 0, -22, 0))
def f_kick(b):
    """Squat kicks (cossack): deep squat, one leg shoots out on every beat."""
    f = b % 1; k = (max(0, math.cos(f * math.tau)) ** .7); l = int(math.floor(b + .5)) % 2 == 0; h = .10 * math.sin(math.pi * ((b + .5) % 1)); out = lambda s: (s * (.13 + .06 * k), -.08 - .50 * k, .02 + h + .17 * k, s * 10, -42 * k); st = lambda s: (s * .15, -.02, 0, s * 24, 0)
    return P(**X_, hip=(0, .06, -.34 + .10 * k), lean=4 - 12 * k, cyaw=(9 if l else -9) * k, head=(0, 8 - 10 * k, 0), fl=out(1) if l else st(1), fr=st(-1) if l else out(-1))
def f_shuf(b):
    """Side shuffle: heel-toe swivel, two steps a beat, whole line glides left and right in 4 beats."""
    s = math.sin(b * math.pi / 2); t = snapc(b * 2, .5); n = pul(b * 2, 4); return P(**X_, root=(.38 * s, 0, 0), hip=(0, 0, -.08 - .05 * n), hroll=6 * t, side=-14 * math.cos(b * math.pi / 2), cyaw=14 * t, head=(24 * math.cos(b * math.pi / 2), 6 * n, 0), fl=(.17 + .05 * t, 0, .05 * (1 - abs(t)), 26 * t, 0), fr=(-.17 + .05 * t, 0, .05 * (1 - abs(t)), 26 * t, 0))
def f_low(b): """Gangster lean: slow deep lean to one side, hit and hold for 2 beats, small nods."""; s = snapc(b / 2, .3); n = pul(b); return P(**X_, hip=(-.10 * s, 0, -.12 - .05 * n), hroll=-8 * s, side=20 * s, lean=-6, cyaw=10 * s, head=(-14 * s, 12 * n, -10 * s), fl=(.26, 0, 0, 28, 0), fr=(-.26, 0, 0, -28, 0))
def blend(b, a, f, g, d=.5): t = smooth((b - a) / d + .5); return f if t == 0 else g if t == 1 else mix(f, g, t)
def chainm(b, segs):
    """segs [(start beat, move, local?)]: plays each move, melts into the next over half a beat round its start."""
    i = max([k for k, s in enumerate(segs) if b >= s[0] - .25] or [0]); ev = lambda s: s[1](b - s[0] if len(s) > 2 and s[2] else b); p = ev(segs[i]); return p if i == 0 else blend(b, segs[i][0], ev(segs[i - 1]), p)
