"""Beat 2 (3.77-7.53 s): the new worker trips and drops a cup.
LEFT: the cup falls and tips over. The grateful owner walks over calmly, pats his shoulder, the worker straightens up, heart.
RIGHT: same drop. The rude owner storms over, yells (anger mark, camera shake), points to the door; the worker curls up crying.
Music hits (k * B): 0.63 trip, 1.26 cup lands / yell, 1.88 point, 2.51 pat / jab, 3.14 hold."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sets as Z
import kit_q1 as K
S = Z.S
B = Z.BEAT

WX = 135                                     # where the worker stops (his head stays inside the panel in every pose)
CARRY = dict(sb=40, eb=65, sa=35, ea=70)     # both hands out in front, holding the cup
pz = K.pose

OOPS = None

def worker_drop(P, w):
    """Same start on both sides: walks in with a hot cup, trips on hit 1, the cup flies, lands on hit 2, tips, spills."""
    global OOPS
    OOPS = K.hand_to_forehead(w, K.pose('stand', head=16, lean=6, sa=-6, ea=8), WX + 4)
    K.walk_carry(w, 0.0, 0.5, WX, step=0.17, arm=CARRY)
    w.key(0.5, pose=pz('stand', **CARRY), dir=1)
    w.key(B, pose=pz('trip'), x=WX + 12, e='out')                              # hit 1: stumbles, arms fly up
    cup = P.add(K.CupDrop(w, 0.56, land=(WX + 115, 2 * B - 0.06), vy=-560, tip=-1, s=0.85), z=3)   # pops up out of his hands
    w.key(0.95, pose=pz('trip', lean=8, head=10, hl=-12, kl=8, hr=14, kr=10), x=WX + 8)
    w.key(1.12, pose=OOPS, x=WX + 4, e='out')                             # hands on his head: "oh no"
    return cup

def build():
    sc = S.Scene(Z.DUR)
    # ================= LEFT: grateful
    L = sc.L; Z.good_shop(L, day=1)
    OX0, OX = 400, 302
    o = L.add(Z.good_owner(OX0)); o.key(0, dir=-1, pose=pz('stand', head=4))
    w = L.add(Z.staff(30))
    worker_drop(L, w)
    # owner: sees it, a calm beat, then walks over slowly (even steps, no lean, no rush)
    o.key(1.25, pose=pz('stand', head=-4)).key(1.4, pose=pz('stand', head=8))
    K.walk_calm(o, 1.45, 2.15, OX, step=0.24); o.key(2.15, dir=-1, pose=pz('stand', head=10))
    # worker: hands on head, then his head hangs
    sad = pz('stand', head=34, lean=6, sa=8, sb=8, ea=6, eb=6, kl=10, kr=10)      # head hangs, shoulders drop
    w.key(1.62, pose=OOPS).key(1.8, pose=sad)
    def pat(dy, p=sad, **kw):                                                  # owner's hand on the worker's upper arm (IK)
        sh = K.shoulder_at(w, p, WX + 4, 1)
        return K.reach(o, pz('pat', **dict(dict(head=2, lean=4), **kw)), (sh[0] + 4, sh[1] + 28 + dy), OX, -1)   # (head up: no head clash)
    o.key(2.3, pose=pat(0))
    o.key(2.41, pose=pat(-20)).key(2.51, pose=pat(0)).key(2.62, pose=pat(-20)).key(2.72, pose=pat(0))   # pat, pat (hit 4)
    w.key(2.72, pose=sad)
    tall = pz('stand_tall', lean=-6, head=-12)
    w.key(2.95, pose=tall, e='out')                                            # he straightens up, chin up
    o.key(2.95, pose=pat(0, p=tall, head=-2, lean=2), e='back')
    o.key(3.3, pose=pz('stand', head=0)); w.key(3.3, pose=pz('stand_tall', head=-4))   # lets go; both stand easy
    K.pop(L, Z.heart, (WX + OX) / 2 + 6, 905, 2.98, s=1.1, rise=60)
    # ================= RIGHT: rude
    R = sc.R; Z.rude_shop(R, day=1, coins_n=8)
    R.add(S.Prop(Z.door, x=128), z=-8)                                         # the door he will point at
    RX0, RX = 380, 328                                                         # (RX0: his head stays in frame)
    r = R.add(Z.rude_owner(RX0)); r.key(0, dir=-1, pose=pz('proud', head=-12))   # bossy, hands on hips, watching
    r.key(0.6, pose=pz('proud', head=-16)).key(1.15, pose=pz('proud', head=-14))
    s = R.add(Z.staff(30))
    worker_drop(R, s)
    # crash on hit 2: he jolts, then storms over with hard stomps
    r.key(1.22, pose=pz('fists', head=-10, lean=-8), e='out')
    r.key(1.3, x=RX0)
    for i, (tt, xx) in enumerate(((1.4, RX0 - 30), (1.5, RX0 - 60), (1.6, RX))):
        r.key(tt, x=xx, pose=pz('stomp_a' if i % 2 == 0 else 'stomp_b'), e='linear')
    for tt in (1.3, 1.4, 1.5): r.T['lift'].set(tt, 0.0); r.T['lift'].set(tt + 0.05, 20.0)
    r.T['lift'].set(1.6, 0.0)
    YELL1, YELL2 = pz('fists', lean=17, head=10, sa=-50, sb=-45), pz('fists', lean=11, head=2, sa=-55, sb=-50)
    r.key(1.68, pose=YELL1, e='out')                                           # YELLS in his face
    for k, tt in enumerate((1.8, 1.92, 2.04, 2.16)): r.key(tt, pose=YELL2 if k % 2 == 0 else YELL1)
    OUT1 = pz('point_out', sb=124, eb=-4, lean=-6, head=-12)                   # arm up over him, at the door: "OUT!"
    OUT2 = pz('point_out', sb=120, eb=-2, lean=-1, head=-4)
    r.key(2.3, pose=YELL1).key(2.42, pose=OUT1, e='back')
    r.key(2.9, pose=OUT2).key(3.0, pose=OUT1, e='back')                       # jabs at the door again
    ang = K.pop(R, Z.anger, RX - 25, 905, 1.66, s=1.3, rise=25)
    ang.key(2.4, s=1.3).key(2.55, s=1.7, e='back').key(2.75, s=1.3)              # throbs on the point...
    ang.key(2.95, s=1.3).key(3.08, s=1.7, e='back').key(3.3, s=1.3)              # ...and on the jab
    R.camera(1.3, shake=0).camera(1.36, shake=7).camera(1.62, shake=7).camera(1.7, shake=18).camera(2.2, shake=0)
    R.camera(2.9, shake=0).camera(2.95, shake=9).camera(3.2, shake=0)
    # worker: flinches back from the yelling, then curls up crying
    s.key(1.3, pose=OOPS)
    s.key(1.5, pose=pz('cower', lean=-12), e='out')                           # flinches back as he stomps in
    CRY = K.hands_to_face(s, pz('curl_cry', lean=10, head=40), WX + 4)       # hunched, head hanging, hands to face
    CRY2 = K.hands_to_face(s, pz('curl_cry2', lean=13, head=44), WX + 4)
    s.key(2.3, pose=pz('cower', lean=-12)).key(2.6, pose=CRY)
    for k, tt in enumerate((2.85, 3.1, 3.35, 3.6)): s.key(tt, pose=CRY2 if k % 2 == 0 else CRY)   # sobbing
    for P_ in (L, R): P_.camera(0, zoom=1.2).camera(Z.DUR, zoom=1.24)          # slow push-in (as beat 1)
    return sc
