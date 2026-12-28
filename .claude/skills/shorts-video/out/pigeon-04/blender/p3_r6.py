"""helpers of shots 23-27: walking pigeon, world points, leash"""
import world as W; from world import *
def w3(p, x, y, z=0, yaw=0):
    """local cm point of a put() -> world metres"""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); p = A3(p) * .01; return A3((x + p[0] * c - p[1] * s, y + p[0] * s + p[1] * c, z + p[2]))
def leash(name, a, b, sag=8, r=.75, col='#2f6fe0'): put(name, lambda F: rope(F, A3(a) * 100, A3(b) * 100, sag, r, col, 12), 0, 0)
def pstride(A=13): return 2 * A * .5 / .6                                  # cm per ph at s = .5
def pwalk(ph, A=13, k=1.0):
    """pigeon walk: feet planted, head thrust once per step. k fades it to standing"""
    fe = []
    for i, (y, x0) in enumerate(((7, -2), (-7, 6))):
        f = (ph + .5 * i) % 1; du = .6
        if f < du: x, z = A * (1 - 2 * f / du), 0
        else: u = (f - du) / (1 - du); x, z = A * (-1 + 2 * float(ss(0, 1, u))), 9 * math.sin(math.pi * u)
        fe.append((2 + x * k + (x0 - 2) * (1 - k), y, z * k))
    b = (ph * 2) % 1; hx = (-5 + 10 * b / .7) if b < .7 else 5 - 10 * float(ss(.7, 1, b))
    return dict(feet=fe, hx=(-hx * k, 0), z=1.2 * k * math.cos(4 * math.pi * ph), roll=3 * k * math.sin(2 * math.pi * ph))
def couch_(): home_couch(); put('couchfill', lambda F: bx(F, (-26, 0, 36), (18, 176, 20), '#1f5238'), -.82, 2.06, 0, -90)     # closes the slit behind the seat cushions
