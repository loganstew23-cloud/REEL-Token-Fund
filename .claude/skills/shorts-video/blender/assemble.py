# usage: python assemble.py <animdir> <bg_plate.png> <t0> <t1> <voice.wav> <out.mp4> [zoom_end=1.06]
import sys, os, subprocess, glob
from PIL import Image, ImageFilter
d, bgp, t0, t1, voice, out = sys.argv[1:7]; t0, t1 = float(t0), float(t1); Z = float(sys.argv[7]) if len(sys.argv) > 7 else 1.06
pf = Image.open(os.path.join(d, "plate_fg.png")).convert("RGBA"); W, H = pf.size
plate = Image.open(bgp).convert("RGB").resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(W * 0.011)); plate.paste(pf, (0, 0), pf)
hs = sorted(glob.glob(os.path.join(d, "hero_*.png"))); dur = t1 - t0; N = round(dur * 24); tmp = os.path.join(d, "out"); os.makedirs(tmp, exist_ok=True)
cache = {}
for i in range(N):
    t = i / 24; k = min(len(hs) - 1, int(t * 12))                      # drawings on twos (12/s) -> 24 fps
    if k not in cache:
        im = plate.copy(); h = Image.open(hs[k]).convert("RGBA"); im.paste(h, (0, 0), h); cache = {k: im}
    im = cache[k]; e = t / dur; z = 1 + (Z - 1) * (0.62 * (1 - (1 - e) ** 3) + 0.38 * e)    # slow push-in that never stalls
    cw, ch = W / z, H / z; cx = W / 2; cy = min(max(H * 0.47, ch / 2), H - ch / 2)
    im.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((1080, 1920), Image.LANCZOS).save(os.path.join(tmp, f"f{i:04d}.jpg"), quality=93)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-i", os.path.join(tmp, "f%04d.jpg"), "-ss", str(t0), "-t", str(dur), "-i", voice,
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
print("OK", out, N, "frames")
