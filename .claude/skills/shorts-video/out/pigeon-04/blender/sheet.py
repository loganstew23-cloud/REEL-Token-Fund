"""lead's look test: 0 cast row, 1 statue close, 2 birds, 3 props, 4 jail, 5 hall, 6 square"""
import world as W; from world import *
def draw(t):
    if t == 0:
        for i, w in enumerate(('cop', 'auntie', 'tank', 'sculptor')): put(w, lambda F: person(F, w, hat=dict(cop=police_cap, auntie=church_hat).get(w), st=.35), -1.35 + .9 * i, 4.2, 0, -90 + 12, .0125 if w == 'tank' else .01)
        for i, w in enumerate(('teen', 'tourist', 'gran')): put(w, lambda F: person(F, w, hat=beanie if w == 'teen' else None, st=.35), -.9 + .9 * i, 3.0, -.9, -90 + 12)
    if t == 1:
        def f(F): o = statue(F, st=.2, wipe=[((8, 2, 3.5), (5, 5, 3))], smile=.2, open=.5); splat(F, o['head'], head_field(WHO['stoneman']), (8, -2.6, 4.8), r=1.8)
        base(0, 3); put('man', f, 0, 3, .45, -80)
    if t == 2:
        put('hero', lambda F: mayor(F), -.42, 1.5, 0, -50); put('kev', lambda F: kevin(F, open=.4), .30, 1.6, 0, -120, cast=KEVIN); put('m2', lambda F: mayor(F, painted=1, wipe=[((.45, -.6, .2), (.62, .5, .5))]), -.35, 1.75, .5, -50); put('cat', lambda F: cat(F, dogpose('cat', 'sit')), .35, 1.9, .5, -110)
    if t == 3:
        put('nb', lambda F: (notebook(F, Tr(0, 0, 40) @ Ry(-60), turn=.4), pencil(F, (0, 14, 42), (4, 22, 50)), ticket(F, Tr(0, 28, 50))), -.1, 1.2, .1, -90); put('tray', lambda F: tray(F, Tr(0, 0, 0) @ Ry(25)), .0, 1.4, .25, -90); put('pic', lambda F: bird_picture(F, np.eye(4)), .42, 2.0, .95, -100); put('us', lambda F: ugly_statue(F, np.eye(4)), -.42, 1.9, .75, -60); put('c', lambda F: (cushion(F, (0, 0, 0)), candle(F, (0, 50, 0))), 0, 2, .0, -90)
    if t == 4: put('bars', lambda F: bars(F, 260), 0, 1.35, 0, -90); put('bunk', lambda F: bunk(F), .0, 3.2, 0, 180 + 90); put('hero', lambda F: hero(F), .15, 1.7, 0, -60)
    if t == 5: put('pod', lambda F: podium(F), 0, 2.4, 0, -90); put('hero', lambda F: mayor(F), 0, 2.45, 1.0, -70)
    if t == 6: base(0, 3); put('man', lambda F: statue(F), 0, 3, .45, -90); stroll(1, 'cop', -1.4, 4.5, 0, hat=police_cap); stander(1, 'auntie', 1.3, 4.6, -100, hat=church_hat)
def cam(t):
    if t in (0, 6): aim((0, -.5, 1.3), (0, 3, 1.0 if t == 0 else 1.25), 33)
    if t == 1: aim((0, -.4, 1.75), (0, 3, 2.02), 125)
    if t == 2: aim((0, -.4, .9), (0, 1.6, .55), 50)
    if t == 3: aim((0, -.4, 1.1), (0, 1.6, .6), 42)
    if t in (4, 5): aim((0, -.7, 1.1), (0, 2.2, 1.0), 33)
if __name__ == '__main__': W.run(95, draw, cam, place=os.environ.get('PL', 'square'))
