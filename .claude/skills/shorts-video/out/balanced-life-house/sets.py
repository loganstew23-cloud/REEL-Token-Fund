"""Sets + cast for 'Balanced Life vs One Track: THE HOUSE' (MOTIVATION #2 v2, stick2d). Silent. User 2026-12-16:
"show a house for both sides and the rooms inside, show the balanced person doing things all around the house, where the
guy on the right never leaves his room, with his family knocking on his door and getting no response".
LEFT house: the BALANCED person moves through every room; doors open; every room warm and lit.
RIGHT house: the ONE-TRACK person never leaves the upstairs OFFICE (door shut, cold screen light); the rest of his house
goes darker; his family knocks and waits outside his door.
Uses ../../stick2d/house.py (cutaway house, stage-local coords: floor 1500, adult h 560, rooms split at local x 450).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'stick2d'))
import stick2d as S
import motiv as M
import house as HS
from motiv import _ol, _rr
import skia

BEAT = 0.625
DUR = 6 * BEAT                    # 3.75 s x 8 = 30 s

# cast (stage-local sizes; drawn at 0.6 in the house). Adults 470: rooms are 806 local units tall, so people leave headroom.
def balanced(x=300, **kw): return S.Fig(x, h=470, name='balanced', **kw)
def grinder(x=600, **kw):  return S.Fig(x, h=470, name='grinder', **kw)
def partner(x=300, **kw):  return S.Fig(x, h=440, name='partner', **kw)
def kid(x=380, **kw):      return S.Fig(x, h=290, name='kid', **kw)
def friend(x=700, h=450, **kw): return S.Fig(x, h=h, name='friend', **kw)

# furniture (stage-local), the same in both houses
def furnish(H, cups=0, laptop_glow=None):
    """Bedroom bed, office desk + chair + laptop (screen faces left), kitchen table + 2 chairs, living couch.
    Returns dict of the props agents key most: laptop, cups."""
    up, dn = H.up, H.down
    up.add(S.Prop(M.bed, x=215, w=320), z=-6)
    up.add(S.Prop(M.desk, x=725, w=270), z=-6)
    up.add(S.Prop(M.chair, x=585, back=-1), z=-7)
    glow = (1.0 if H.side == 'R' else 0.45) if laptop_glow is None else laptop_glow
    lp = up.add(S.Prop(M.laptop, x=760, open_=1.0, glow=glow), z=-5)
    cp = up.add(S.Prop(M.coffee_cups, x=630, n=cups), z=-5)          # cups run right from x 630 (2nd at 664)
    dn.add(S.Prop(M.table, x=345, w=190), z=-6)
    dn.add(S.Prop(M.chair, x=270, back=-1), z=-7); dn.add(S.Prop(M.chair, x=425, back=1), z=-7)
    dn.add(S.Prop(HS.couch, x=625, w=280), z=-6)
    return dict(laptop=lp, cups=cp)

def house(P, side, sky=M.SKY_DAY, sun=0.0, moon=0.0, hour=8.0, light=None, cups=0):
    H = HS.build(P, side, sky=sky, sun=sun, moon=moon, hour=hour, light=light)
    H.props = furnish(H, cups=cups)
    return H

# right-house darkness per beat: how lit each non-office room is (the office stays lit by his screen)
def dim(beat):
    return max(0.15, 0.85 - 0.1 * (beat - 1))
