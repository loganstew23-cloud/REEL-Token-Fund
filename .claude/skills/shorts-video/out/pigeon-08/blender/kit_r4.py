"""helpers of r4 (shots 23 to 29)"""
from world import *
def about(F, c, yaw=0, pitch=0, roll=0): F.M = Tr(*c) @ Rz(yaw) @ Ry(pitch) @ Rx(roll) @ Tr(-c[0], -c[1], -c[2])     # turns all that is drawn after it round the point c (cm)
def fcow(t, name, x, y, z, yaw=0, k=1.0, pitch=0, roll=0, f=None, legs=16, p=0, **kw):
    """floating cow: x, y, z = the middle of its BODY in m, turns round it. f(F, H) draws more on its head"""
    def g(F): about(F, (0, 0, 92), 0, pitch, roll); H = cow(F, None, t + p, legs=legs, **kw); f and f(F, H)
    put(name, g, x, y, z - .92 * k, yaw, k=.01 * k)
def moons(t, x=-1.6, y=9, z=5, R=60, dx=1.5, dz=.7): put('moonA', lambda F: moon(F, (0, 0, 0), R), x, y, z, -80); put('moonB', lambda F: moon(F, (0, 0, 0), R * .72), x + dx, y + .5, z + dz + .04 * wave(t, .4), -110)
def chunk(F, p, r, seed=1):                                                 # a loose bit of cloud
    q = np.random.RandomState(seed)
    for i in range(6): F.blob(A3(p) + q.uniform(-.62, .62, 3) * r * [1.2, 1, .7], (r * q.uniform(.5, .8),) * 3, CLOUD, 3, .04, seed=i)
