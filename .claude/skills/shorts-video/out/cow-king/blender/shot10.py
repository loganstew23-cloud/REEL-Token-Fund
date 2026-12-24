"""SHOT 10 (F30): Then@3 a@5 big@8 brown@11 eye@16 filled@19 my@22 window.@24
I sulk in the window seat. A gold crown and brown fur rise past the window (7-13), then the KING'S EYE slides in and stops (19): iris, pupil, lid and lashes. The light on me goes from sunny to brown. One slow blink (21-25), my pupils slide over to it, then my head.
usage: /opt/bpy/bin/python shot10.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q4 as K4, kit_q5 as Q5
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
F = 30; KEYF = dict(a=3, b=17, c=29); KH = 60; WIN = W.window_c(1, 1)
def path(f):
    t = W.sm(-5, F + 5, f); return Vector((-.30, .10, 1.86)).lerp(Vector((.38, .52, 1.80)), t), Vector((3.0, 2.66, 1.28)).lerp(Vector((3.0, 2.62, 1.42)), t), 31 + 2 * t
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
    s = W.setup('air', spp, pct); T.anim_setup(F); K4.dress(F); W.meadows([(150, 60, -34, 46), (260, 170, 10, 60), (300, -40, -60, 70)]); W.sea(F, -300, False)
    Q5.unseat([(0, 2), (0, 3)])
    # ---- king
    k = W.cow(KH, (0, 0, 0)); C = path(26)[0]; E1 = Q5.beyond(C, WIN + Vector((0, .02, -.02)), 22.5); rz = A.face_to(E1, C) - 14 * -1
    for f, dz in ((-2, -28), (2, -24), (5, -17.5), (8, -11.5), (11, -6.6), (14.5, -1.4), (17.5, .15), (20, 0), (F + 4, 0)): Q5.eye_at(k, 'R', E1 + Vector((0, 0, dz)), rz, f)
    Q5.eyes_on(k, 1, C + Vector((0, 0, -1)), dz=-14); Q5.eyes_on(k, 15, C, dz=-12); Q5.eyes_on(k, 19, C, dx=0); Q5.eyes_on(k, F + 4, C + Vector((0, 1, -.3)))
    k.lids(-2, .76); k.lids(21.5, .76); k.lids(23.6, 0); k.lids(24.2, 0); k.lids(26.8, .80); k.lids(F + 4, .80)
    # ---- me
    m = W.me(); S = W.seat(1, 3) + Vector((0, -.27, 0)); X = dict(la=(34, 0, -76), ra=(22, 0, -76), le=94, re=94)
    m.sit_at(S, 0, f=-2, expr='flat', head=(12, -14, 0), **X); m.sit_at(S, 0, f=11, head=(13, -13, 0), **X); m.sit_at(S, 0, f=15, head=(2, -10, 0), **X); m.sit_at(S, 0, f=21, head=(0, -6, 0), **X); m.sit_at(S, 0, f=27, head=(-2, -2, 3), **X); m.sit_at(S, 0, f=F + 4, head=(-2, 0, 4), **X)
    m.face(14.5, 'open'); m.gaze(-2, 0, -.7); m.gaze(12, 0, -.7); m.gaze(14, 0, .1); m.gaze(18, 0, .1); m.gaze(20, .45, .1); m.gaze(F + 4, .5, .1)
    Q5.gift((3.10, 1.80, 0), 24); Q5.popcorn((2.42, 1.98, 0))
    # ---- light: sunny window -> brown shade; the eye has its own lamp outside
    l = W.light('WinL', (3.05, 2.2, 1.75), 60, '#fff2d0', .35)
    for f, p, c in ((-2, 26, '#fff2d0'), (5, 26, '#fff2d0'), (12, 24, '#b86a34'), (19, 22, '#c87a40'), (F + 4, 22, '#c87a40')): Q5.key_light(l, f, p, c)
    for q in range(3):
        L = bpy.data.objects[f'CabL{q}']
        for f, p in ((-2, 130), (7, 130), (15, 62), (F + 4, 62)): Q5.key_light(L, f, p)
    W.face_light((1.2, 1.5, 1.9), 26); Q5.spot('EyeL', (4.2, 2.0, 4.0), E1, 30000, '#ffe8c8', 70, .8)
    cam = T.camera(*path(1)[:2], 32)
    for f in range(1, F + 3, 2): l_, t, le = path(f); T.cam_key(cam, f, l_, t, lens=le)
    W.finish(); A.render_block(s, mode, KEYF, __file__)
