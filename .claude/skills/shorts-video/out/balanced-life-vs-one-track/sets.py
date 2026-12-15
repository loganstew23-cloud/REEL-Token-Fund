"""Shared sets + cast for 'Balanced Life vs One Track' (MOTIVATION style #2, stick2d). No music, no voice.
LEFT  = the BALANCED person: makes time for health, family, friends AND work. Warm light that grows.
RIGHT = the ONE-TRACK person: only work. Cold laptop light; the room gets darker; everything else drains.
Panel space: 540 x 1920, floor y = S.FLOOR (1500). One camera framing for every beat (CAM): no zoom jumps between beats.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'stick2d'))
import stick2d as S
import motiv as M
from motiv import _ol, _rr
import skia

BEAT = 0.625                     # internal rhythm (no music): key the main hits on multiples of BEAT
DUR = 6 * BEAT                   # 3.75 s per beat, 8 beats = 30 s
ZOOM = 0.9
CAM = dict(zoom=ZOOM, cx=270, cy=S.FLOOR - 564 / ZOOM)   # floor line at screen y ~1714, visible world x -30..570
CAM_PUSH = dict(zoom=0.93, cx=270, cy=S.FLOOR - 564 / 0.93)   # the only allowed camera move: a slow push to this over a beat

# ------------------------------------------------------------------------------------------------ cast (no faces, no clothes)
def balanced(x=150, **kw): return S.Fig(x, h=560, name='balanced', **kw)
def grinder(x=150, **kw):  return S.Fig(x, h=560, name='grinder', **kw)
def partner(x=300, **kw):  return S.Fig(x, h=515, name='partner', **kw)
def kid(x=380, **kw):      return S.Fig(x, h=330, name='kid', **kw)
def friend(x=400, h=520, **kw): return S.Fig(x, h=h, name='friend', **kw)

# ------------------------------------------------------------------------------------------------ rooms
ROOM_WARM = dict(wall='#1d1e21', floor='#25262a', trim='#3a3c42')
ROOM = dict(wall='#1c1d20', floor='#232428', trim='#34363c')
ROOM_DIM = dict(wall='#151619', floor='#1a1b1e', trim='#26282c')
ROOM_DARK = dict(wall='#0e0f11', floor='#121315', trim='#1c1d20')

def home(P, side, sky=M.SKY_DAY, sun=0.0, moon=0.0, hour=8.0, light=1.0, room=None, window_x=120, clock=True):
    """Base room for one panel. side 'L' (warm lamp + warm floor light) or 'R' (cold). light 0..2 scales the lamp.
    The window shows the time of day (sky colour, sun rising 0..1, moon 0..1); the clock shows the hour."""
    P.bg(0, room or (ROOM_WARM if side == 'L' else ROOM)); P.camera(0, **CAM)
    P.add(S.Prop(M.window, x=window_x, y=470, sky=sky, sun=sun, moon=moon), z=-10)
    if clock: P.add(S.Prop(M.clock, x=440, y=560, hour=hour, s=0.9), z=-10)
    col = M.WARM if side == 'L' else M.COLD
    P.add(S.Prop(M.lamp, x=290, y=430, on=min(1.0, light), color=col, r=430 + 160 * max(0, light - 1)), z=-9)
    P.add(S.Prop(M.floor_glow, x=290, on=light * (1.0 if side == 'L' else 0.6), color=col), z=-9)

def workdesk(P, x=330, glow=1.0, cups=0, open_=1.0, chair_x=None):
    """Desk + laptop (screen faces left) + chair on the desk's left. Returns the laptop Prop (key open_/glow)."""
    P.add(S.Prop(M.desk, x=x, w=280), z=-6)
    if chair_x is not False: P.add(S.Prop(M.chair, x=chair_x or x - 150, back=-1), z=-7)
    lp = P.add(S.Prop(M.laptop, x=x + 40, open_=open_, glow=glow), z=-5)
    if cups: P.add(S.Prop(M.coffee_cups, x=x + 110 - 34 * (cups - 1), n=cups), z=-5)
    return lp

def find(P, fn):
    for it in P.items:
        if isinstance(it, S.Prop) and it.fn is fn: return it
