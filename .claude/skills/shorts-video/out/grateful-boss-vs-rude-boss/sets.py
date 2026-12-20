"""Shared sets + cast for 'Grateful Boss vs Rude Boss' (stick2d). MINIMAL look (user 2026-12-15): super dark grey rooms,
plain light stick figures with solid heads, NO faces, NO clothes/hats/hair, very few props. Feeling comes from body
language, light and colour: the LEFT shop slowly fills with warm light, the RIGHT shop goes cold, then dark.
Panel space: 540 x 1920, floor y = S.FLOOR (1500). Every beat builds its panels with these so both shops match.

LEFT  = the GRATEFUL owner's coffee shop (warm amber glow, red hearts).
RIGHT = the RUDE RICH owner's coffee shop (cold blue-grey light, gold coins).
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'stick2d'))
import stick2d as S
import skia

S.PLAIN = True                 # solid light heads, no faces, no accessories
BEAT = 0.6275                  # music beat (s); every beat file is 6 beats long
DUR = 6 * BEAT                 # 3.765 s
CAM = dict(zoom=1.2, cx=270, cy=1030)       # default framing: visible x 45..495, world y 122..1680 (floor near the bottom)

# ------------------------------------------------------------------------------------------------ cast (size = role)
def good_owner(x=150, **kw): return S.Fig(x, h=560, name='good', **kw)     # owners are the tallest figure in a panel
def rude_owner(x=150, **kw): return S.Fig(x, h=560, name='rude', **kw)
def staff(x=400, **kw):      return S.Fig(x, h=480, name='staff', **kw)
def customer(x=450, **kw):   return S.Fig(x, h=450, name='cust', **kw)

from motiv import *          # generic MOTIVATION props (moved to stick2d/motiv.py 2026-12-15)
from motiv import _ol, _rr

# ------------------------------------------------------------------------------------------------ the two shops
def good_shop(P, day=None, warmth=1.0, cam=True):
    """Left shop. warmth 0..2 scales the warm lamp (1 = normal, later beats use up to 2 = glowing, fuller room)."""
    P.bg(0, ROOM)
    if cam: P.camera(0, **CAM)
    if day is not None: P.add(S.Prop(cal, x=430, y=760, num=day, s=0.75), z=-9)
    P.add(S.Prop(lamp, x=230, y=560, on=min(1.0, warmth), color=WARM, r=430 + 160 * max(0, warmth - 1)), z=-9)
    P.add(S.Prop(floor_glow, x=230, on=warmth, color=WARM), z=-9)
    P.add(S.Prop(counter, x=430, y=1160, w=240), z=-6)
    P.add(S.Prop(register, x=470, y=1160), z=-5)

def rude_shop(P, day=None, chill=1.0, coins_n=8, cam=True):
    """Right shop. chill 1 = cold light, 0 = lights out. coins_n = height of his gold coin stack on the counter (0 hides it)."""
    P.bg(0, ROOM if chill > 0.3 else ROOM_DARK)
    if cam: P.camera(0, **CAM)
    if day is not None: P.add(S.Prop(cal, x=430, y=760, num=day, s=0.75), z=-9)
    P.add(S.Prop(lamp, x=230, y=560, on=chill, color=COLD), z=-9)
    P.add(S.Prop(floor_glow, x=230, on=chill * 0.8, color=COLD), z=-9)
    P.add(S.Prop(counter, x=430, y=1160, w=240), z=-6)
    P.add(S.Prop(register, x=470, y=1160), z=-5)
    if coins_n > 0: P.add(S.Prop(coins, x=375, y=1160, n=coins_n, s=0.9), z=-5)

def find(P, fn):
    """(helper) the first Prop in panel P drawn by fn, e.g. find(P, lamp).key(t, on=0)."""
    for it in P.items:
        if isinstance(it, S.Prop) and it.fn is fn: return it
