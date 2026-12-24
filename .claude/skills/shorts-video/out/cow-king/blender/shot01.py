"""SHOT 01 (0-3.47 s, F42): If@1 a@3 cow@5 was@9 elected@11 king@17 of@19 the@21 sky,@24 would@31 you@34 bow?@36
HOOK: my pastel street by the sea; a colossal brown cow in a gold crown sits on a meadow in the sky. The whole street drops to its knees in a wave (8-20), I am the only one standing; I look at them, up at him, then at you.
SHOT 15 uses the same set-up: import `path` and `street` from here.
usage: /opt/bpy/bin/python shot01.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
F = 42; KEYF = dict(a=2, b=19, c=40); KING = (4, 262, 84); KH = 172
def path(f):
    """One slow push-in along the street, rising a little towards the king."""
    t = W.sm(-6, F + 6, f); return Vector((.55, -6.2, 1.30)).lerp(Vector((.35, -4.3, 1.75)), t), Vector((.1, 20, 7.6)).lerp(Vector((.2, 20, 9.3)), t), 22 + 1.0 * t
def street(F):
    """Town, king and sky meadows as in shot 1. Returns the king."""
    W.town(F); k, m = W.king_seat(KING, KH, 104); W.meadows([p for p in W.MEADOWS if abs(p[0]) > 140]); k.live(F, blinks=(27,)); return k
BOW = [(-2.35, .9, 0), (2.45, .4, 1), (-1.75, 3.6, 2), (2.05, 3.3, 3), (-2.9, 6.2, 4), (1.35, 6.3, 5), (3.0, 7.6, 6), (-1.3, 7.7, 7), (-2.6, 10.2, 8), (.4, 9.8, 9), (2.2, 11.3, 10), (-.9, 12.6, 12), (-2.4, 14.6, 13), (1.2, 14.8, 14), (3.0, 16.0, 15), (-1.0, 18.0, 16), (1.9, 19.0, 17)]
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
    s = W.setup('day', spp, pct); T.anim_setup(F); k = street(F)
    k.head_to(-2, 14, 4, 0); k.head_to(10, 15, 3, 0); k.head_to(22, 23, -1, -3); k.head_to(F + 4, 21, 0, -3); k.look(1, 0, -.2); k.look(16, 0, -.2); k.look(21, .1, -.75); k.look(F + 4, .1, -.75); k.jaw_to(1, 0)
    # ---- the street kneels, near ones first
    for n, (x, y, i) in enumerate(BOW):
        c = W.folk(i, f'fk{n}'); f0 = 4 + int(y * .55); rz = 180 + (n % 3 - 1) * 6; p = (x, y, 0)
        A.plant(c, -2, p, rz, 'stand', 'open', head=(-24, 0, 0)); A.plant(c, f0, p, rz, 'stand', None, head=(-22, 0, 0)); W.bow(c, f0 + 5, p, rz, .15); W.bow(c, f0 + 10, p, rz, 1.0, 'flat'); W.bow(c, f0 + 13, p, rz, .94); W.bow(c, F + 4, p, rz, 1.0)
    # ---- me: arms crossed look, the only one upright
    m = W.me(); P0 = (-.14, 1.35, 0); X = dict(la=(6, 10), ra=(6, 10), le=10, re=10)
    A.plant(m, -2, P0, 150, 'stand', 'open', head=(-20, 0, 0), **X); A.plant(m, 10, P0, 150, 'stand', None, head=(-20, 4, 0), **X)
    A.plant(m, 16, P0, 95, 'stand', 'flat', head=(6, 18, 0), **X); A.plant(m, 22, P0, 92, 'stand', None, head=(8, 6, 0), **X)
    H = W.FOLD
    A.plant(m, 29, P0, 24, 'stand', None, head=(-2, -6, 0), **X); A.plant(m, 34, P0, 14, 'stand', 'smirk', head=(-6, 4, 5), **H); A.plant(m, 38, P0, 12, 'stand', None, head=(-4, 6, 7), **H); A.plant(m, F + 3, P0, 12, 'stand', None, head=(-5, 6, 7), **H)
    m.gaze(1, 0, .4); m.gaze(12, 0, .4); m.gaze(14, .8, -.4); m.gaze(24, .6, -.4); m.gaze(27, 0, 0)
    W.face_light((.9, -1.0, 2.3), 45)
    cam = T.camera(*path(1)[:2], 22)
    for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
    W.finish(); A.render_block(s, mode, KEYF, __file__)
