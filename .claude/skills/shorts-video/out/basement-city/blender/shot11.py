"""SHOT 11 (F37): Then the stairs just stopped, at one last brick wall,
I step off the last stair into a round crystal cave, stop @14: one lonely red brick wall. Slow push past me. Creepy: my shadow on the bricks is huge.
usage: RTHREADS=2 /opt/bpy/bin/python shot11.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q4 as Q, bpy
import toolkit as T, blocky as B, blocky_act as A
mode, pct, spp = Q.args(); F = 37; KEYF = dict(a=4, b=20, c=37)
s = Q.setup(spp, pct); Q.cave(F=F, power=.75); w = Q.wall('whole'); T.anim_setup(F)
m, e = Q.hero(); X = -.40; lan = dict(la=(48, 24), le=30)
A.plant(m, 1, (X, 10.35, .20), 0, 'stand', 'worried', None, ll=(20, 0), rl=(-16, 0), lk=10, rk=30, ra=(18, 8), body=(6, 0, 0), head=(6, 0, 0), **lan)
Q.stride(m, 3, 13, (X, 9.9, 0), (X, 7.7, 0), 0, 8, lambda f: dict(lan, head=(2 - f * .6, 8 - f * .6, 0)), 1)
for f, p in ((15, dict(la=(54, 30), le=30, ra=(8, 10), head=(-7, -4, 0), body=(-3, 0, 0))), (20, dict(la=(56, 32), le=30, ra=(6, 10), head=(-6, -6, 2), body=(0, 0, 0))), (26, dict(la=(72, 38), le=24, ra=(4, 12), head=(-4, -8, 3), body=(5, 0, 0), ll=(8, 0), rl=(-6, 0), lk=8, rk=4)), (33, dict(la=(76, 40), le=22, ra=(10, 14), re=24, head=(-3, -9, 5), body=(7, 0, 0), ll=(8, 0), rl=(-6, 0), lk=8, rk=4)), (38, dict(la=(76, 40), le=22, ra=(10, 14), re=26, head=(-3, -10, 6), body=(6, 0, 0), ll=(8, 0), rl=(-6, 0), lk=8, rk=4))): A.plant(m, f, (X, 7.6, 0), 0, 'stand', None, None, **p)
Q.lamp_keys(e, F, ((14, 16, 7), (25, 8, 7)))
# the stair lamp behind me throws a giant shadow on the bricks
Q.shadow_spot((-1.35, 13.9, .98), (.3, 0, 1.4), w, 17000, size=34)
Q.camera([(1, (1.05, 13.3, 3.15), (.05, 5.0, 1.0), 23), (14, (.98, 12.4, 2.85), (.12, 3.0, 1.15), 23.5), (26, (.90, 11.35, 2.45), (.22, 1.0, 1.3), 24), (39, (.80, 10.1, 2.05), (.30, -1.0, 1.45), 24.5)], F)
Q.done(s, mode, KEYF, __file__)
