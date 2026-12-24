"""python3 finish.py [out.mp4]: all shot frames -> 1080x1920 24 fps mp4 with the header and the day counter between the flats. Silent audio track added. Missing frames are listed, never faked.  python3 finish.py --still N f = test picture"""
import os, sys, subprocess, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); T = f'{H}/renders/tmp'; DAY = [0, 1, 30, 100, 365, 1000, 3650, 10000, 10000, 10000]; LEN = [0] + [s['len'] for s in json.load(open(f'{H}/shots.json'))]
F = '/usr/share/fonts/truetype/'; font = lambda n, s: ImageFont.truetype(next(p for p in ('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', F + 'liberation/LiberationSans-Bold.ttf', F + 'dejavu/DejaVuSans-Bold.ttf') if os.path.exists(p)), s)
HF, DF = font('Bold', 52), font('Bold', 40); cache = {}
def spaced(d, y, t, f, fill, gap):
    w = sum(d.textlength(c, font=f) + gap for c in t) - gap; x = 540 - w / 2; x0 = x
    for c in t: d.text((x, y), c, font=f, fill=fill, anchor='lm'); x += d.textlength(c, font=f) + gap
    return x0, x0 + w
def layer(day):
    if day in cache: return cache[day]
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    spaced(d, 218, 'Same 2 hours. Every night.', HF, (226, 238, 255, 255), .5)
    a, b = spaced(d, 1064, f'DAY {day:,}', DF, (196, 218, 250, 255), 5); [d.line((x, 1064, y, 1064), fill=(110, 150, 210, 130), width=2) for x, y in ((90, a - 40), (b + 40, 990))]
    g = im.filter(ImageFilter.GaussianBlur(14)); g.putalpha(g.getchannel('A').point(lambda v: v * 45 // 100)); g.alpha_composite(im)
    if len(cache) > 40: cache.clear()
    cache[day] = g; return g
def day(n, f):
    t = (f - 1) / 24; u = min(1, t / .45); u = u * (2 - u)
    if n == 9: return 10000 if t < 4.62 else 1
    return round(DAY[n - 1] + (DAY[n] - DAY[n - 1]) * u) if n > 1 else 1
def frame(n, f): i = Image.open(f'{T}/shot{n:02d}/f_{f:04d}.jpg').convert('RGB'); i = i if i.size == (1080, 1920) else i.resize((1080, 1920), Image.LANCZOS); i.paste(layer(day(n, f)), (0, 0), layer(day(n, f))); return i
if __name__ == '__main__':
    if sys.argv[1:2] == ['--still']: frame(int(sys.argv[2]), int(sys.argv[3])).save(f'{T}/key/still.jpg', quality=93); sys.exit()
    Q = [(n, f) for n in range(1, 10) for f in range(1, round(LEN[n] * 24) + 1)]; miss = [q for q in Q if not (os.path.exists(p := f'{T}/shot{q[0]:02d}/f_{q[1]:04d}.jpg') and os.path.getsize(p))]
    if miss: sys.exit(f'missing {len(miss)}: {miss[:20]}')
    out = sys.argv[1] if len(sys.argv) > 1 else f'{H}/the-phone.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '24', '-i', '-', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest', '-vf', 'noise=alls=3:allf=t,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-c:a', 'aac', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for q in Q: p.stdin.write(frame(*q).tobytes())
    p.stdin.close(); p.wait(); print('wrote', out, len(Q) / 24, 's')
