"""SHOT 15 (51.36-55.51 s): "Dave puts down the controller. Fuck this. I'm going to bed."
a) pad down, the pad pats his hand  b) he says it, walks off, a cord drops from the ceiling: he switches the MOON off. Only eyes. They blink. The cat grins.
usage: /opt/bpy/bin/python shot15.py -- a|b|c|<frame>|1,8,15,...|anim [pct] [spp]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
from world import *
import kit_q6 as Q
from kit_q6 import key, track
GRIN = True                                                            # last half second: the cat grins in the dark (False = eyes only)
mode, pct, spp = args(); s = W.setup(spp, pct); F, at = begin(__file__)
CB, OFF = 22, round(at(54.46)); BL = OFF + 7                           # cut, "bed" = click, blink

# ---- set
ST = ('open', 'left', 'half', 'shut', 'wide'); R = room(hide=('tv',), eyes=ST, hour=(3, 0), view='night'); L = lights('night', tv='#9fe0d0', tv_e=17); L['rim'].data.energy = 13; W.sky('night')
for o in bpy.data.objects:
    if o.name.startswith(('TV', 'Stand', 'Con', 'Router')) and o.type != 'LIGHT': o.hide_render = True
Q.night_table(R); Q.dead_fish(R); Q.patched_clock(R); look_, *paper = Q.dark_paper(ST)
moon = bpy.data.objects['Moon']; moon.location = (-12.9, 30, 7.7); moon.scale = (.80,) * 3; ME = Q.moon_eyes(moon)
d = dave(); p = controller(); c = Cat(); c.place((.72, 1.14, .5), -12); Q.sad_mouth(d); arm = Q.pad_arm(); teeth = Q.cat_grin(c); cd = Q.cord()
LP.area('Key15', (-1.3, -1.5, 1.9), (-.2, .7, 1.2), 27, (.62, .78, 1.0), .7); LP.area('Warm15', (1.9, -.6, 1.0), (.1, .8, 1.0), 16, (1.0, .50, .28), .6)

# ---- acting
T.anim_setup(F); PUT = 12; tab = V((.16, .235, .482)); SIT = V((0, 1.02, 0)); UP = V((0, .63, 0)); END = V((-.62, .63, 0)); CX = V((-1.09, .40, 0)); W0, W1 = 29, OFF
def pad_at(f): u = ease(f, 5, PUT); return V(lerp((.02, .50, .86), tuple(tab), u)) + V((0, -.02, .05 * math.sin(math.pi * u)))
def face(f):
    """Mouth on the words."""
    if f < CB: return 'sad'
    w = {22: 'grit', 23: 'grit', 24: 'open', 25: 'line', 26: 'line', 27: 'grit', 28: 'open', 29: 'sad', 30: 'sad', 31: 'sad', 33: 'open', 34: 'o', 35: 'open', 36: 'sad', 37: 'line'}; return w.get(f, 'line')
def beaten(g, f):
    g.stretch(-.13)
def sad_lids(g):
    for l in g.lid.values(): l.rotation_euler[1] *= -1.3                # kit: worried brows tilt the lids like angry ones
def cord_z(f): return track({31.5: 1.6, 33.5: -.06, 34.5: .05, 35.5: 0, OFF - 1.6: 0, OFF: -.13, OFF + 1: .06, OFF + 3: 0}, f)
for f in range(1, CB):
    t = (f - 1) / 12; br = math.sin(t * 5); u = ease(f, 5, PUT); pp = pad_at(f); away = ease(f, 13, 15); sag = ease(f, 14, 20)
    d.pose(lean=30 + 22 * u + 1.5 * br, nod=2 - 26 * u + 5 * sag + 1.5 * br, tilt=6 - 9 * u, turn=2 + 3 * u, twist=4 * u); beaten(d, f); d.sit(SIT, seat=.5, feet=.40, spread=.17)
    key(p, f, pp, (26 * (1 - u), 0, 8 * u)); d.reach('L', V(pp + V((.105, .06, -.03))).lerp(V((.33, .52, .60)), away), (1, .2, -.2)); d.reach('R', V(pp + V((-.105, .06, -.03))).lerp(V((-.085, .285, .475)), away), (-1, .2, .1))
    blink = f in (8, 9); d.expr('sad', 1 if blink else .55 - .12 * sag, .9, (.35 * u, -.9 + .1 * u), .2); sad_lids(d); d.key(f)
    a0 = ease(f, 14, 16); pat = track({14: 0, 16: 1.2, 17: 0, 18: .9, 19: 0, 20: .7, 21: 0}, f); hand = tab.lerp(V((-.055, .235, .600 + .05 * pat)), a0); arm(f, tab + V((-.08, 0, .012)), hand + V((0, 0, .02)) if a0 else tab, (0, 34 - 26 * pat, 0), f < 14)
    c.pose(lid=.5, turn=-38, nod=6, look=(-.7, -.4), tail=30 + 10 * br, squash=1 + .012 * br); c.key(f)
def talk(f, g):
    wk = ease(f, W0, W0 + 2); g.stretch(-.13); g.expr(face(f), .50 if f not in (26,) else 1, .55, (.25, -.35 + .7 * ease(f, 30, 32)), .1); sad_lids(g)
for f in range(CB, W0):
    t = (f - 1) / 12; st = track({CB - 1: .25, CB: .45, 24: .95, 25: 1.0, 40: 1.0}, f); trn = ease(f, 27, W0 + .5); jab = {23: .5, 24: 1, 25: .4, 28: .9}.get(f, 0)
    d.pose(lean=34 - 26 * st, nod=-22 + 26 * st - 9 * jab, tilt=5 - 8 * jab, turn=46 * trn, arms={'L': (8 * (1 - st), 7, 12), 'R': (8 * (1 - st), 7, 12)}); pos = SIT.lerp(UP, st); d.place(pos, -90 * trn); d.hips.location.z = .60 + .07 * st - .012 * jab
    for sd, sg in (('L', 1), ('R', -1)):
        r0 = UP + V((sg * .15, -.02, .07)); r1 = END.lerp(UP, 1) + V((0, -sg * .11, .07)); q = ease(f, 26.6 + (sd == 'R'), 27.8 + (sd == 'R')); d.step(sd, r0.lerp(r1, q) + V((0, 0, .05 * math.sin(math.pi * q))))
    talk(f, d); d.key(f)
fr = [W0]
def on_walk(g):
    f = fr[0]; fr[0] += 1; talk(f, g); r = ease(f, 34.3, 36.6); k = CX + V((0, 0, 2.7 - 1.17 + cord_z(f) - .02 - .06))
    if r > 0: bpy.context.view_layer.update(); h = g.arm['L'][2].matrix_world.translation.copy(); g.reach('L', h.lerp(k, r), (.3, -.5, -1))
d.walk(W0, W1, UP, END, steps=3, swing=16, lean=10, nod=8, tilt=-3, turn=52, hand=on_walk)
for f in range(W1 + 1, F + 3): on_walk(d); d.key(f)
for f in range(CB, F + 3):
    t = (f - 1) / 12; br = math.sin(t * 5); dk = f >= OFF; us = ease(f, OFF + 1, OFF + 3); key(p, f, tab, (0, 0, 8))
    wv = math.sin(f * 1.9) if 29 <= f < OFF else 0; up = ease(f, 28, 30); arm(f, tab + V((-.08, 0, .012)), tab + V((-.10 + .05 * wv, .0, .03 + .16 * up)), (180 * up, 24 * wv, 0), f >= OFF + 1)
    x = track({22: -10, 26: -12, 30: -26, 37: -52}, f); lid = {BL: .62, BL + 1: 1.28, BL + 2: .35}.get(f, .40 if not dk else .30 - .12 * ease(f, BL + 2, BL + 4))
    c.pose(lid=lid, turn=x * (1 - us) + 7 * us, nod=2 - 2 * us, tilt=4 * us + 5 * ease(f, BL + 2, F), look=(-.6 * (1 - us), .1 * (1 - us)), tail=30 + 10 * br, squash=1 + .012 * br); c.key(f)
for q, o in teeth:                                                      # they light up from the middle to the corners
    for f in range(1, F + 3): o.hide_render = not (GRIN and f >= BL + 2 + round(2 * q)); o.keyframe_insert('hide_render', frame=f)
for f in range(1, F + 3):
    sw = .02 * math.sin((f - 30) * 1.3) * math.exp(-.12 * max(0, f - 30)); key(cd, f, CX + V((sw, 0, 2.64 + cord_z(f))), hide=f < 31)
    Q.moon_look(ME, f, track({1: .8, 25: .7, 29: .5, 37: .15}, f), -.6, track({1: .55, 34: .55, 36: 1.25}, f)); mo = bpy.data.objects['MoonMo']; key(mo, f, scale=(track({1: 1, 34: 1, 36: .5}, f), 1, track({1: 1, 34: 1, 36: 2.6}, f)))
look_(1, 'open'); look_(30, 'left'); look_(OFF + 2, 'open'); look_(BL, 'half'); look_(BL + 1, 'shut'); look_(BL + 2, 'half'); look_(BL + 3, 'wide')
Q.click_off(OFF, paper)

# ---- cameras: macro on the pad, then the room that slides into the cat
def camA(f): u = ease((f - 1) / (CB - 2)); return lerp((.30, -.86, 1.04), (.22, -.80, .99), u), lerp((.0, .5, .98), (.02, .5, .94), u), 7 - 3 * u
def camB(f):
    u = ease(f, 27, OFF); v = ease(f, OFF + .5, BL + 1); w = max(0, f - BL - 1) / 6
    a = lerp((.08, -.98, 1.24), (-.30, -1.66, 1.26), u); b = lerp((.06, .8, 1.30), (-.33, .8, 1.24), u); return lerp(a, (.60, .16 + .05 * w, 1.07), v), lerp(b, (.735, 1.14, 1.20), v), lerp(-6 + 11 * u, -5 - 2 * w, v)
ca = camera(*camA(1)[:2], 22, tab, 4.0); Q.cam_keys(ca, range(1, CB + 1), camA, lambda f: V((.0, .50, 1.0)).lerp(tab, .55 * ease(f, 12, 15)))
cb = camera(*camB(CB)[:2], 19, (0, .7, 1.2), 5.6); Q.cam_keys(cb, range(CB - 1, F + 3), camB, lambda f: V((-.1, .7, 1.4)).lerp(V((.72, 1.1, 1.13)), ease(f, OFF, OFF + 3)))
cuts((1, ca), (CB, cb))
W.run(__file__, F, (17, OFF - 1, F))
