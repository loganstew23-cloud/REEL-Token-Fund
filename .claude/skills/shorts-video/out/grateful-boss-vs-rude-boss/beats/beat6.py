"""Beat 6 (18.83-22.59 s): the team grows / the team walks out.
LEFT: a new worker walks in; the owner and his worker wave him over; he stands shy, then the team of three claps
together on the beat, the warm light swells (warmth 1.4 -> 1.7) and they all hop at the end; a heart rises.
RIGHT: the worker carries his box to the door (left), stops and looks back; the owner shrugs. The worker leaves, the door
slams on the beat, the cold lamp dims (chill 0.7 -> 0.5) and the coin stack drains 8 -> 3 while the owner grabs at it."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
import kit_q3 as K
S = Z.S
B = Z.BEAT
ZOOM = 0.93                                          # same framing as beat 5

def claps(fig, t0, t1, head=-6, lean=2):
    """Clapping close in front of the chest (so neighbours' heads stay clear), on the music (3 claps per beat)."""
    base = K.pose('stand', head=head, lean=lean)
    A = K.ik_rel(fig, base, a=(0.1, 0.02), b=(0.115, 0.0))                 # hands together
    Bp = K.ik_rel(fig, base, a=(0.05, 0.08), b=(0.17, -0.04))              # hands apart
    K.to(fig, t0, A, tr=0.12)
    n = int(round((t1 - t0) / (B / 3)))
    for i in range(1, n + 1): fig.key(t0 + i * B / 3, pose=A if i % 2 == 0 else Bp)
    return fig

def build():
    sc = S.Scene(Z.DUR)
    # ================================================================ LEFT: grateful, the team grows
    L = sc.L; Z.good_shop(L, day=30, warmth=1.4, cam=False)
    Z.find(L, Z.lamp).key(0, r=494).key(1.26, r=494).key(1.9, r=542, e='out')          # warmth 1.4 -> 1.7 as they clap
    Z.find(L, Z.floor_glow).key(0, on=1.4).key(1.26, on=1.4).key(1.9, on=1.7, e='out')
    o = L.add(Z.good_owner(448)); o.key(0, dir=-1, pose='stand')
    w = L.add(Z.staff(282)); w.key(0, dir=-1, pose='stand')
    n = L.add(Z.staff(-90)); n.walk(0.0, 1.1, 112, step=0.22); n.key(1.1, dir=1, pose='stand')
    # owner + worker wave him over
    K.to(o, 0.3, 'wave_next', tr=0.14); K.to(w, 0.4, 'wave_next', tr=0.12)
    for i, tt in enumerate((0.5, 0.7, 0.9)):
        o.key(tt, pose=K.pose('wave_next2' if i % 2 == 0 else 'wave_next')); w.key(tt + 0.1, pose=K.pose('wave_next2' if i % 2 == 0 else 'wave_next'))
    K.to(o, 1.12, K.pose('stand', head=-4), tr=0.18); K.to(w, 1.12, K.pose('stand', head=-4), tr=0.14)
    # new kid: shy for a moment (head down, hands together), looks up, joins in
    SHY = K.ik_rel(n, K.pose('shy'), a=(0.06, 0.2), b=(0.07, 0.19))               # hands clasped low in front
    K.to(n, 1.3, SHY, tr=0.2); n.key(1.5, pose=dict(SHY, head=12))
    claps(o, B * 2, 2.9, head=-4); claps(w, B * 2 + 0.05, 2.9, head=-8)
    K.to(n, 1.7, K.pose('stand', head=-10), tr=0.18, e='back'); claps(n, 1.88, 2.9, head=-10)
    # all three hop together on the last beat, arms up
    for f, dl, sa in ((o, 0.0, -150), (w, 0.03, -150), (n, 0.06, -140)):   # wide V, back hands clear of the next head
        K.to(f, 3.0 + dl, 'crouch', tr=0.1); K.hop(f, 3.02 + dl, h=44 if f is not o else 34, up=0.14, down=0.16)
        K.to(f, 3.16 + dl, K.pose('cheer_v', sa=sa), tr=0.1, e='back'); f.key(Z.DUR, pose=K.pose('cheer_v', sa=sa, head=-8))
    h = L.add(S.Prop(Z.heart, x=282, y=930, s=0.0, a=0.0), z=5)
    h.key(3.15, s=0.0, a=0.0).key(3.4, s=1.15, a=1.0, e='back').key(Z.DUR, y=880, s=1.05)

    # ================================================================ RIGHT: rude, the worker walks out
    R = sc.R; Z.rude_shop(R, day=30, chill=0.7, coins_n=0, cam=False)
    Z.find(R, Z.lamp).key(0, on=0.7).key(2.51, on=0.7).key(2.75, on=0.5, e='out')        # chill 0.7 -> 0.5 at the slam
    Z.find(R, Z.floor_glow).key(0, on=0.56).key(2.51, on=0.56).key(2.75, on=0.4, e='out')
    door = R.add(S.Prop(K.big_door, x=105, open_=0.0), z=-8)
    R.add(K.CoinStack(338, 1160, 8, leave=(2.63, 2.8, 2.97, B * 5, 3.31), s=0.85), z=-5)
    r = R.add(Z.rude_owner(465)); r.key(0, dir=-1, pose=K.pose('sneer'))
    s = Z.staff(270); R.add(K.Layered(s)); s.key(0, dir=-1)                       # layered: clean fade at the door
    CARRY = K.ik_rel(s, K.pose('carry', head=20, lean=8), a=(0.19, 0.12), b=(0.2, 0.1))
    CARRY_UP = K.ik_rel(s, K.pose('carry', head=-4, lean=0), a=(0.19, 0.12), b=(0.2, 0.1))
    s.key(0, pose=CARRY)
    K.walk_keep(s, 0.25, 1.5, 150, CARRY, step=0.25); s.key(1.5, pose=CARRY)
    s.key(1.6, dir=-1).key(1.68, dir=1, pose=CARRY_UP)                       # stops, turns back to look at him ...
    s.key(1.98, pose=CARRY_UP).key(2.12, pose=K.ik_rel(s, K.pose('carry', head=26, lean=10), a=(0.19, 0.12), b=(0.2, 0.1)))
    s.key(2.12, dir=1).key(2.2, dir=-1)                                       # ... gets a shrug, turns away
    door.key(1.98, open_=0.0).key(2.2, open_=1.0, e='out')
    K.walk_keep(s, 2.2, 2.48, 98, CARRY, step=0.14)
    s.key(2.22, alpha=1.0, s=1.0, y=S.FLOOR).key(2.46, alpha=0.0, s=0.9, y=S.FLOOR - 14)   # into the doorway (a step deeper) and gone
    door.key(2.4, open_=1.0).key(2.51, open_=0.0, e='in')                    # SLAM on the beat
    R.camera(2.51, shake=0).camera(2.53, shake=9, e='out').camera(2.8, shake=0)
    R.add(K.Held(Z.box, [(0, s, 'both', -34, 30)], z=1, s=0.85))
    # owner: chin up, arms crossed ... shrug ... then his coins start vanishing and he grabs at them
    K.to(r, 1.88, 'shrug', tr=0.14, e='back'); r.key(2.1, pose=K.pose('shrug', head=14)); r.key(2.3, pose=K.pose('shrug', sa=-44, sb=-44, head=10))
    K.to(r, 2.62, K.pose('look_coins', lean=0, head=20), tr=0.18)
    GRAB = K.ik(r, K.pose('grab_coins', lean=2, head=22), 2.9, b=(364, 1096))
    GRAB2 = K.ik(r, K.pose('grab_coins', lean=3, head=24), 3.2, b=(354, 1124))
    K.to(r, 2.95, GRAB, tr=0.2); r.key(3.2, pose=GRAB2)
    FROZE = K.pose('stunned', lean=2, head=24, sa=-24, ea=14, sb=28, eb=12)       # frozen, staring at what is left
    K.to(r, 3.42, FROZE, tr=0.14, e='back'); r.key(Z.DUR, pose=dict(FROZE, head=28, lean=4))

    for P_ in (L, R): P_.camera(0, **K.cam(ZOOM, 280)).camera(Z.DUR, **K.cam(ZOOM + 0.008, 280))
    return sc
