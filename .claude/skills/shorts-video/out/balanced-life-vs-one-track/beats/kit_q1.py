"""Extras for beats 1-2 (agent q1). Poses measured against the big PLAIN heads (rh = 59 at h 560) so hands, phones and
dumbbells never cut through a head. Import after sets: `import kit_q1 as K`."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
S, M = Z.S, Z.M

# ------------------------------------------------------------------------------------------------ measured upper bodies
PHONE_UP = dict(sb=16, eb=85, sa=10, ea=91, head=36, lean=14)          # phone held under the chin, head bowed to it
PHONE_UP2 = dict(PHONE_UP, eb=77, ea=95)                               # thumb scroll (tiny wrist change)
TYPE = dict(sb=28, eb=76, sa=22, ea=80, head=20, lean=12)              # seated: both hands on the laptop keys (desk x+0..40)
TYPE2 = dict(TYPE, eb=68, ea=86)                                       # alternate key press
RUB = dict(sa=-136, ea=184, sb=24, eb=70, head=30, lean=8)            # back hand on the back of the neck, elbow up behind
RUB2 = dict(RUB, sa=-130, ea=194)                                      # rub stroke (ea > 180 so the hand travels past the shoulder)
STRETCH_V = dict(sb=132, eb=8, sa=-132, ea=-8, head=-8, lean=0)        # calm morning stretch: wide V, hands clear of the head
LEGS_A = {k: S.POSES['walk_a'][k] for k in ('hl', 'kl', 'hr', 'kr')}
LEGS_B = {k: S.POSES['walk_b'][k] for k in ('hl', 'kl', 'hr', 'kr')}

def sit(**kw): return ('sit', kw)
def stand(**kw): return ('stand', kw)

def walk_upper(fig, t0, t1, x1, upper, step=0.32, sway=0.0):
    """Walk with only the legs cycling; the upper body keeps `upper` (no arm swing: hands busy with a phone etc.)."""
    x0 = fig.T['x'].at(t0); d = 1 if x1 >= x0 else -1
    fig.key(t0, x=x0, dir=d, e='linear'); fig.key(t1, x=x1, e='linear')
    n = max(2, int((t1 - t0) / step))
    for i in range(n + 1):
        legs = LEGS_A if i % 2 == 0 else LEGS_B
        fig.T['pose'].set(t0 + (t1 - t0) * i / n, dict(S.POSES['stand'], **upper, **legs), 'inout')
    return fig

def alternate(fig, t0, t1, pa, pb, period, base='sit'):
    """Small repeated action (typing, scrolling, rubbing): pose pa / pb every `period` from t0 to t1 (ends on pa)."""
    n = max(1, int(round((t1 - t0) / period)))
    for i in range(n + 1):
        fig.T['pose'].set(t0 + (t1 - t0) * i / n, dict(S.POSES[base], **(pa if i % 2 == 0 else pb)), 'inout')
    return fig

def held(fig, draw, which='b', dx=0.0, dy=0.0, t0=-1e9, t1=1e9, z=5, rest=None):
    """Fn that draws `draw(c, x, y, t)` at the figure's hand between t0 and t1. rest=(x, y): where it stays after t1
    (set down); before t0 it is not drawn."""
    def f(c, t):
        if t < t0: return
        if t <= t1:
            hx, hy = fig.hand(t, which); draw(c, hx + dx * fig.T['dir'].at(t), hy + dy, t)
        elif rest is not None: draw(c, rest[0], rest[1], t)
    return S.Fn(f, z)

def one_drop(fig, t0, dur=0.6, z=6):
    """A single sweat drop that slides down beside the front of the head between t0 and t0+dur."""
    def f(c, t):
        if not (t0 <= t <= t0 + dur): return
        hx, hy = fig.world(t, fig.joints(t)['head']); d = fig.T['dir'].at(t)
        x, y = hx + d * 76, hy - 34; c.save(); c.translate(x, y); c.scale(1.5, 1.5)      # 1.5x: reads at phone size
        M.sweat(c, 0, 0, a=1.0, t=(t - t0) / dur / 1.6 * 0.999); c.restore()
    return S.Fn(f, z)
