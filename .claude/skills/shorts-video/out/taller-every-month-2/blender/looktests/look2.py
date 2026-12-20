"""Part 2 look tests: day (giant by the house), night (van, scientist, mountains, breather), class (eye at the window)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import world2 as W2
W, B, T = W2.W, W2.B, W2.T
import bpy, math
mode = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'day'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'look')
s = B.reset(spp=16, pct=40, blur=False)
if mode == 'day':
    W.sky()
    W.town(detail=1.0, downtown_on=False, school_on=False, x0=-80, x1=80)
    W2.mountains()
    g = W2.giant(12); g.at(1, (17.5, 22, 0), -20, 'pockets', 'chill', head=(10, 0, 0))
    m = W.mom(); m.at(1, (5.0, 12.5, 0), 160, 'wave_a', 'grin')
    W2.wheelbarrow('wb', (6.3, 11.0, 0), -30); W2.pancakes('pc', 16, W.H['wb_tray'], 0.0)
    W2.cat('cat', (3.2, 10.5, 0), -20)
    W2.helicopter('heli', (9, 18, 13.5), 60)
    tm = W2.tape_measure('tape', 9.0); tm.location = (12.0, 19.5, 0)
    B.cam((2.0, -3.0, 1.7), (11.5, 20, 6.2), lens=18, focus=24, fstop=8)
elif mode == 'night':
    W2.night()
    W.town(detail=1.0, downtown_on=False, school_on=False, x0=-80, x1=80); W2.lamp_glow()
    W2.mountains(); W2.open_eyes(1, 1)
    g = W2.giant(14); g.at(1, (2.0, 12.0, 0), -15, 'stand', 'worried', head=(12, 0, 0))
    sc = W2.scientist(); sc.at(1, (0.6, 8.6, 0.0), 160, 'point', 'flat')
    W2.van('van', (-6.0, 9.0, 0), 30)
    B.cam((10.0, -6.0, 1.4), (-6, 60, 16), lens=16, focus=20, fstop=8)
elif mode == 'mtn':
    W2.night()
    W.town(detail=0.6, downtown_on=False, school_on=False, x0=-80, x1=80)
    W2.mountains(); W2.open_eyes(1, 1)
    B.cam((-30.0, 40.0, 3.0), (-60, 360, 60), lens=24, focus=400, fstop=16)
elif mode == 'class':
    W.sky()
    W2.classroom()
    ox, oy = 0.0, -400.0
    for k, c in enumerate(W.H['kids']):
        x, y = W.H['desks'][k]; c.at(1, (x - 0.1, y, 0), -90, 'stand', 'shock' if k % 3 == 0 else 'open', head=(0, 0, -30))
    W.H['teacher'].at(1, (ox + 3.6, oy - 1.0, 0), -100, 'point', 'flat')
    g = W2.giant(12); g.at(1, (ox - 4.5 - 1.9, oy + 1.6, -8.9), 90, 'stand', 'meh')
    B.cam((ox + 3.4, oy - 2.6, 1.7), (ox - 4.5, oy + 1.4, 1.8), lens=20, focus=7, fstop=5)
W2.lean()
T.render(os.path.join(OUT, f'{mode}.jpg'))
