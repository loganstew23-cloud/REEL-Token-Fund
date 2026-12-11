"""PIL-generated textures for the ENV set. No text anywhere.
Run standalone (python3 env_images.py) or import and call make_all(force=False)."""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "env_assets")


def _p(name):
    return os.path.join(OUT, name)


def _noise_layer(w, h, scale, seed, amp=1.0):
    rnd = random.Random(seed)
    small = Image.new("L", (max(2, w // scale), max(2, h // scale)))
    small.putdata([rnd.randint(0, 255) for _ in range(small.size[0] * small.size[1])])
    return small.resize((w, h), Image.BICUBIC)


# ---------------------------------------------------------------- city
def make_sky(path):
    W, H = 2048, 1365
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    top, hor = (52, 128, 226), (186, 222, 250)
    for y in range(H):
        t = (y / H) ** 0.85
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] * (1 - t) + hor[i] * t) for i in range(3)))
    clouds = Image.new("L", (W, H), 0)
    cd = ImageDraw.Draw(clouds)
    rnd = random.Random(4)
    for cx, cy, s in [(420, 380, 1.3), (1250, 260, 1.0), (1700, 560, 1.2), (900, 700, 0.8), (150, 820, 0.7), (1450, 880, 0.6)]:
        for _ in range(14):
            rx = rnd.uniform(60, 150) * s
            ry = rx * rnd.uniform(0.55, 0.8)
            ox, oy = rnd.uniform(-180, 180) * s, rnd.uniform(-40, 30) * s
            cd.ellipse([cx + ox - rx, cy + oy - ry, cx + ox + rx, cy + oy + ry * 0.7], fill=255)
    clouds = clouds.filter(ImageFilter.GaussianBlur(14))
    shade = clouds.filter(ImageFilter.GaussianBlur(30)).transform((W, H), Image.AFFINE, (1, 0, 0, 0, 1, -25))
    white = Image.new("RGB", (W, H), (255, 253, 248))
    grey = Image.new("RGB", (W, H), (214, 226, 242))
    cl = Image.composite(grey, white, ImageChops.multiply(shade, Image.new("L", (W, H), 150)))
    img = Image.composite(cl, img, clouds)
    img.save(path, quality=92)


