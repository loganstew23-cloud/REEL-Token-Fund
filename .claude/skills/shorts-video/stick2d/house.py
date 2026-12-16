"""MOTIVATION house cutaway kit (2026-12-16): a two-storey dollhouse cross-section that fills one 540-wide panel.
4 rooms: upstairs BEDROOM (left) + OFFICE (right), downstairs KITCHEN (left, with stairs) + LIVING ROOM (right, front door).

Each floor is a Stage: a mini set in the STANDARD stick2d coordinates (floor y = S.FLOOR = 1500, adult h = 560, all
motiv props work unchanged), drawn scaled by K = 0.6 into the house. Stage-local x 0..900 spans the house width; the
interior wall/door sits at local x 450 (left room 0..450, right room 450..900). Figures walk between the two rooms of a
floor through the doorway; changing floors happens on a cut.

    H = house.build(P, side='L')            # P = a Panel; sets the camera too
    H.up.add(fig)  /  H.down.add(prop)        # add to a floor (stage-local coords)
    H.light('office', t, 1.0, color=M.COLD)   # room light 0 (dark) .. 1 (lit); keyed
    H.door.key(t, open_=1.0, knock=1.0)       # the upstairs interior door (bedroom <-> office)
"""
import math
import skia
import stick2d as S
import motiv as M
from motiv import _ol, _rr

K = 0.6                          # stage scale
FH = 500                         # storey height (world)
GROUND, UPFLOOR, CEIL = S.FLOOR, S.FLOOR - FH, S.FLOOR - 2 * FH      # 1500, 1000, 500
APEX = CEIL - 165
XL, XR, XM = 12, 528, 270        # outer walls + interior wall (world x)
LOCAL_CEIL = S.FLOOR - (FH - 16) / K                                  # stage-local ceiling y (~693)
CAM = dict(zoom=0.9, cx=270, cy=GROUND - 610 / 0.9)                   # ground line at screen y 1760, whole house in view with margins
OUTSIDE = dict(wall='#121316', floor='#17181b', trim='#2a2c31')
ROOM_BACK = '#1f2024'
SLAB = '#2c2e33'
ROOMS = dict(bedroom=('up', 0, 450), office=('up', 450, 900), kitchen=('down', 0, 450), living=('down', 450, 900))

# ------------------------------------------------------------------------------------------------ stage-local props
def idoor(c, x=450, open_=0.0, knock=0.0, side=-1, a=1.0, t=0, **_):
    """Interior door in the wall at local x (frame 150 x 540). open_ 0..1; knock 0..1 draws knock rings on `side` (-1 = left)."""
    w, h, y = 150, 540, S.FLOOR
    _rr(c, x - w / 2, y - h, w, h, 6, a, '#141518')                                   # doorway (dark)
    ww = w * (1 - 0.88 * open_)
    _rr(c, x - w / 2, y - h, ww, h, 6, a)                                              # door leaf
    c.drawCircle(x - w / 2 + ww - 22, y - h * 0.48, 8, S._fill(M.LINE, a))
    if knock > 0.01:
        ph = (t * 3.2) % 1.0                                                           # 3 knocks a second
        kx, ky = x + side * (w / 2 + 6), y - h * 0.62
        for i in range(2):
            r = 18 + 26 * ((ph + i * 0.5) % 1.0); al = a * knock * (1 - ((ph + i * 0.5) % 1.0))
            c.drawArc(skia.Rect.MakeXYWH(kx - r, ky - r, 2 * r, 2 * r), 90 + side * 90 - 50, 100, False, _ol(5, al, S.INK))

def front_door(c, x=830, open_=0.0, light=0.0, a=1.0, **_):
    """Front door on the living room back wall (local x centre). light = warm/cold light spilling in when open."""
    w, h, y = 130, 480, S.FLOOR
    _rr(c, x - w / 2, y - h, w, h, 6, a, '#0e0f11')
    if light > 0.01 and open_ > 0.05: c.drawRect(skia.Rect.MakeXYWH(x - w / 2 + 6, y - h + 6, (w - 12) * open_, h - 12), S._fill('#3a3326', light * a))
    ww = w * (1 - 0.88 * open_); _rr(c, x - w / 2, y - h, ww, h, 6, a)
    c.drawCircle(x - w / 2 + ww - 20, y - h * 0.48, 8, S._fill(M.LINE, a))

