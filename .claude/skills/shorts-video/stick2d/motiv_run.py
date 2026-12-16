"""Shared runner for MOTIVATION videos (stick2d). A video's render.py sets its MESSAGE + optional HUD overlay and calls main().

  python3 render.py                      full video  -> short_phone.mp4 (silent; music only if the folder has music.wav)
  python3 render.py beat 3               only beat 3 -> renders/beat3.mp4
  python3 render.py png 3 0.5 2 3.5      PNGs of beat 3 at local times -> renders/b3_<t>.png (with message + HUD at that global time)
  python3 render.py sheet                contact sheet, 3 frames per beat -> renders/sheet.png
"""
import os, sys, importlib.util, subprocess
import skia
import stick2d as S

INTER = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
_TF = None

def message_card(c, gt, text, t_in=0.5, t_out=6.0, y=250, size=50):
    """Small rounded message card, top centre: fades/rises in at t_in, fades out by t_out (the one text allowed)."""
    global _TF
    if not text or gt < t_in or gt > t_out: return
    k_in = S.ease(min(1, (gt - t_in) / 0.6), 'out'); k_out = S.ease(min(1, max(0, (t_out - gt) / 0.6)), 'inout')
    a = min(k_in, k_out); yy = y + (1 - k_in) * 24
    if _TF is None: _TF = skia.Typeface.MakeFromFile(INTER)
    f = skia.Font(_TF, size); w = f.measureText(text); pw, ph = w + 80, size * 2
    rc = skia.Rect.MakeXYWH(S.W / 2 - pw / 2, yy - ph / 2, pw, ph)
    c.drawRoundRect(rc, ph / 2, ph / 2, skia.Paint(AntiAlias=True, Color4f=S.col('#0e0f11', 0.88 * a)))
    c.drawRoundRect(rc, ph / 2, ph / 2, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3, Color4f=S.col('#5a5d66', a)))
    c.drawString(text, S.W / 2 - w / 2, yy + size * 0.36, f, skia.Paint(AntiAlias=True, Color4f=S.col(S.INK, a)))

_TFB = None
def side_tag(c, cx, y, text, color, a=1.0, size=40):
    """Small rounded side label (e.g. 'BALANCED LIFE'), centred at cx, with a coloured outline + dot."""
    global _TFB
    if a <= 0.01: return
    if _TFB is None: _TFB = skia.Typeface.MakeFromFile('/usr/share/fonts/opentype/inter/Inter-Bold.otf')
    f = skia.Font(_TFB, size); w = f.measureText(text); pw, ph = w + 76, size * 1.75
    rc = skia.Rect.MakeXYWH(cx - pw / 2, y - ph / 2, pw, ph)
    c.drawRoundRect(rc, ph / 2, ph / 2, skia.Paint(AntiAlias=True, Color4f=S.col('#0e0f11', 0.9 * a)))
    c.drawRoundRect(rc, ph / 2, ph / 2, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3.5, Color4f=S.col(color, a)))
    c.drawCircle(cx - pw / 2 + 26, y, 8, skia.Paint(AntiAlias=True, Color4f=S.col(color, a)))
    c.drawString(text, cx - w / 2 + 12, y + size * 0.36, f, skia.Paint(AntiAlias=True, Color4f=S.col(S.INK, a)))

class Video:
    """Beats back to back; hud(c, gt) and the message are drawn on top in global time."""
    def __init__(self, scenes, hud=None, message=None, offset=0.0, msg_y=250):
        self.scenes, self.hud, self.message, self.offset, self.msg_y = scenes, hud, message, offset, msg_y; self.dur = sum(s.dur for s in scenes)
    def draw(self, c, t):
        gt = t + self.offset; acc = 0.0
        for s in self.scenes:
            if t < acc + s.dur or s is self.scenes[-1]: s.draw(c, t - acc); break
            acc += s.dur
        if self.hud: self.hud(c, gt)
        if self.message: message_card(c, gt, self.message, y=self.msg_y)

def main(here, Z, message=None, hud=None, n=8, msg_y=250):
    def load(i):
        p = os.path.join(here, 'beats', f'beat{i}.py')
        spec = importlib.util.spec_from_file_location(f'beat{i}', p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        sc = m.build(); assert abs(sc.dur - Z.DUR) < 1e-6, f'beat{i} dur {sc.dur}'
        return sc
    a = sys.argv[1:]; R = os.path.join(here, 'renders'); os.makedirs(R, exist_ok=True)
    if not a:
        v = Video([load(i) for i in range(1, n + 1)], hud, message, msg_y=msg_y)
        out = os.path.join(here, 'short_phone.mp4'); mus = os.path.join(here, 'music.wav')
        print('frames', S.render([v], out, audio=mus if os.path.exists(mus) else None))   # silent unless the video folder has music.wav
    elif a[0] == 'beat':
        i = int(a[1]); S.render([Video([load(i)], hud, message, (i - 1) * Z.DUR, msg_y=msg_y)], os.path.join(R, f'beat{i}.mp4'))
    elif a[0] == 'png':
        i = int(a[1]); v = Video([load(i)], hud, message, (i - 1) * Z.DUR, msg_y=msg_y)
        S.render([v], None, preview_pngs={float(t): os.path.join(R, f'b{i}_{float(t):.2f}.png') for t in a[2:]})
    elif a[0] == 'sheet':
        from PIL import Image
        rows = []
        for i in range(1, n + 1):
            if not os.path.exists(os.path.join(here, 'beats', f'beat{i}.py')): continue
            v = Video([load(i)], hud, message, (i - 1) * Z.DUR, msg_y=msg_y); row = []
            for t in (0.4, Z.DUR / 2, Z.DUR - 0.3):
                p = os.path.join(R, f'_s{i}_{t:.2f}.png'); S.render([v], None, preview_pngs={t: p}); row.append(Image.open(p).resize((270, 480)))
            rows.append(row)
        sh = Image.new('RGB', (830, 490 * len(rows)), 'white')
        for r, row in enumerate(rows):
            for k, im in enumerate(row): sh.paste(im, (k * 280, r * 490))
        sh.save(os.path.join(R, 'sheet.png')); print('sheet', len(rows), 'beats')
