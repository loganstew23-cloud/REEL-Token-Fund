from world import *; import shot01
def draw(t):
    if t == 0: shot01.draw(2.3); return
    monument(); put('hero', lambda F: mayor(F, painted=1, head=(-10, 0, 0)), *MAYOR_AT); put('kevin', lambda F: kevin(F, .5, head=(-34, 2, 0), open=.6), *TOP_BIRD, -58, cast=KEVIN)
if __name__ == '__main__': import world as W; W.run(96, draw, lambda t: shot01.look_cam(0))
