# loop.py <frames_dir> L X fps : r_i (i in [0, (L+X)fps)) -> l_k seamless loop of L*fps frames.
# out = r[X..L) then blend(r[t], r[t-L]) for t in [L, L+X), so the last frame flows into the first.
import sys, os
import numpy as np
from PIL import Image
d, L, X, fps = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
nL, nX = round(L * fps), round(X * fps)
rd = lambda i: np.asarray(Image.open(os.path.join(d, f"r_{i:04d}.png")).convert("RGB"), dtype=np.float32)
k = 1
for i in range(nX, nL + nX):
    if i < nL: im = rd(i)
    else:
        a = (i - nL + 1) / (nX + 1); a = a * a * (3 - 2 * a)
        im = rd(i) * (1 - a) + rd(i - nL) * a
    Image.fromarray(np.clip(im + 0.5, 0, 255).astype(np.uint8)).save(os.path.join(d, f"l_{k:04d}.png")); k += 1
