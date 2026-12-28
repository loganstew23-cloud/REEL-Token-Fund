"""04: Bro, I don't even KNOW you! Pigeon's face close while he runs, the white fur mountain right behind"""
import world as W; from kit_r1 import *
T0 = 7.8333; R = 1.12; V = 1.5
def th(t): return -62 + math.degrees(V * t / R)
def draw(t):
    a = math.radians(th(t)); o = talk(T0 + t)['open']; know = snap(t, .98); turn = -72 - 72 * snap(t, .34) + 66 * know
    put('hero', lambda F: pigeon(F, .5, pitch=-7, head=(turn, 2 - 12 * snap(t, .34) + 12 * know - 7 * o, 7 * wave(t, 2.2) - 6 * know), wings=(20 + 26 * wave(t, 4.5), 8 + 22 * wave(t, 4.5)), lid=.12 - .14 * know + .9 * blink(t, .36, .98), gaze=(0, 0), st=.045, **prun(V * t / PST + .2), **talk(T0 + t)), R * math.sin(a), R * math.cos(a), 0, -th(t))
    b = math.radians(th(t) - 20 + 5 * ease(t / 1.6)); r = 1.95; ph = V * t * r / R / RUN * 1.1 + .15
    rundog(r * math.sin(b), r * math.cos(b), -math.degrees(b) - 8, ph, t, st=.28, k=.8, head=(-20 + 5 * wave(t, .7), 10, 5 * wave(ph, 1, .3)), lid=-.35, gaze=(-.2, -.5), wind=dict(side=-1, back=1, L_=14))
    man_bench(t, -4.6, 5.4, -50); sniffers(t, -.6, 6.0, 30); far_bull(t, 1.6, 5.6, -100); far_lady(t, 2.6, 7.6, 200); far_spotty(t, 4.0, 6.0, 100); far_poop(t, 6.4, 4.0, 200)
def cam(t): a = math.radians(th(t) + 1 + 1.5 * wave(t, .35)); aim((0, 0, .50), (R * math.sin(a), R * math.cos(a), .515), 90 + 14 * ease((t - .9) / .35), R - .05, 5)
if __name__ == '__main__': W.run(4, draw, cam)
