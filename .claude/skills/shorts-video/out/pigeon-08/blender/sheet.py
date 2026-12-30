"""look tests: PL=a..f sheet.py -- still PCT SPP t"""
import os; from world import *; import world as W; P = os.environ.get('PL', 'a')
def a(t): heaven(); desk_(); tvs(t); world_(t, .95, 2.5, 1.15, 34); put('hero', lambda F: hero8(F, .5, open=.6, st=.05), 0, 2.2, DTOP, -88); put('rb', lambda F: redbutton(F), .55, 2.1, DTOP, -90)
def b(t):
    heaven(); chair_(-.9, 3.4)
    def g(F): o = person(F, 'god', st=.26, smile=.8, hands=((32, 14, 120), None), head=(0, 0, 0)); extra(F, 'god', o, 1); godhalo(F, o['head'])
    put('god', g, -.35, 2.4, 0, -90, k=.011)
    def h(F): o = person(F, 'god', st=.26, smile=.8, hands=(None, (20, -26, 62)), hat=strawhat); extra(F, 'god', o); sunglasses(F, o['head'], .0); suitcase(F, Tr(*o['hold'][1]))
    put('god2', h, .45, 2.4, 0, -94, k=.011)
def c(t): stander(t, 'gary', -.45, 2.4, -90, st=.28, smile=-.7, brow=-1, f=lambda F, o: briefcase(F, Tr(*o['wrist'][0]) @ Rz(90))); flyer_(t, 'gran', .5, 3.2, 1.1, -100); flyer_(t, 'cop', -.9, 4.4, 2.0, -70, p=.3); flyer_(t, 'jogger', 1.2, 5.5, 2.6, -110, p=.6)
def d(t):
    heaven()
    for i in range(7): put('ph%d' % i, lambda F: phone(F, (0, 0, 0), ('#ff2a22', '#18a08a', '#ffd24a', '#2f63e0', '#ff7ab0', '#23242e', '#ffffff')[i], jump=1.2 * (i % 2)), -.66 + .22 * i, 2.0 + .12 * (i % 2), DTOP, -90)
    desk_(); put('cow', lambda F: cow(F, np.eye(4), t, turn=-30, legs=14), .3, 4.0, 1.4, -160); put('moon', lambda F: moon(F, (0, 0, 0), 80), -1.8, 7, 3.2, -80); put('pig', lambda F: hero8(F, .5, st=.06), 0, 2.4, DTOP, -80)
def e(t): heaven(); world_(t, 0, 2.6, 1.1, 75, soup=1); put('hero', lambda F: hero8(F, .5, roll=6, wings=(20, 20), st=.05), 0, 2.6, 1.84, -80)
def f(t):
    put('bs', busstop, .2, 5.0, 0, -90); stander(t, 'girl', -.55, 2.4, -85, st=.28, smile=.8); stander(t, 'brain', .15, 2.6, -95, st=.3); put('sg', lambda F: stopsign(F, Tr(0, 0, 190)), .75, 2.8, 0, -90)
    def g(F): o = person(F, 'gary', st=.32, smile=1, open=.6, hands=((10, 50, 110), (10, -50, 110))); extra(F, 'gary', o); wings(F, o['torso'], 3.2, .2)
    put('gw', g, -.2, 6.4, 1.6, -90)
CAM = dict(a=((.05, .2, 1.45), (.1, 2.4, 1.22), 30), b=((0, -.6, 1.4), (0, 2.6, 1.1), 34), c=((0, -.5, 1.4), (0, 2.8, 1.35), 30), d=((0, -.3, 1.5), (0, 2.6, 1.35), 28), e=((0, .1, 1.9), (0, 2.6, 1.6), 32), f=((0, -.6, 1.5), (0, 3, 1.4), 28))
PLC = dict(a='cloud', b='cloud', c='street', d='cloud', e='cloud', f='street')
def cam(t): l, at, mm = CAM[P]; aim(l, at, mm, None)
W.run({'a': 91, 'b': 92, 'c': 93, 'd': 94, 'e': 95, 'f': 96}[P], globals()[P], cam, place=PLC[P])