def couch(c, x=640, w=300, a=1.0, **_):                       # side-on couch: seat top at FLOOR-120, back on the right
    _rr(c, x - w / 2, S.FLOOR - 120, w, 90, 16, a)
    _rr(c, x + w / 2 - 40, S.FLOOR - 250, 40, 220, 14, a)
    _rr(c, x - w / 2 - 6, S.FLOOR - 165, 34, 135, 12, a)
    for lx in (x - w / 2 + 20, x + w / 2 - 20): c.drawLine(lx, S.FLOOR - 30, lx, S.FLOOR, _ol(8, a))
COUCH_TOP = S.FLOOR - 120

def stairs(c, x0=28, x1=175, n=8, a=1.0, **_):                # stairs up the kitchen's left side to the upper floor
    top = LOCAL_CEIL + 10; pa = skia.Path(); pa.moveTo(x1, S.FLOOR)
    for i in range(n):
        xa = x1 - (x1 - x0) * i / n; xb = x1 - (x1 - x0) * (i + 1) / n
        ya = S.FLOOR - (S.FLOOR - top) * (i + 1) / n
        pa.lineTo(xa, ya); pa.lineTo(xb, ya)
    c.drawPath(pa, _ol(6, a)); c.drawLine(x1 + 20, S.FLOOR, x0 + 20, top, _ol(5, a * 0.6))

def kid_drawing(c, x, y, a=1.0, **_):                         # a child's drawing (paper with a little red heart)
    _rr(c, x - 34, y - 44, 68, 88, 4, a, '#e9ebef', M.LINE, 3); S._heart(c, x, y, 0.5, a, M.RED)

# ------------------------------------------------------------------------------------------------ stage (one floor)
class Stage:
    """A floor of the house: draws its items in stage-local coords, scaled by K, clipped to the floor, then room shades."""
    def __init__(self, floor_world, z=0):
        self.floor, self.z, self.items = floor_world, z, []
        self.shade = {}                                                               # room -> (x0, x1, Track light, Track colour)
    def add(self, obj, z=None):
        if z is not None: obj.z = z
        self.items.append(obj); return obj
    def draw(self, c, t):
        c.save(); c.clipRect(skia.Rect.MakeXYWH(XL + 7, self.floor - FH + 16, XR - XL - 14, FH - 16))
        c.translate(0, self.floor - S.FLOOR * K); c.scale(K, K)
        for it in sorted(self.items, key=lambda o: o.z): it.draw(c, t)
        for name, (x0, x1, tl, tc) in self.shade.items():                            # darkness over unlit rooms
            v = tl.at(t); al = 0.62 * (1 - max(0.0, min(1.0, v)))
            if al > 0.01: c.drawRect(skia.Rect.MakeXYWH(x0, LOCAL_CEIL - 40, x1 - x0, S.FLOOR - LOCAL_CEIL + 60), S._fill('#050506', al))
        c.restore()

class House:
    def __init__(self, P, side):
        self.P, self.side = P, side
        self.up, self.down = Stage(UPFLOOR), Stage(GROUND)
        self.lamps, self.windows = {}, {}
    def stage(self, room): return self.up if ROOMS[room][0] == 'up' else self.down
    def light(self, room, t, v, color=None, e='inout'):
        """Room light 0..1 at time t (lamp + darkness overlay). color: M.WARM or M.COLD (lamp colour, keyed as a step)."""
        st = self.stage(room); x0, x1, tl, tc = st.shade[room]; tl.set(t, v, e)
        self.lamps[room].key(t, on=v, e=e)
        if color: self.lamps[room].key(t, color=color, e='step'); self.glows[room].key(t, color=color, e='step')
        self.glows[room].key(t, on=v, e=e)
        return self

