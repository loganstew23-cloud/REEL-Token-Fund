"""Shot 10: Wolf use the bathroom (.6), she pick it up (1.6), and take it home (2.4)"""
import world as W; from world import *; from kit_q3 import *
CUT = .98; Y = 3.0; LX = .60; K = LH / 100; GO = 2.2; primed = [0]
def draw(t):
    if not primed[0]: primed[0] = 1; draw(1.95)
    b = t >= CUT
    # ---- lady: waits, bends, grabs, holds it far away, marches off
    dn = ease((t - .92) / .42) * (1 - ease((t - 1.52) / .36)); up = ease((t - 1.52) / .36); w = max(0, t - GO); v = .62; ph = .06 + w * v / (4 * 9 * K); kw = ease(w / .2); x = LX - .22 * up - max(0, w - .08) * v
    st = dict(foot('F', 9, 0, 3 + 13 * dn), **foot('B', -9, 0, 3 + 13 * dn, 12 * dn), bob=3 + 13 * dn); P = blend(st, {n: a for n, a in step(ph, 9, 5).items() if n[:3] in ('leg', 'kne', 'ank', 'bob')}, kw)
    yuck = pop(t, 1.74, .12, .5, .3); lean = 3 + 80 * dn - 13 * up * (1 - .45 * kw) + 1.5 * wave(t, 1.4) * (1 - dn); P['lean'] = lean; bob = P['bob']
    hx, hy = 22 + 3 * wave(t, 1.1), 52
    if dn > 0 or up > 0:
        a = ease((t - .92) / .42); gx, gy = LX / K, 15.5; hx, hy = lerp(hx, gx, a), lerp(hy, gy + 8 * (1 - a), a); hx, hy = lerp(hx, 29, up), lerp(hy, 74 + 2 * wave(t, 1.8), up)
    P.update(reach(hx, hy, lean, bob)); P.update(reach(lerp(16, 8, up) + 6 * dn, lerp(56, 46, up) - 20 * dn, lean, bob, back=True)); P['wrF'] = 0
    P.update(head=-34 * dn - 16 * up + 8 * (1 - up) * (1 - dn) + 5 * wave(t, 3.2) * yuck, brow=lerp(.9, -1, dn) if up < .5 else 1.3, smile=-1, mouth=.1 + .55 * yuck + .25 * dn, lid=.35 * up * (1 - yuck) + .1, gaze=(1.2, .9), eye=1.1, blush=.3 + .5 * up); hold = {}
    def ex(F, H):
        hold['p'] = wpt(F, (backhand('lady', P, True) @ [0, 0, 1])[:2], (x, Y, 0), LH, z=F.t[0][..., 2].max()); hold['h'] = H; bag(F, H, 1 if t > 1.46 else 0, 7 * wave(t, 1.3) * up)
    person('lady', x, Y, LH, flip=True, extra=ex, **P)
    if t <= 1.46: G = Fig('lumpg'); s = ease((t - .5) / .12); s and (lump(G, S(.001 + 1.12 * s, .001 + 1.12 * s * (1 + .35 * wave(t, 4) * math.exp(-(t - .5) * 8)))), G.build('lump', (0, Y - .06, 0), LH))
    # ---- dog: strains, relief, two kicks, stands like a statue, struts off like the boss
    str_ = 1 - ease((t - .54) / .16); sh = wave(t, 11) * str_; stp = ease((t - .7) / .25); w2 = max(0, t - 2.15); go = ease(w2 / .15); dx = -.235 - .13 * stp - .60 * max(0, w2 - .05)
    c = dog(dx + .003 * sh, Y - .05, rear=4.6 * (1 - stp), pitch=8 * (1 - stp) + 5 * stp, feet=((3.4 * (1 - stp) + 0, 0, 3.4 * (1 - stp), 0)), run=w2 * 2.3, amp=5 * go, head=lerp(6 + 3 * sh, 20 + 5 * wave(t, 2.3) * go, 1 - str_), lid=lerp(.02, .55, 1 - str_) if t > .08 else .02, brow=lerp(1.6, .2, 1 - str_), gaze=(lerp(-.9, .5, 1 - str_), -.4 * str_), mouth=.05 + (.55 + .2 * wave(t, 3)) * (1 - str_), tail=lerp(-26 + 6 * sh, 14 * wave(t, 4), 1 - str_), breath=1.5 * wave(t, 1.6))
    leash(hold['p'], c, .10 + .10 * dn - .05 * go)
    if up > .2:                                                          # smell lines + a fly
        q = wpt(None, (hold['h'] @ [0, 1.5, 1])[:2], (x, Y, 0), LH, z=8)
        for i, o in enumerate((-.045, .035)):
            z0 = q[2] + .035 + .03 * i; N = 9; r = .0045 * ease((up - .2) / .5); L = [(q[0] + o + .014 * math.sin(j * 1.1 - t * 9 + i), q[1] - .05, z0 + .016 * j) for j in range(N)]; [rod('sm', L[j], L[j + 1], r, (.35, .55, .08)) for j in range(N - 1)]
def cam(t):
    if t < CUT: aim((.10, .1, .62), (-.17 - .02 * t, Y, .30), 108 + 6 * t, Y - .1, 3.2)
    else: u = max(0, t - 2.15) ** 2 / (max(0, t - 2.15) + .15) / .72; aim((.12, 0, 1.25), (.12 - .48 * u, Y, .70 + .05 * ease((t - 1.5) / .4)), 72, Y - .05, 3.5)
if __name__ == '__main__': W.run(10, draw, cam)
