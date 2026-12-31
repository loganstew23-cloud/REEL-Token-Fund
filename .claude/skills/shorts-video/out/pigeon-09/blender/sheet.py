"""look tests: PL=a..  sheet.py -- still PCT SPP t"""
import os; from world import *; import world as W; P = os.environ.get('PL', 'a')
def a(t): put('hawk', lambda F: hawk(F, 1.0, hip=(0, 0, 58), open=.0, st=.06), -.55, 2.6, 0, -90); put('h2', lambda F: (lambda o: (knife(F, o['hold'][0], 1.5), fork_(F, o['hold'][1], 1.5), bib(F, o)))(hawk(F, 1.0, hands=((44, 24, 88), (44, -24, 88)), open=.5, lid=.05, brow=-1, pup=.3)), .5, 2.6, 0, -90)
def b(t): put('hd', lambda F: hawk(F, 1.0, hip=(0, 0, 58), lid=.22), 0, 1.6, 0, -62)
def c(t):
    put('let', lambda F: lettuce(F, 46), -.1, 2.5, .6, -90); put('duck', lambda F: duck(F, .5), -.1, 2.5, .64, -90); put('or', lambda F: orange(F, (0, 0, 9)), .35, 2.3, .66, -80); put('pl', lambda F: plank(F), .75, 2.4, .6, -90)
    put('cell', lambda F: cell(F), -.95, 2.9, 0, -80); put('dbag', lambda F: dbag(F, flap=70), .75, 2.9, 1.25, -60)
def d(t):
    put('mo', lambda F: moped(F), -.35, 2.2, .3, -50)
    def g(F): o = pigeon(F, .5, chain=True, puff=1.12); helmet(F, o['head'])
    put('kev', g, .5, 2.2, .3, -70, cast=KEVIN)
    def h(F): o = pigeon(F, .5, lid=.2); i = len(F.P); bonnet(F, o['head'])
    put('den', h, .5, 2.6, 1.0, -70); put('he', lambda F: bowtie(F, hero(F, .5)), -.4, 2.6, 1.0, -80); put('ph', lambda F: fone(F, k=1.6, pic='hero'), .05, 1.9, .95, -80)
def e(t): put('ta', lambda F: rtable(F), 0, 2.4); put('ch', lambda F: rchair(F), .8, 2.8, 0, -120); put('di', lambda F: (dish(F, (20, 0, 78)), knife(F, Tr(20, 22, 92)), fork_(F, Tr(20, -22, 94)), glass(F, (0, 22, 78)), rosevase(F, (-20, -18, 78)), candle(F, (-14, 14, 78), t), butter(F, (28, -30, 78)), menu(F, Tr(-6, -34, 78)), cloche(F, (-30, 0, 78)), star9(F, Tr(0, 0, 140))), 0, 2.4, 0, -90); put('gd', gdoor, -.9, 4.6, 0, 90)
def f(t): home(); put('den', lambda F: denise(F, open=.8, wings=(20, 20)), .1, 2.28, HZ - .10, -110); put('he', lambda F: hero(F, .5), -.35, 2.3, HZ + .0, -60)
def g(t): appland(t, f=lambda F: (lambda o: 0)(hawk(F, .62, hip=(0, 0, 58), legs=0))); put('fp', lambda F: flatpic(F), .95, 2.5, .3, -100); put('duck', lambda F: (lettuce(F, 46), F.__setattr__('M', Tr(0, 0, 5)), duck(F, .5, wink=1)), -1.0, 2.6, .5, -90)
CAM = dict(a=((0, -.1, 1.5), (0, 2.6, .95), 34), b=((0, 0, 1.55), (0, 1.6, 1.42), 60), c=((0, 0, 1.5), (0, 2.6, .95), 32), d=((0, 0, 1.4), (0, 2.3, .8), 38), f=((0, .4, 3.0), (0, 2.4, 2.8), 45), g=((0, -.4, 1.4), (0, 2.6, .9), 34), e=((0, 0, 1.6), (0, 2.5, 1.0), 36))
def cam(t): l, at, mm = CAM[P]; aim(l, at, mm, None)
W.run(91 + 'abcdefg'.index(P), globals()[P], cam, place='cloud' if P in 'fg' else 'resto')
