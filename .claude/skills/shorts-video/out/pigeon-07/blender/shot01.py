"""01: I flew in a window to get out the rain (T0 0, 2.08 s). LOOK of the film. Soaked hero on the sill of the open window yells at us and shakes himself on 'rain' (1.68). Shot 37 ends on this picture at t = 0 with the new bird (look_cam, room, bird)"""
from world import *
T0 = 0; HERO = (-.10, 1.87, .92); RAIN = 1.50
def look_cam(t): k = t / 2.08; aim((.05 - .05 * k, .56 + .10 * k, 1.37 - .02 * k), (.04, 1.9, 1.165), 54 + 4 * k, 1.31, 7)
def room(t):
    """open window, Kevin small at his desk at the right (the clue), a plant at the left"""
    floor(); back('win', 2.0, t, open_=1, n=3, w=520); kevindesk(t, .27, 1.56, -100, h=69, s=.40)
    put('pl', lambda F: plant(F, 1.0), -.46, 1.62, .02)
def bird(t, m):
    """pose of the wet bird: at t = 0 he stands still, dripping, looks at us"""
    sh = clamp((t - RAIN) / .10) * (1 - ease((t - RAIN - .38) / .14)); w = sh * math.sin(2 * math.pi * 11 * t); j = snap(t, .28, .10) * (1 - snap(t, .62, .14))
    turn = 6 - 78 * snap(t, .50) + 78 * snap(t, .98) + 30 * w; return dict(pitch=-3 - 5 * m * (1 - sh) + 6 * sh, roll=13 * w, head=(turn, 3 - 7 * m, 16 * w), hx=(0, 1.8 * m), wings=(-58 + 78 * j + 40 * sh * abs(w), -58 + 78 * j + 40 * sh * abs(w)) if j > .02 or sh > .02 else None, lid=.36 - .30 * snap(t, .24) + .30 * snap(t, 1.0) + .9 * blink(t, .98) + .5 * sh, puff=1 + .13 * sh, st=.045, open=m)
def draw(t):
    room(t); m = talk(T0 + t)['open']
    def h(F): o = hero(F, .5, **bird(t, m)); wet(F, o, t, 14, burst=clamp((t - RAIN - .04) / .55) if t > RAIN + .04 else 0); puddle(F, 17 + 4 * t)
    put('hero', h, *HERO, -84)
if __name__ == '__main__': import world as W; W.run(1, draw, look_cam)
