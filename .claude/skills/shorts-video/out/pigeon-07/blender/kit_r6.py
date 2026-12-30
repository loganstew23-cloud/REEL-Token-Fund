"""kit r6: shots 32 to 37. newb = the dark red wet bird, bchair = big red boss chair"""
from world import *
RED = (1.75, .30, .22)                                                      # dark red (NEW of world.py comes out pink)
def lerp1(a, b, k): return a + (b - a) * k
def newb(t, at, yaw=-84, f=None, drip=14, burst=0, pud=17, name='newb', s=.5, tilt=0, roll_=0, **k):
    """new bird: dark red, soaked, no lanyard"""
    q = {}
    def g(F): q['o'] = hero(F, s, **k); f and f(F, q['o'])
    put(name, g, *at, yaw, cast=RED, tilt=tilt, roll=roll_); put(name + 'w', lambda F: (wet(F, q['o'], t, drip, burst=burst), pud and puddle(F, pud)), *at, yaw, tilt=tilt, roll=roll_); return q['o']      # water is its own figure: no red tint
def bchair(x, y, yaw=-90, spin=0, up=20, k=1.2, col='#e0342e', name='bch'): put(name, lambda F: swivel(F, spin, col, k, up), x, y, 0, yaw)
