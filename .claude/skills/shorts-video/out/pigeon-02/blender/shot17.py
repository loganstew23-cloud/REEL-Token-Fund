"""17: But the barber (.15)? He on some bullshit (1.2-1.7)"""
import world as W; from world import *
import kit_p4 as K4, kit_q6 as P6
BX, BY, HB = -.22, 2.75, K4.HB; MX, MY, PO = -.10, 4.62, .27                              # pigeon in the mirror
def draw(t):
    look = snap(t, .42, .14); rub = 1 - ease((t - .40) / .1) + ease((t - 1.02) / .2); w = wave(t, 1.9) * rub; br = wave(t, .45); lean = 7 + 1.2 * br - 5 * look
    P = (17.4, -20 + .4 * br); a, e = K4.bhand(*P); up_ = 8.5 + 2.6 * w; buzz = 1.24 < t < 1.72                  # front fist holds the clippers upright, the far hand rubs their teeth with a rag
    b, f = K4.bhand(P[0] + 3.4, P[1] - up_ + 1.6, back=True); sk = FK.WHO['barber']['skin']
    def rag(F, M_):
        B = chain(np.array([[-1, 0, 0], [0, 1, 0], [0, 0, 1.0]]), T(0, -46), Rot(lean)); m = chain(B, T(P[0] + .8, P[1] - 1), Rot(188), S(1.35))
        clippers(F, m, .9 * (int(t * 24) % 2) * buzz)
        for j in range(3): F.draw(M('fing17', [(-2.6, -.8), (1.6, -.9), (2.3, 0), (1.6, .8), (-2.6, .8)], mix(sk, '#ffffff', .06), puff=1.0, rings=2), chain(B, T(P[0] + 1.0, P[1] - .9 + 1.7 * j), Rot(-6)))
        F.draw(M('rag17', [(-4, -2), (-1, -3.4), (3.6, -2.6), (4.4, 1), (3.4, 6), (4.4, 9.6), (.6, 7.4), (-2.6, 10), (-3.2, 5), (-4.6, 2)], lambda x, y: mix('#ffffff', '#9fc3e8', min(1, max(0, (y + 3) / 13))), puff=1.2, rings=2, seed=3), chain(B, T(P[0] + 3.0, P[1] - up_), Rot(-20 + 12 * w), S(.62)))
    K4.man('barber', BX, BY, HB, key='wipe', flip=True, turn=1 - 2 * look, mid=apron, extra=rag, over=comb_ear, push=3, lean=lean, bob=2, head=10 - 12 * look - 2 * pop(t, 1.24, .12, .4, .2), armF=a, elbF=e, armB=b, elbB=f, gaze=(1 - .75 * look, .7 - .6 * look), lid=.12 * look + .8 * blink(t, .95), smile=.2 + .2 * ease((t - 1.2) / .2), brow=.1 + 1.0 * pop(t, 1.24, .12, .8, .2), mouth=.05, breath=br, **foot('F', 7, 0, 2), **foot('B', -9, 0, 2))
    up = .28 * ease(t / .6) + .30 * ease((t - .75) / .5) - .03 * pop(t, 1.95, .1, .1, .1); tn = 1 - 1.8 * snap(t, 1.9) if t < 2.2 else -.8
    P6.fowl(MX + PO, MY, -.04 + up, .80, key='mirror', only='head', turn=1, flip=True, head=4 - 10 * snap(t, 1.35) + 6 * snap(t, 1.75), gaze=(1, .1), lid=.30 + .26 * snap(t, 1.3) + .5 * blink(t, 1.05))
def cam(t): k = t / 2.42; aim((.50, -.35 + .22 * k, .86), (-.19, 2.75, 1.41), 96, 3.05, 9)
def props():
    shop(sill_=False, chair_=False); box('refl', (MX, MY - .10, 1.125), (.80, .10, .05), '#e9e2d2', bev=.01); box('refl2', (MX, MY - .09, 1.02), (.78, .06, .16), '#a5503a', bev=.01); bpy.data.objects['key'].data.energy = 6
    lamp('warm', (1.6, .9, 2.1), (BX, BY, 1.6), 62, .35, (1, .78, .5)); lamp('cool', (-1.8, 3.6, 2.4), (BX, BY, 1.5), 40, .5, (.45, .6, 1)); lamp('mir', (.9, 3.5, 2.0), (MX - .3, MY, 1.4), 9, .3, (1, .9, .8))
    for n in ('warm', 'cool', 'mir', 'key'): bpy.data.objects[n].visible_glossy = False
if __name__ == '__main__': W.run(17, draw, cam, props=props, strength=.17, sun=(.2, 62, -38))