def make_city(path):
    """RGBA building layer. Image maps to a 10 m x 8 m plane, z from -2 (bottom) to 6 (top)."""
    W, H = 3000, 2400
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rnd = random.Random(11)
    pz = lambda z: int((6 - z) / 8 * H)
    px = lambda x: int((x + 4) / 10 * W)
    pal = [(236, 170, 130), (220, 120, 96), (246, 214, 168), (208, 148, 120), (190, 205, 210), (240, 190, 150),
           (226, 156, 112), (170, 190, 200), (250, 228, 196), (204, 110, 90), (232, 200, 150)]

    def building(x0, x1, ztop, col, far=False):
        X0, X1, Y0, Y1 = px(x0), px(x1), pz(ztop), pz(-2)
        if far:
            col = tuple(int(c * 0.55 + v * 0.45) for c, v in zip(col, (190, 214, 236)))
        d.rectangle([X0, Y0, X1, Y1], fill=col + (255,))
        # side shading strip (gives volume)
        sw = int((X1 - X0) * 0.18)
        dark = tuple(int(c * 0.78) for c in col)
        d.rectangle([X1 - sw, Y0, X1, Y1], fill=dark + (255,))
        # cornice
        d.rectangle([X0 - 3, Y0, X1 + 3, Y0 + 7], fill=tuple(min(255, int(c * 1.08)) for c in col) + (255,))
        d.rectangle([X0 - 3, Y0 + 7, X1 + 3, Y0 + 10], fill=tuple(int(c * 0.7) for c in col) + (255,))
        # windows grid
        cw, ch = rnd.choice([(12, 16), (10, 14), (14, 18)])
        gx, gy = cw + rnd.randint(5, 8), ch + rnd.randint(7, 11)
        y = Y0 + 24
        while y + ch < Y1 - 10:
            x = X0 + 8
            while x + cw < X1 - sw - 5:
                g = rnd.random()
                glass = (120, 170, 210) if g < 0.55 else ((160, 200, 230) if g < 0.85 else (250, 236, 200))
                if far:
                    glass = tuple(int(c * 0.6 + v * 0.4) for c, v in zip(glass, (190, 214, 236)))
                d.rectangle([x - 2, y - 2, x + cw + 2, y + ch + 3], fill=tuple(int(c * 0.82) for c in col) + (255,))
                d.rectangle([x, y, x + cw, y + ch], fill=glass + (255,))
                d.polygon([(x, y), (x + cw * 0.45, y), (x, y + ch * 0.6)], fill=tuple(min(255, c + 30) for c in glass) + (255,))
                x += gx
            for xs in range(X1 - sw + 6, X1 - 6, gx // 2 + 4):
                d.rectangle([xs, y, xs + max(4, cw // 3), y + ch], fill=tuple(int(c * 0.7) for c in col) + (255,))
            y += gy
        # roof details
        if rnd.random() < 0.6:
            tx = rnd.uniform(x0 + 0.05, max(x0 + 0.06, x1 - 0.2))
            d.rectangle([px(tx), pz(ztop + 0.16), px(tx + 0.12), pz(ztop)], fill=(150, 110, 90, 255))
            d.ellipse([px(tx) - 3, pz(ztop + 0.2), px(tx + 0.12) + 3, pz(ztop + 0.13)], fill=(120, 90, 75, 255))
        if rnd.random() < 0.5:
            ax = rnd.uniform(x0 + 0.1, x1 - 0.1)
            d.line([px(ax), pz(ztop), px(ax), pz(ztop + 0.35)], fill=(90, 90, 100, 255), width=3)

    # far row
    x = -4.2
    while x < 6:
        w = rnd.uniform(0.3, 0.6)
        building(x, x + w, rnd.uniform(2.2, 3.3), rnd.choice(pal), far=True)
        x += w + rnd.uniform(-0.05, 0.15)
    # near row
    x = -4.4
    while x < 6:
        w = rnd.uniform(0.35, 0.7)
        building(x, x + w, rnd.uniform(1.55, 2.5), rnd.choice(pal))
        x += w + rnd.uniform(0.0, 0.12)
    # tree canopies + street level
    trees = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(trees)
    for i in range(140):
        cx = rnd.uniform(-4.2, 6.2)
        cz = rnd.uniform(0.85, 1.25)
        r = rnd.uniform(0.12, 0.24)
        base = rnd.choice([(74, 150, 70), (96, 168, 78), (60, 130, 66), (118, 176, 84)])
        for k in range(18):
            ox, oz = rnd.uniform(-r, r), rnd.uniform(-r * 0.6, r * 0.6)
            rr = r * rnd.uniform(0.35, 0.6)
            c = tuple(int(v * rnd.uniform(0.85, 1.15)) for v in base)
            td.ellipse([px(cx + ox - rr), pz(cz + oz + rr), px(cx + ox + rr), pz(cz + oz - rr)], fill=c + (255,))
        td.rectangle([px(cx - 0.03), pz(cz - 0.2), px(cx + 0.03), pz(-2)], fill=(90, 66, 50, 255))
    trees = trees.filter(ImageFilter.GaussianBlur(1.2))
    img.alpha_composite(trees)
    d = ImageDraw.Draw(img)
    d.rectangle([0, pz(0.85), W, H], fill=(150, 140, 135, 255))
    img.save(path)


# ---------------------------------------------------------------- laptop screen (no words)
def make_screen(path):
    W, H = 1440, 900
    img = Image.new("RGB", (W, H), (244, 246, 250))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 64], fill=(222, 226, 233))
    for i, c in enumerate([(240, 96, 86), (246, 190, 60), (90, 196, 90)]):
        d.ellipse([22 + i * 34, 20, 46 + i * 34, 44], fill=c)
    d.rounded_rectangle([170, 14, 1100, 50], 18, fill=(255, 255, 255))
    d.ellipse([186, 23, 204, 41], outline=(150, 156, 168), width=3)
    d.rectangle([0, 64, W, 140], fill=(36, 110, 220))
    d.rounded_rectangle([40, 84, 120, 120], 10, fill=(255, 255, 255))
    d.rounded_rectangle([420, 84, 1020, 120], 18, fill=(255, 255, 255))
    for i in range(3):
        d.ellipse([1180 + i * 70, 82, 1220 + i * 70, 122], fill=(255, 255, 255) if i < 2 else (255, 200, 60))
    # cards
    def card(x0, y0, x1, y1):
        sh = Image.new("L", (W, H), 0)
        ImageDraw.Draw(sh).rounded_rectangle([x0 + 6, y0 + 10, x1 + 6, y1 + 10], 22, fill=90)
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        img.paste((180, 186, 200), (0, 0), sh)
        ImageDraw.Draw(img).rounded_rectangle([x0, y0, x1, y1], 22, fill=(255, 255, 255))
    card(70, 180, 610, 760)
    card(830, 180, 1370, 760)
    d = ImageDraw.Draw(img)
    # paperclip "photo"
    d.rounded_rectangle([96, 206, 584, 600], 14, fill=(250, 232, 214))
    clip = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cdr = ImageDraw.Draw(clip)
    cx, cy = 340, 405
    def gem(dr, col, wdt, off=(0, 0)):
        ox, oy = off
        X = lambda v: cx - 60 + v * 120 + ox
        Y = lambda v: cy + 170 - v * 340 + oy
        pts = []
        def arc(xc, zc, r, a0, a1, n=24):
            for i in range(n + 1):
                a = a0 + (a1 - a0) * i / n
                pts.append((X(xc + r * math.cos(a)), Y(zc + r * math.sin(a) * 0.25 * 4 / 4.0 * 0.25 * 4)))
        # normalised gem path (W=1, L=4 -> scaled to 1 in z by /4)
        Lz = 4.0
        def P(x, z):
            pts.append((X(x), Y(z / Lz)))
        def A(xc, zc, r, a0, a1, n=24):
            for i in range(n + 1):
                a = a0 + (a1 - a0) * i / n
                P(xc + r * math.cos(a), zc + r * math.sin(a))
        P(0, 2.9); A(0.5, 0.5, 0.5, math.pi, 2 * math.pi); A(0.6, Lz - 0.4, 0.4, 0, math.pi)
        A(0.5, 0.95, 0.3, math.pi, 2 * math.pi); P(0.8, 2.8)
        dr.line(pts, fill=col, width=wdt, joint="curve")
    gem(cdr, (60, 20, 20, 90), 26, (10, 14))
    clip = clip.filter(ImageFilter.GaussianBlur(8))
    img.paste(clip, (0, 0), clip)
    d = ImageDraw.Draw(img)
    gem(d, (200, 24, 30), 20)
    gem(d, (255, 120, 120), 6, (-4, -4))
    # placeholder bars (not text)
    for i, w in enumerate([360, 250]):
        d.rounded_rectangle([110, 630 + i * 46, 110 + w, 656 + i * 46], 12, fill=(206, 212, 224))
    d.rounded_rectangle([440, 690, 580, 736], 22, fill=(60, 180, 100))
    # arrow
    d.polygon([(640, 420), (740, 420), (740, 370), (810, 470), (740, 570), (740, 520), (640, 520)], fill=(255, 196, 30), outline=(220, 150, 10))
    # house card
    d.rounded_rectangle([856, 206, 1344, 600], 14, fill=(205, 232, 250))
    d.rectangle([856, 520, 1344, 600], fill=(120, 200, 100))
    d.rectangle([970, 380, 1230, 560], fill=(255, 244, 222), outline=(120, 80, 60), width=5)
    d.polygon([(940, 390), (1100, 250), (1260, 390)], fill=(214, 50, 40), outline=(140, 30, 20))
    d.rectangle([1160, 270, 1195, 340], fill=(170, 80, 60))
    d.rectangle([1075, 450, 1130, 560], fill=(130, 80, 50))
    for wx in (1000, 1160):
        d.rectangle([wx, 420, wx + 45, 470], fill=(140, 200, 240), outline=(60, 150, 70), width=6)
    for i, w in enumerate([380, 210]):
        d.rounded_rectangle([870, 630 + i * 46, 870 + w, 656 + i * 46], 12, fill=(206, 212, 224))
    d.rounded_rectangle([1200, 690, 1340, 736], 22, fill=(36, 110, 220))
    d.rectangle([0, 820, W, H], fill=(36, 110, 220))
    img.save(path)


# ---------------------------------------------------------------- pencil house sketch on lined paper
def make_sketch(path):
    W, H = 900, 1240
    img = Image.new("RGB", (W, H), (250, 246, 236))
    n = _noise_layer(W, H, 6, 3)
    img = Image.composite(img, Image.new("RGB", (W, H), (238, 232, 218)), n.point(lambda v: 150 + v // 3))
    d = ImageDraw.Draw(img)
    for y in range(150, H - 30, 44):
        d.line([(0, y), (W, y)], fill=(120, 165, 215), width=3)
    d.line([(118, 0), (118, H)], fill=(232, 120, 120), width=3)
    for y in (200, 620, 1040):
        d.ellipse([40, y - 20, 80, y + 20], fill=(226, 222, 212))
    pencil = Image.new("L", (W, H), 0)
    pd = ImageDraw.Draw(pencil)
    rnd = random.Random(7)

    def stroke(a, b, passes=3, width=6, val=255):
        for k in range(passes):
            j = lambda: rnd.uniform(-3, 3)
            x0, y0 = a[0] + j(), a[1] + j()
            x1, y1 = b[0] + j(), b[1] + j()
            # overshoot like real sketching
            dx, dy = x1 - x0, y1 - y0
            L = math.hypot(dx, dy) + 1e-6
            o0, o1 = rnd.uniform(-4, 10), rnd.uniform(-4, 12)
            pts = []
            for i in range(21):
                t = i / 20
                wob = math.sin(t * math.pi * rnd.uniform(1, 2)) * rnd.uniform(-2, 2)
                pts.append((x0 - dx / L * o0 + (dx + dx / L * (o0 + o1)) * t - dy / L * wob,
                            y0 - dy / L * o0 + (dy + dy / L * (o0 + o1)) * t + dx / L * wob))
            pd.line(pts, fill=int(val * rnd.uniform(0.6, 1.0)), width=width)

    def rect(x0, y0, x1, y1, **kw):
        stroke((x0, y0), (x1, y0), **kw); stroke((x1, y0), (x1, y1), **kw)
        stroke((x1, y1), (x0, y1), **kw); stroke((x0, y1), (x0, y0), **kw)

    # house
    rect(230, 640, 690, 1000)
    stroke((190, 660), (460, 400)); stroke((460, 400), (730, 660)); stroke((190, 660), (730, 660))
    rect(590, 420, 645, 545)
    for i in range(3):
        cx = 615 + i * 18
        pts = [(cx + 14 * math.sin(t / 3.0) + i * 6, 400 - t * 7) for t in range(14)]
        pd.line(pts, fill=150, width=3)
    rect(400, 800, 520, 1000)
    pd.ellipse([495, 895, 507, 907], fill=200)
    for wx in (270, 560):
        rect(wx, 720, wx + 90, 800, width=3)
        stroke((wx + 45, 720), (wx + 45, 800), passes=2, width=3)
        stroke((wx, 760), (wx + 90, 760), passes=2, width=3)
    # roof hatching
    for k in range(14):
        x = 300 + k * 26
        stroke((x, 640), (x + 60, 560 - (abs(x - 440) * 0.2)), passes=1, width=2, val=110)
    # ground + grass
    stroke((150, 1000), (780, 1000), passes=4)
    for k in range(24):
        x = 160 + k * 26 + rnd.uniform(-6, 6)
        stroke((x, 1000), (x + rnd.uniform(-8, 8), 985 - rnd.uniform(0, 14)), passes=1, width=2, val=150)
    # path
    stroke((400, 1000), (360, 1080), passes=2, width=3); stroke((520, 1000), (560, 1080), passes=2, width=3)
    # sun
    pd.ellipse([700, 220, 790, 310], outline=170, width=4)
    for a in range(0, 360, 40):
        r = math.radians(a)
        stroke((745 + 60 * math.cos(r), 265 + 60 * math.sin(r)), (745 + 85 * math.cos(r), 265 + 85 * math.sin(r)), passes=1, width=3)
    pencil = pencil.filter(ImageFilter.GaussianBlur(0.8))
    grain = _noise_layer(W, H, 1, 9).point(lambda v: 170 + v // 3)
    pencil = ImageChops.multiply(pencil, grain)
    graphite = Image.new("RGB", (W, H), (38, 40, 48))
    img = Image.composite(graphite, img, pencil)
    # red paperclip doodle top-left
    d = ImageDraw.Draw(img)
    pts = []
    X = lambda v: 200 + v * 70
    Y = lambda v: 330 - v * 60
    def A(xc, zc, r, a0, a1, n=16):
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            pts.append((X(xc + r * math.cos(a)), Y(zc + r * math.sin(a))))
    pts.append((X(0), Y(2.9)))
    A(0.5, 0.5, 0.5, math.pi, 2 * math.pi); A(0.6, 3.6, 0.4, 0, math.pi); A(0.5, 0.95, 0.3, math.pi, 2 * math.pi)
    pts.append((X(0.8), Y(2.8)))
    pts = [(x, 330 - (330 - y) * 0.62 + 40) for x, y in pts]
    pts = [(200 + (y - 230) * 1.0 * 0 + (x - 200) * 1.0, y) for x, y in pts]
    rot = [(200 + (x - 200) * math.cos(1.2) - (y - 300) * math.sin(1.2), 300 + (x - 200) * math.sin(1.2) + (y - 300) * math.cos(1.2)) for x, y in pts]
    d.line(rot, fill=(214, 40, 40), width=7, joint="curve")
    # eraser smudges
    sm = _noise_layer(W, H, 60, 5).point(lambda v: max(0, v - 200))
    img = Image.composite(Image.new("RGB", (W, H), (225, 222, 214)), img, sm)
    img.save(path, quality=93)


# ---------------------------------------------------------------- framed landscape painting
def make_painting(path):
    W, H = 600, 800
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        c = [(255, 170, 110), (255, 205, 150), (250, 226, 190)]
        a = min(1, t * 2.2)
        col = tuple(int(c[0][i] * (1 - a) + c[1][i] * a) for i in range(3))
        d.line([(0, y), (W, y)], fill=col)
    d.ellipse([360, 180, 470, 290], fill=(255, 238, 200))
    rnd = random.Random(2)
    layers = [((200, 120, 130), 380), ((160, 96, 120), 440), ((110, 80, 110), 500), ((70, 110, 90), 570)]
    for col, base in layers:
        pts = [(0, H)]
        x = 0
        y = base
        while x <= W:
            y = max(base - 120, min(base + 60, y + rnd.uniform(-35, 30)))
            pts.append((x, y)); x += 30
        pts.append((W, H))
        d.polygon(pts, fill=col)
    d.rectangle([0, 640, W, H], fill=(90, 150, 170))
    for i in range(40):
        y = 650 + rnd.uniform(0, 140)
        x = rnd.uniform(0, W)
        d.line([(x, y), (x + rnd.uniform(20, 70), y)], fill=(255, 210, 160), width=2)
    for i in range(9):
        x = rnd.uniform(20, 200) if i < 5 else rnd.uniform(420, 580)
        h = rnd.uniform(90, 160)
        d.polygon([(x, 600 - h), (x - 26, 640), (x + 26, 640)], fill=(40, 80, 60))
    img = img.filter(ImageFilter.GaussianBlur(1.5))
    tex = _noise_layer(W, H, 2, 6).point(lambda v: 225 + v // 10)
    img = ImageChops.multiply(img, Image.merge("RGB", [tex] * 3))
    img.save(path, quality=92)


# ---------------------------------------------------------------- rug
def make_rug(path):
    W, H = 1400, 1000
    img = Image.new("RGB", (W, H), (180, 70, 50))
    d = ImageDraw.Draw(img)
    cols = [(196, 78, 52), (236, 178, 70), (40, 64, 104), (240, 226, 200), (150, 50, 40), (70, 130, 120)]
    for i, inset in enumerate([0, 40, 70, 110, 130]):
        d.rectangle([inset, inset, W - inset, H - inset], fill=cols[i % len(cols)])
    # diamond field
    for j in range(5):
        for i in range(9):
            cx = 200 + i * 125
            cy = 230 + j * 135
            if cx > W - 180 or cy > H - 180:
                continue
            s = 55
            d.polygon([(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)], fill=cols[(i + j) % 3 + (0 if (i + j) % 2 else 3) % 3])
            d.polygon([(cx, cy - s / 2), (cx + s / 2, cy), (cx, cy + s / 2), (cx - s / 2, cy)], fill=cols[3])
            d.rectangle([cx - 6, cy - 6, cx + 6, cy + 6], fill=cols[2])
    # zig-zag border band
    for x in range(70, W - 70, 40):
        d.polygon([(x, 70), (x + 20, 100), (x + 40, 70)], fill=cols[1])
        d.polygon([(x, H - 70), (x + 20, H - 100), (x + 40, H - 70)], fill=cols[1])
    n = _noise_layer(W, H, 3, 12).point(lambda v: 205 + v // 5)
    img = ImageChops.multiply(img, Image.merge("RGB", [n] * 3))
    img.save(path, quality=92)


# ---------------------------------------------------------------- pizza box lid (cartoon, no words)
def make_pizzabox(path):
    W = 800
    img = Image.new("RGB", (W, W), (214, 178, 128))
    d = ImageDraw.Draw(img)
    n = _noise_layer(W, W, 4, 21).point(lambda v: 215 + v // 7)
    img = ImageChops.multiply(img, Image.merge("RGB", [n] * 3))
    d = ImageDraw.Draw(img)
    d.ellipse([220, 220, 580, 580], fill=(206, 40, 36))
    d.ellipse([250, 250, 550, 550], fill=(246, 196, 70))
    for (x, y) in [(330, 320), (460, 340), (390, 450), (300, 430), (480, 470)]:
        d.ellipse([x - 26, y - 26, x + 26, y + 26], fill=(190, 40, 40))
    d.line([(400, 250), (400, 550)], fill=(206, 40, 36), width=8)
    d.line([(250, 400), (550, 400)], fill=(206, 40, 36), width=8)
    grease = _noise_layer(W, W, 90, 3).point(lambda v: max(0, (v - 190) * 2))
    img = Image.composite(Image.new("RGB", (W, W), (170, 128, 80)), img, grease)
    img.save(path, quality=90)


def make_all(force=False):
    os.makedirs(OUT, exist_ok=True)
    jobs = {"sky.jpg": make_sky, "city.png": make_city, "screen.png": make_screen, "sketch.jpg": make_sketch,
            "painting.jpg": make_painting, "rug.jpg": make_rug, "pizzabox.jpg": make_pizzabox}
    for name, fn in jobs.items():
        if force or not os.path.exists(_p(name)):
            fn(_p(name))
    return {k: _p(k) for k in jobs}


if __name__ == "__main__":
    make_all(force=True)