def _shell_back(c, t):
    for name, (fl, x0, x1) in ROOMS.items():
        y0 = (UPFLOOR if fl == 'up' else GROUND) - FH
        c.drawRect(skia.Rect.MakeXYWH(XL + x0 * K, y0, (x1 - x0) * K, FH), S._fill(ROOM_BACK))

def _shell_front(c, t):
    ink = _ol(6, 1.0, M.LINE)
    pa = skia.Path(); pa.moveTo(XL - 18, CEIL); pa.lineTo(XM, APEX); pa.lineTo(XR + 18, CEIL); pa.close()      # roof
    c.drawPath(pa, S._fill('#1a1b1e')); c.drawPath(pa, ink)
    for y in (CEIL, UPFLOOR, GROUND):                                                  # slabs
        c.drawRect(skia.Rect.MakeXYWH(XL - 4, y - (0 if y == GROUND else 0), XR - XL + 8, 16), S._fill(SLAB)); c.drawRect(skia.Rect.MakeXYWH(XL - 4, y, XR - XL + 8, 16), ink)
    for x in (XL, XR):                                                                 # outer walls
        c.drawRect(skia.Rect.MakeXYWH(x - 7, CEIL, 14, GROUND - CEIL + 16), S._fill(SLAB)); c.drawRect(skia.Rect.MakeXYWH(x - 7, CEIL, 14, GROUND - CEIL + 16), ink)
    # interior walls: upstairs wall above the door; downstairs wall above a wide open doorway
    for top, bot in ((CEIL + 16, UPFLOOR - 540 * K), (UPFLOOR + 16, GROUND - 560 * K)):   # openings taller than an adult (470)
        c.drawRect(skia.Rect.MakeXYWH(XM - 6, top, 12, bot - top), S._fill(SLAB)); c.drawRect(skia.Rect.MakeXYWH(XM - 6, top, 12, bot - top), _ol(4, 1.0, M.LINE))

def build(P, side='L', sky=M.SKY_DAY, sun=0.0, moon=0.0, hour=8.0, light=None, color=None):
    """Make the house in panel P. side 'L'/'R' only sets the default lamp colour (warm/cold). light = dict room -> 0..1
    (default all 1). Returns a House: H.up / H.down stages, H.door (upstairs interior door Prop), H.front (front door),
    H.windows[room], H.clock, H.light(room, t, v)."""
    P.bg(0, OUTSIDE); P.camera(0, **CAM)
    H = House(P, side); col = color or (M.WARM if side == 'L' else M.COLD)
    P.add(S.Fn(_shell_back), z=-30)
    P.add(H.down, z=0); P.add(H.up, z=1)
    P.add(S.Fn(_shell_front), z=30)
    light = light or {}
    H.glows = {}
    for name, (fl, x0, x1) in ROOMS.items():
        st = H.up if fl == 'up' else H.down; cx = (x0 + x1) / 2; v = light.get(name, 1.0)
        H.windows[name] = st.add(S.Prop(M.window, x=cx + (60 if name in ('kitchen',) else -60 if name == 'office' else 0), y=860,
                                        w=150, h=200, sky=sky, sun=sun, moon=moon), z=-10)
        H.lamps[name] = st.add(S.Prop(M.lamp, x=cx + (40 if name == 'kitchen' else 0), y=LOCAL_CEIL + 95, on=v, color=col, r=380), z=-9)
        H.glows[name] = st.add(S.Prop(M.floor_glow, x=cx, on=v * 0.8, color=col), z=-9)
        st.shade[name] = (x0, x1, S.Track(v), S.Track(col))
    H.door = H.up.add(S.Prop(idoor, x=450, open_=1.0 if side == 'L' else 0.0, knock=0.0, side=-1), z=-4)
    H.front = H.down.add(S.Prop(front_door, x=830, open_=0.0, light=0.0), z=-8)
    H.down.add(S.Prop(stairs), z=-7)
    H.clock = H.up.add(S.Prop(M.clock, x=810, y=770, hour=hour, s=0.75), z=-10)
    return H
