"""Runner for 'Grateful Boss vs Rude Boss'. Each beats/beatN.py defines build() -> S.Scene(Z.DUR) (8 beats x 3.765 s = 30.12 s).

  python3 render.py                      full video  -> short_phone.mp4 (with music.wav)
  python3 render.py beat 3               only beat 3 -> renders/beat3.mp4 (no audio)
  python3 render.py png 3 0.5 2 3.5      PNGs of beat 3 at local times -> renders/b3_<t>.png
  python3 render.py sheet                contact sheet of every beat (3 frames each) -> renders/sheet.png
"""
import sys, os, importlib.util, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sets as Z
S = Z.S
import skia

N = 8
MESSAGE = 'Same start. Different hearts.'      # user 2026-12-15: a short message for the first 6 s (the one allowed text)
MSG_IN, MSG_OUT = 0.5, 6.0

def load(i):
    p = os.path.join(HERE, 'beats', f'beat{i}.py')
    spec = importlib.util.spec_from_file_location(f'beat{i}', p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    sc = m.build(); assert abs(sc.dur - Z.DUR) < 1e-6, f'beat{i} dur {sc.dur}'
    return sc

_TF = None
def message(c, gt):
    """Small message card, top centre, fades + rises in at 0.5 s, fades out by 6 s."""
    global _TF
    if gt < MSG_IN or gt > MSG_OUT: return
    k_in = S.ease(min(1, (gt - MSG_IN) / 0.6), 'out'); k_out = S.ease(min(1, max(0, (MSG_OUT - gt) / 0.6)), 'inout')
    a = min(k_in, k_out); dy = (1 - k_in) * 24
    if _TF is None: _TF = skia.Typeface.MakeFromFile('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf')
    f = skia.Font(_TF, 50); w = f.measureText(MESSAGE)
    y = 250 + dy; pw, ph = w + 80, 100
    rc = skia.Rect.MakeXYWH(S.W / 2 - pw / 2, y - ph / 2, pw, ph)
    c.drawRoundRect(rc, 50, 50, skia.Paint(AntiAlias=True, Color4f=S.col('#0e0f11', 0.88 * a)))
    c.drawRoundRect(rc, 50, 50, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3, Color4f=S.col('#5a5d66', a)))
    c.drawString(MESSAGE, S.W / 2 - w / 2, y + 18, f, skia.Paint(AntiAlias=True, Color4f=S.col(S.INK, a)))

class Video:
    """All beats back to back as one Scene-like object, so the message overlay can use the global time."""
    def __init__(self, scenes): self.scenes = scenes; self.dur = sum(s.dur for s in scenes)
    def draw(self, c, gt):
        acc = 0.0
        for s in self.scenes:
            if gt < acc + s.dur or s is self.scenes[-1]: s.draw(c, gt - acc); break
            acc += s.dur
        message(c, gt)

if __name__ == '__main__':
    a = sys.argv[1:]; os.makedirs(os.path.join(HERE, 'renders'), exist_ok=True)
    if not a:
        v = Video([load(i) for i in range(1, N + 1)])
        n = S.render([v], os.path.join(HERE, 'short_phone.mp4'), audio=os.path.join(HERE, 'music.wav'))
        print('frames', n)
    elif a[0] == 'beat':
        i = int(a[1]); S.render([load(i)], os.path.join(HERE, 'renders', f'beat{i}.mp4'))
    elif a[0] == 'png':
        i = int(a[1]); sc = load(i)
        S.render([sc], None, preview_pngs={float(t): os.path.join(HERE, 'renders', f'b{i}_{float(t):.2f}.png') for t in a[2:]})
    elif a[0] == 'sheet':
        from PIL import Image
        ims = []
        for i in range(1, N + 1):
            if not os.path.exists(os.path.join(HERE, 'beats', f'beat{i}.py')): continue
            sc = load(i); row = []
            for t in (0.4, Z.DUR / 2, Z.DUR - 0.3):
                p = os.path.join(HERE, 'renders', f'_s{i}_{t:.2f}.png'); S.render([sc], None, preview_pngs={t: p})
                row.append(Image.open(p).resize((270, 480)))
            ims.append(row)
        sh = Image.new('RGB', (270 * 3 + 20, 490 * len(ims)), 'white')
        for r, row in enumerate(ims):
            for k, im in enumerate(row): sh.paste(im, (k * 280, r * 490))
        sh.save(os.path.join(HERE, 'renders', 'sheet.png')); print('sheet', len(ims), 'beats')
