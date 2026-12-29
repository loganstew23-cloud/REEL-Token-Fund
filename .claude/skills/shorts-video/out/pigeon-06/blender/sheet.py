"""look tests: PL=a..f sheet.py -- still PCT SPP t"""
import os; from world import *; import world as W; P = os.environ.get('PL', 'a')
def a(t):
    court(); judge(t, open=.4, hands=((40, 20, 63), (44, -20, 92)), f=lambda F, o: hammer(F, Tr(*o['hold'][1]) @ Rz(20) @ Ry(-35)))
    put('blk', lambda F: block(F, (0, 0, 0)), .24, BY - .02, 1.58); sitter(t, 'typist', -1.62, BY - .30, -90, f=lambda F, o: nails(F, o), hands=((26, 8, 80), (26, -8, 80))); put('ty', lambda F: typer(F, (0, 0, 74), t, .5), -1.62, BY - .75, 0, -90)
    put('hero', lambda F: hero(F, .5, open=.4, st=.06), 1.62, BY - .82, .935, -80)
def b(t): jury(t); put('hero', lambda F: hero(F, .5, open=.2, st=.06), .5, 2.30, .845, -80)
def c(t):
    stander(t, 'blue', -.75, 2.2, -60, st=.3, open=.8); stander(t, 'orange', 0, 2.3, -110, st=.3, open=.9); stander(t, 'tony', .85, 2.5, -95, st=.3, f=lambda F, o: tears(F, o['head'], t, 1.2)); stander(t, 'bailiff', 1.7, 3.0, -100, st=.3)
def d(t):
    sill_(); court(y=4.9); judge(t, y=4.9, open=.5, up=.3, hands=((40, 20, 63), (44, -20, 104)), f=lambda F, o: hammer(F, Tr(*o['hold'][1]) @ Rz(20) @ Ry(-55)))
    def h(F): o = hero(F, .5, open=.8, st=.045, head=(6, -3, 0)); crumbs(F, o['body'])
    put('hero', h, -.17, .98, 1.22, -78); put('bag', lambda F: breadbag(F, (0, 0, 0), .8), .16, 1.08, 1.22, -60)
def e(t):
    court(); put('hero', lambda F: bird_robe(F, hero(F, .6, open=.5, st=.05, z=10), s=.6), 0, BY + .10, 1.58, -88)
def f(t):
    sill_(); put('kevin', lambda F: hero(F, .55, chain=True, puff=1.12, st=.05), -.20, .98, 1.22, -70, cast=KEVIN); put('wife', lambda F: bow(F, hero(F, .42, st=.05, lid=.2)['head']), .18, .98, 1.22, -110, cast=(1.45, 1.4, 1.38)); court(y=4.9)
CAM = dict(a=((0, -.55, 1.55), (0, 3.2, 1.42), 30), b=((0, -.5, 1.5), (0, 3.0, 1.0), 30), c=((0, -.6, 1.4), (.35, 2.4, 1.1), 32), d=((.02, -.25, 1.62), (0, 1.2, 1.50), 42), e=((0, .5, 1.75), (0, 3.1, 1.85), 50), f=((.02, -.25, 1.62), (0, 1.2, 1.48), 42))
def cam(t): l, at, mm = CAM[P]; aim(l, at, mm, None)
W.run({'a': 91, 'b': 92, 'c': 93, 'd': 94, 'e': 95, 'f': 96}[P], globals()[P], cam, place='room' if P in 'bc' else 'bench', yaw=float(os.environ['YAW']) if 'YAW' in os.environ else None)
