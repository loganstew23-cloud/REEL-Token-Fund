"""Beat 2 (3.75-7.50 s): HEALTH, 7:00, day sky. Same hour on both sides.
LEFT  (balanced): by the sunny window, two slow dumbbell curls; crouches and sets the dumbbell down; rises; one deep breath
                  (the sunlight swells with it); exhales and stands tall.
RIGHT (one-track): at the desk since dawn, typing in the laptop's cold light; a 2nd empty cup appears; he stops, rubs his
                  stiff neck (a sweat drop), and goes straight back to typing, leaning in closer.
The HUD health meters move at ~2.2 s: the set-down + breath (left) and the neck rub (right) land on it."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import math
import sets as Z
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import kit_q1 as K
S, M = Z.S, Z.M
D = Z.DUR

def room(P, side, sun, light):
    Z.home(P, side, sky=M.SKY_DAY, sun=sun, hour=7.0, light=light)
    Z.find(P, M.clock).key(0, hour=7.0).key(D, hour=7.25, e='linear')
    P.camera(D, **Z.CAM_PUSH)                                                                   # the one allowed move: slow push

# ------------------------------------------------------------------------------------------------ left poses (dir = -1, facing the window)
FEET = dict(hl=-9, kl=3, hr=9, kr=3)                                                           # steady, feet a little apart
DOWN = ('stand', dict(FEET, sb=-4, eb=10, sa=-6, ea=10, head=-2))                                 # dumbbell hanging in the front hand
UP = ('stand', dict(FEET, sb=16, eb=124, sa=-6, ea=10, head=-4))                                # top of the curl
REACH = ('stand', dict(FEET, lean=20, head=14, sb=22, eb=-20, sa=-4, ea=10))                 # sets it on the side table
INHALE = ('tall', dict(lean=-5, head=-14, sa=-16, ea=8, sb=14, eb=8))                           # chest up, chin up, shoulders open
TALL = ('tall', dict(head=-8))

def build():
    sc = S.Scene(D)
    # ---------------- LEFT: a calm workout in the morning sun
    L = sc.L; room(L, 'L', 0.9, 0.7)
    Z.find(L, M.window).key(0, sun=0.88).key(D, sun=0.96, e='linear')
    sun = L.add(S.Prop(M.glow, x=150, y=1000, r=420, color=M.WARM, k=0.9), z=-8)
    sun.key(0, k=0.9).key(2.6, k=0.95).key(3.2, k=1.25).key(D, k=1.2)                          # the light swells with the breath
    L.add(S.Prop(M.table, x=200, w=180), z=-6)                                                  # small side table under the window
    b = L.add(Z.balanced(355))
    b.key(0, x=355, y=S.FLOOR, dir=-1, s=1.0, pose=DOWN).key(0.1, pose=DOWN)
    b.key(0.5, pose=UP).key(0.68, pose=UP)                                                      # curl 1: slow up, squeeze
    b.key(1.05, pose=DOWN).key(1.45, pose=UP).key(1.62, pose=UP)                                # curl 2
    b.key(1.95, pose=DOWN)
    b.key(2.3, pose=REACH).key(2.42, pose=REACH)                                                # sets it down on the table
    b.key(2.72, pose=('stand', dict(FEET, head=-4)))                                            # straightens up
    b.key(2.75, s=1.0).key(3.2, s=1.014, pose=INHALE).key(3.55, s=1.0, pose=TALL)             # one deep breath in... and out
    b.key(D, pose=TALL)
    rest_t = 2.3; top = M.TABLE_TOP - 20
    hx, hy = b.hand(rest_t, 'b')
    db = lambda c, x, y, t: M.dumbbell(c, x, min(y, top), s=1.0)
    L.add(K.held(b, db, 'b', t1=rest_t, rest=(hx, top), z=-1))

    # ---------------- RIGHT: at the desk since dawn
    R = sc.R; room(R, 'R', 0.5, 0.3)
    Z.workdesk(R, x=330, glow=1.0, cups=1)
    cup2 = R.add(S.Prop(M.coffee_cups, x=406, n=1, a=0.0), z=-5)                              # = Z.workdesk(cups=2) from here on
    cup2.key(0, a=0.0).key(0.62, a=0.0).key(0.8, a=1.0)                                         # quick fade: time passing
    g = R.add(Z.grinder(180)); ys = M.seat_y(g)
    g.key(0, x=180, y=ys, dir=1, pose=K.sit(**K.TYPE))
    K.alternate(g, 0.0, 1.3, K.TYPE, K.TYPE2, 0.13)                                             # typing
    g.key(1.42, pose=K.sit(**K.TYPE))                                                           # stops
    g.key(1.82, pose=K.sit(**K.RUB))                                                            # sits back, hand to the stiff neck
    for i, tt in enumerate((2.02, 2.22, 2.42, 2.62)):                                           # slow rubs, head rolls back and forward
        hd = 30 - 22 * math.sin(math.pi * (tt - 1.82) / 0.9)
        g.key(tt, pose=K.sit(**dict(K.RUB2 if i % 2 == 0 else K.RUB, head=hd)))
    lean_in = dict(K.TYPE, lean=15, head=24); lean_in2 = dict(K.TYPE2, lean=15, head=24)
    g.key(2.92, pose=K.sit(**lean_in))                                                          # straight back to it, leaning in
    K.alternate(g, 3.04, D, lean_in2, lean_in, 0.12)
    R.add(K.one_drop(g, 2.0, 0.65))
    return sc
