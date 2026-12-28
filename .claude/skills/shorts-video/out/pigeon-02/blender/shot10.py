"""10: so the flock can find his dumb ass (.4-1.5) in a storm (1.8)   (what the pigeon imagines: the boy is a lighthouse)"""
import world as W; from world import *
import kit_p2 as K
from kit_q2 import bird3, glow
from kit_q6 import COUS
C, A, L = (0, -.85, 1.35), (0, 2.6, 1.69), 90
H, X, Y = 1.70, -.02, 2.6; LAND = 1.28; GOLD = (1, .72, .22)
def props(): K.tint_world((.30, .42, .66)); lamp('fill', (-1.0, .4, 2.9), (X, Y, 1.9), 26, .8, (.62, .74, 1)); lamp('rim', (1.6, 4.2, 3.0), (X, Y, 1.5), 60, .8, (.45, .62, 1)); d = bpy.data.lights.new('bl', 'POINT'); d.color = (1, .75, .35); d.shadow_soft_size = .06; bpy.context.scene.collection.objects.link(bpy.data.objects.new('bl', d))
def flash(t): return max(pop(t, 1.80, .03, .03, .10), .9 * pop(t, 2.0, .03, .05, .45))
def draw(t):
    fl = flash(t); n = bpy.context.scene.world.node_tree.nodes; n['Background'].inputs[1].default_value = .34 + 1.7 * fl; l = bpy.data.lights['sun']; l.color = (.6, .72, 1); l.energy = .5 + 5 * fl
    hit = pop(t, LAND, .06, .02, .3); nod = max(0, wave(t, 1.9, .1)); P = dict(bob=2 + 2.5 * hit, lean=-2, head=-4 + 5 * nod + 6 * hit)
    HD = chain(T(0, -48 + P['bob']), Rot(P['lean']), T(.4, -34.5), Rot(P['head']), S(1.16)); w = lambda a, b: K.pt(HD, X, Y, H, a, b); up = snap(t, 1.42)
    person('boy', X, Y, H, over=K.bolt_cut(1, -9, '#ffe9a0'), smile=1 - .8 * hit, mouth=.3 + .2 * nod, brow=.6 + .5 * hit, lid=blink(t, .9), gaze=(.9 - .5 * up, -1.0 * up), armF=-8, elbF=-46, armB=-4, elbB=-46, breath=wave(t, .5), **P, **foot('F', 7, 0, P['bob']), **foot('B', -7, 0, P['bob']))
    yb = K.front('boy') + .02; pu = .85 + .15 * wave(t, 2.2); bx, bz = w(-2.4, -11.4)
    pts = [w(a - 1.1, b + .2) for a, b in K.BOLT]; glow('blt', [pts], (0, yb - .03, 0), (1, .80, .34), 7 * pu); K.halo('hal', (bx, yb - .05, bz), .34 + .03 * pu, GOLD, 1.0 * pu); 
    lo = bpy.data.objects['bl']; lo.data.energy = 7 * pu; lo.location = (bx - .10, yb - .22, bz)
    th = 200 - 230 * t
    for j in (0, 180): K.beam('bm%d' % j, (bx, yb - .05 if math.sin(math.radians(th + j)) < .2 else Y + .25, bz), th + j, 1.5, .20, GOLD, .75)
    cx, cz = w(.6, -17.4)
    for j in range(6):                                                                        # the flock flies round the light
        a = math.radians(60 * j + 215 * t + 20); R1, R2 = .47, .42; px, py = X + R1 * math.cos(a), Y - .05 + R2 * math.sin(a); pz = 1.80 + .08 * math.sin(a) + .03 * wave(t, 1.1, j * .3) + .15 * (j % 2); yw = math.degrees(math.atan2(R2 * math.cos(a), -R1 * math.sin(a))); fp = -34 + 46 * wave(t, 5, j * .17); hd = -14; bob = 0
        if j == 1:                                                                            # one lands on his head and sits
            q = ease((t - LAND + .40) / .40); px += (cx - .02 - px) * q; py += (Y - .12 - py) * q; pz += (cz - pz) * q + .10 * math.sin(math.pi * q); yw = yw % 360; yw += (360 - yw if yw > 180 else -yw) * q; fp = fp * (1 - ease((t - LAND) / .12)); hd = -14 * (1 - q) - 8 * snap(t, 1.5) + 14 * snap(t, 1.95)
        bird3(px, py, pz, yw, turn=(-60 * snap(t, 1.62)) if j == 1 else 0, s=.27, key='fl%d' % j, cast=COUS[j][0], flap=fp, rot=0 if j == 1 and t > LAND else 16, head=hd, lid=.32, bob=bob)
    K.rain(t)
    if fl > .05:                                                                              # lightning in the sky
        rr = np.random.RandomState(4); x, z = .55, 4.6; Pp = [(x, z)]
        for j in range(9): x += rr.uniform(-.24, .16); z -= .22; Pp.append((x, z))
        q = [(a - .035 * (1 - j / 11), b) for j, (a, b) in enumerate(Pp)] + [(a + .035 * (1 - j / 11), b) for j, (a, b) in reversed(list(enumerate(Pp)))]; glow('sky', [q], (0, 5.5, 0), (.75, .85, 1), 9 * fl)
def cam(t): k = t / 2.58; aim((C[0] + .10 * k, C[1] + .22 * k, C[2]), A, L, 3.4 - .2 * k, 8)
if __name__ == '__main__': W.run(10, draw, cam, place='roof', props=props)
