"""test: home, couch, both on it"""
import world as W; from world import *
def draw(t):
    home_couch()
    put('fluffy', lambda F: dog(F, 'fluffy', dogpose('fluffy', 'sit'), wag=wave(t, 3), open=.8, st=.36, head=(18, 0, 6)), -.98, 2.02, SEAT, -70)
    put('hero', lambda F: pigeon(F, .5, head=(-20, 0, 0), leash=True, lid=.1), -.32, 1.92, SEAT, -75)
    put('bowl', lambda F: bowl(F, (0, 0, 0)), .42, 1.75)
def cam(t): aim((.1, -.75, 1.2), (-.5, 2.0, .72), 40, 2.9, 5)
if __name__ == '__main__': W.run(91, draw, cam, place='home')
