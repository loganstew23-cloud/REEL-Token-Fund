"""Old-film look for flashback shots, applied in place to rendered frames before assembly.
   python3 scripts/oldfilm.py out/<slug> 13 [14 ...]   -> renders/tmp/shotNN/f_*.jpg become sepia + vignette + grain + light flicker.
Originals are kept once in renders/tmp/shotNN_orig/ (so a re-run never stacks the effect)."""
import sys, os, glob, shutil, random
from PIL import Image, ImageOps, ImageFilter, ImageChops, ImageEnhance

def grade(im, k):
    rr = random.Random(k)
    g = ImageOps.grayscale(im)
    g = ImageEnhance.Contrast(g).enhance(1.12)
    sep = ImageOps.colorize(g, black='#2a1a0c', white='#f3e0b8', mid='#a07850')
    w, h = sep.size
    # vignette: radial dark mask
    v = Image.radial_gradient('L').resize((w, h))            # 0 centre -> 255 edge
    v = v.point(lambda p: max(0, p - 90) * 1.25)
    sep = ImageChops.subtract(sep, Image.merge('RGB', (v, v, v)).point(lambda p: p * 0.55))
    # grain (static noise per frame) + flicker
    n = Image.effect_noise((w // 2, h // 2), 28).resize((w, h)).filter(ImageFilter.GaussianBlur(0.6))
    sep = ImageChops.add(sep, Image.merge('RGB', (n, n, n)).point(lambda p: (p - 128) * 0.18 if p > 128 else 0))
    sep = ImageEnhance.Brightness(sep).enhance(rr.uniform(0.94, 1.04))
    # an occasional vertical scratch
    if rr.random() < 0.25:
        x = rr.randrange(w); sc = Image.new('RGB', (2, h), '#e8d8b8'); sep.paste(sc, (x, 0))
    return sep

if __name__ == '__main__':
    D = sys.argv[1]
    for s in sys.argv[2:]:
        sd = os.path.join(D, 'renders', 'tmp', f'shot{int(s):02d}'); od = sd + '_orig'
        if not os.path.isdir(od): shutil.copytree(sd, od)
        fs = sorted(glob.glob(os.path.join(od, 'f_*.jpg')))
        for k, f in enumerate(fs):
            grade(Image.open(f).convert('RGB'), k).save(os.path.join(sd, os.path.basename(f)), quality=92)
        print(f'shot{int(s):02d}: {len(fs)} frames graded')
