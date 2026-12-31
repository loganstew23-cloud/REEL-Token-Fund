"""01: I lied on my profile (T0 0). LOOK of the film. Hero in his bow tie on the restaurant table yells at us; behind him the giant hawk lady waits in her bib with knife and fork and licks her beak; far back the driver in the closed helmet (KEVIN) stands on his bag. Shot 49 ends on this picture at t = 0 (look_cam, office, her, bird)"""
from world import *
T0 = 0; HERO = (-.13, 1.90, TOP)
def look_cam(t): k = t / 1.42; aim((.05 - .03 * k, .30 + .10 * k, 1.28), (.03, 2.2, 1.245), 57 + 3 * k, 1.75, 9)
def office(t): dinner(t, vase=0, men=0); guests(t, ((1.45, 5.0, 1),)); courier(t, -1.04, 4.6, .30)
def her(t): return lady(t, bib_=1, fork=1, x=.20, y=2.82, s=1.12, hands=((36, 36, 108), (32, -48, 122)), head=(-9 + 4 * wave(t, .5), 13, 4 * wave(t, .4)), gaze=(-.2, -.7), brow=-.7, lid=.12, pup=.34, open=.22 + .16 * wave(t, .9))
def bird(t, m): j = snap(t, .10, .10) * (1 - snap(t, 1.18, .14)); return dict(pitch=-3 - 6 * m, head=(2 - 24 * snap(t, .44) + 26 * snap(t, .76), 2 - 8 * m, 0), hx=(0, 2 * m), wings=(-55 + 78 * j, -55 + 78 * j) if j > .02 else None, lid=.36 - .32 * snap(t, .08), st=.045, open=m, puff=1 + .03 * m)
def draw(t):
    office(t); her(t); put('hero', lambda F: bowtie(F, hero(F, .5, **bird(t, talk(T0 + t)['open']))), *HERO, -84)
if __name__ == '__main__': import world as W; W.run(1, draw, look_cam)
