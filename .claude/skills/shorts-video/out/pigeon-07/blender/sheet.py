"""look tests: PL=a..f sheet.py -- still PCT SPP t"""
import os; from world import *; import world as W; P = os.environ.get('PL', 'a')
def a(t):
    floor(); back('win', 2.0, t, open_=1, n=3, w=520); kevindesk(t, .78, 1.55, -100)
    def h(F): o = hero(F, .5, open=.7, st=.05, head=(8, -3, 0)); wet(F, o, t, burst=.35); puddle(F, 20)
    put('hero', h, -.02, 1.86, .92, -88)
def b(t): floor(); back('wall', 5.4); cubes(t, 3.0, 3); cubes(t, 4.6, 3, seed=1); put('hero', lambda F: hero7(F, .5, st=.06), 0, 3.0, 1.15, -88)
def c(t):
    floor(); back('wall', 3.6)
    for i, w in enumerate(('hr', 'boss', 'chart', 'bigman')): stander(t, w, -1.05 + .7 * i, 2.6, -92, st=.3, p=.3 * i, smile=.8)
def d(t):
    floor(); back('win', 4.2, t); put('t', longtable, 0, 2.4, 0, 0); put('bd', lambda F: board(F, 1, .6), .9, 3.7, 0, -100); stander(t, 'water', -1.0, 3.0, -80, st=.3); put('wc', lambda F: cooler(F, t), -1.5, 3.2, 0, -80); put('hero', lambda F: hero7(F, .5, tie=1, st=.06), 0, 2.2, .75, -88); [stander(t, w, .2 + .55 * i, 3.3, -95, st=.3) for i, w in enumerate(('suit1', 'suit2'))]
def e(t): floor(); back('win', 3.6, t, n=3); side(1, 2.0, 'win', t); put('bd', bossdesk, 0, 2.2, 0, -90); put('sw', lambda F: swivel(F, 20, '#23242e', 1.2, 20), 0, 2.85, 0, -90); put('hero', lambda F: hero7(F, .5, tie=1, st=.06), 0, 2.85, .82, -88)
def f(t): floor(); back('wall', 3.0, band='#ff7a5c'); kevin(t, -.35, 1.8, .75, -80, s=.52, cup=1, st=.05); put('new', lambda F: hero(F, .5, st=.05, lid=.2), .35, 1.8, .75, -100, cast=NEW); put('ds', lambda F: desk(F, 200, 60), 0, 1.8, 0, -90)
CAM = dict(a=((.02, .30, 1.30), (.04, 1.9, 1.14), 40), b=((0, -.6, 1.9), (0, 3.2, .95), 30), c=((0, -.6, 1.4), (0, 2.6, 1.0), 34), d=((0, -.7, 1.7), (0, 2.8, .95), 28), e=((0, -.4, 1.5), (0, 2.5, 1.05), 34), f=((0, .3, 1.2), (0, 1.8, 1.0), 46))
def cam(t): l, at, mm = CAM[P]; aim(l, at, mm, None)
W.run({'a': 91, 'b': 92, 'c': 93, 'd': 94, 'e': 95, 'f': 96}[P], globals()[P], cam)
