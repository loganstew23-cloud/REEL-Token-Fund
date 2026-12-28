"""test: home, couch, both on it"""
import world as W; from world import *
def draw(t):
    put('couch', lambda F: couch(F, 210), -.35, 2.62, 0, -90)
    put('fluffy', lambda F: dog(F, 'fluffy', dogpose('fluffy', 'sit'), wag=wave(t, 3), open=.8, st=.36, head=(18, 0, 6)), -.62, 2.55, .44, -80)
    put('hero', lambda F: pigeon(F, .5, head=(-20, 0, 0), leash=True, lid=.1), .20, 2.42, .44, -75)
    put('bowl', lambda F: bowl(F, (0, 0, 0)), .35, 1.62)
def cam(t): aim((0, -.2, 1.15), (.0, 2.9, .72), 44, 2.9, 5)
if __name__ == '__main__': W.run(91, draw, cam, place='home')
