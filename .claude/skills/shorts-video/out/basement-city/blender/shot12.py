"""SHOT 12 (F32): and somebody was hitting it from the other side.
Closer: I stand 2 m from the wall. Knocks @6 @13 @22 (each stronger): bricks jump, dust sifts, crystals flicker, lantern swings. I flinch, step back, lift the lantern.
usage: RTHREADS=2 /opt/bpy/bin/python shot12.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q4 as Q, bpy
import toolkit as T, blocky as B, blocky_act as A
mode, pct, spp = Q.args(); F = 32; KEYF = dict(a=5, b=14, c=24)
s = Q.setup(spp, pct); Q.cave(F=F, lights='VCP'); w = Q.wall('whole'); T.anim_setup(F); HS = [(6, .085), (13, .12), (22, .17)]
Q.hits(w, HS, F)
for k, (f, p) in enumerate(HS): Q.dust_falls(f + .5, 10 + 3 * k, seed=k + 2); Q.grit(f + .4, 12 + 9 * k, seed=k + 5, F=F)
Q.flicker_crystals([h[0] for h in HS], F)
m, e = Q.hero(power=620); G = dict(ra=(14, 12), re=26)
def k(f, x, y, r, ex=None, **p): A.plant(m, f, (x, y, 0), r, 'stand', ex, None, **{**G, **p})
k(1, -.62, 1.95, 66, 'worried', la=(40, 12), le=30, head=(-2, -16, 3), body=(3, 0, 0))
k(5.5, -.62, 1.95, 66, None, la=(42, 12), le=30, head=(-1, -20, 5), body=(6, 0, 0))
k(7, -.65, 2.0, 62, 'shock', la=(34, 20), le=30, ra=(24, 34), re=50, head=(-10, -10, -4), body=(-9, 0, 0), lk=10, rk=10, ll=(6, 0), rl=(6, 0))
k(10, -.66, 2.02, 60, None, la=(38, 14), le=30, ra=(16, 20), re=40, head=(-3, -4, 0), body=(-3, 0, 0))
k(12.5, -.66, 2.02, 58, None, la=(38, 14), le=30, ra=(16, 20), re=40, head=(-2, -4, 2), body=(-1, 0, 0))
k(14, -.68, 2.08, 54, 'open', la=(30, 24), le=36, ra=(34, 46), re=64, head=(-12, 0, -6), body=(-12, 0, 0), ll=(20, 0), lk=26, rl=(-4, 0), rk=8)
k(16.5, -.72, 2.16, 52, None, la=(44, 10), le=26, ra=(20, 26), re=50, head=(-5, 2, 0), body=(-4, 0, 0), ll=(18, 0), lk=10, rl=(-16, 0), rk=14)
k(19, -.74, 2.20, 50, 'worried', la=(54, 4), le=20, ra=(18, 20), re=44, head=(-3, 4, 2), body=(2, 0, 0), ll=(12, 0), lk=8, rl=(-10, 0), rk=8)
k(21.5, -.74, 2.20, 50, None, la=(56, 4), le=18, ra=(18, 20), re=44, head=(-2, 4, 2), body=(4, 0, 0), ll=(12, 0), lk=8, rl=(-10, 0), rk=8)
k(23, -.77, 2.24, 48, 'scream', la=(54, 2), le=20, ra=(40, 54), re=76, head=(-14, 4, -5), body=(-14, 0, 0), ll=(16, 0), lk=18, rl=(-2, 0), rk=12)
k(26, -.78, 2.26, 46, None, la=(56, -2), le=8, ra=(28, 40), re=70, head=(-7, 7, 0), body=(-7, 0, 0), ll=(16, 0), lk=12, rl=(-8, 0), rk=12)
k(33, -.78, 2.26, 46, None, la=(55, -2), le=8, ra=(24, 36), re=66, head=(-5, 8, 2), body=(-4, 0, 0), ll=(16, 0), lk=12, rl=(-8, 0), rk=12)
m.face(29, 'shock')
Q.lamp_keys(e, F, ((6.5, 20, 6), (13.5, 26, 6), (22.5, 32, 7)), yaw=55)
W.light('FaceL', (1.0, 3.3, 1.75), 70, '#ffc890', .35)
Q.camera([(1, (3.30, 3.45, .76), (-.42, 1.10, 1.30), 23), (17, (2.92, 3.22, .80), (-.52, 1.24, 1.30), 22.6), (34, (2.50, 2.98, .85), (-.66, 1.40, 1.28), 22)], F)
Q.done(s, mode, KEYF, __file__)
