"""Set checks: python sets.py -- <view> [pct] [spp]. views: wide (inside overview), outside (globe from outside, fog off), tower, house"""
import sys, os, math, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import world as W, blocky as B, toolkit as T, bpy
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
view = a[0] if a else 'wide'; pct = int(a[1]) if len(a) > 1 else 30; spp = int(a[2]) if len(a) > 2 else 8
t0 = time.time()
s = W.setup('room' if view == 'outside' else 'globe', spp=spp, pct=pct, blur=False)
W.globe(fog=view not in ('outside', 'top') and not os.environ.get('NOFOG'), glass=view != 'top' and not os.environ.get('NOGLASS')); W.town()
if view == 'outside':
    W.bedroom(); B.cam((60, -230, 30), (0, 0, 0), lens=35)
elif view == 'wide':
    if not os.environ.get('NOSNOW'): W.snow(n=int(os.environ.get('NS', '25000'))); W.snow_fall(1, 2)
    B.cam((-6, -40, 14), (0, 0, 12), lens=18)
elif view == 'tower':
    B.cam((7, -9, 33), (0, 0, 31), lens=20)
elif view == 'top':
    B.cam((0, -0.1, 150), (0, 0, 0), lens=28)
elif view == 'house':
    B.cam((0, -14, 2.2), (0, -26, 2.5), lens=24)
print('build', round(time.time() - t0, 1), 's', len(bpy.data.objects), 'objects')
T.render(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'look', f'set_{view}.jpg')); print('total', round(time.time() - t0, 1))
