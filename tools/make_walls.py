"""Generate the festive wallpapers for the Free My TV themes (noel.jpg, nouvel-an-2027.jpg).

Rendered at 2x then downsampled. Layout keeps the key motifs in the top strip and
around the widgets, which is what stays visible on the Free My TV home screen.
Usage: python make_walls.py <out_dir> <font.ttf>
"""
import math
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
S = 2  # supersampling
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
FONT = sys.argv[2] if len(sys.argv) > 2 else "Inter.ttf"


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))


def vgrad(size, stops):
    w, h = size
    col = Image.new("RGB", (1, h))
    px = col.load()
    for y in range(h):
        t = y / (h - 1)
        for i in range(len(stops) - 1):
            t0, c0 = stops[i]
            t1, c1 = stops[i + 1]
            if t0 <= t <= t1:
                c = lerp(c0, c1, (t - t0) / (t1 - t0))
                break
        px[0, y] = c
    return col.resize((w, h), Image.NEAREST)


def glow(base, xy, r, color, alpha, blur):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x, y = xy
    d.ellipse([x - r, y - r, x + r, y + r], fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(layer)


def stars(d, rnd, n, ymax, w):
    for _ in range(n):
        x, y = rnd.uniform(0, w), rnd.uniform(0, ymax) ** 1.0
        r = rnd.choice([1, 1, 1.5, 2, 2.5]) * S
        a = rnd.randint(120, 255)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 240, a))


def sparkle(d, x, y, r, color, a=255):
    """Four-point star."""
    t = r * 0.18
    d.polygon([(x, y - r), (x + t, y - t), (x + r, y), (x + t, y + t),
               (x, y + r), (x - t, y + t), (x - r, y), (x - t, y - t)], fill=color + (a,))


# ---------------------------------------------------------------- Noël

def tree(d, x, base, h, dark, snow):
    w = h * 0.42
    for i in range(4):
        top = base - h + i * h * 0.2
        bot = base - h * 0.15 + i * h * 0.02 - (3 - i) * h * 0.08
        ww = w * (0.45 + i * 0.2)
        d.polygon([(x, top), (x + ww, bot), (x - ww, bot)], fill=dark)
        # snow on the tier edges
        d.polygon([(x, top), (x + ww * 0.55, top + (bot - top) * 0.55),
                   (x + ww * 0.15, top + (bot - top) * 0.5), (x - ww * 0.2, top + (bot - top) * 0.62),
                   (x - ww * 0.5, top + (bot - top) * 0.5)], fill=snow)
    d.rectangle([x - h * 0.04, base - h * 0.16, x + h * 0.04, base], fill=(40, 26, 20))


def house(d, x, base, w, h, wall, roof, snow, light, rnd):
    d.rectangle([x, base - h, x + w, base], fill=wall)
    d.polygon([(x - w * 0.12, base - h), (x + w / 2, base - h - w * 0.55), (x + w * 1.12, base - h)], fill=roof)
    d.polygon([(x - w * 0.12, base - h), (x + w / 2, base - h - w * 0.55), (x + w * 1.12, base - h),
               (x + w * 1.05, base - h + 5 * S), (x + w / 2, base - h - w * 0.45), (x - w * 0.05, base - h + 5 * S)],
              fill=snow)
    # chimney
    d.rectangle([x + w * 0.7, base - h - w * 0.5, x + w * 0.82, base - h - w * 0.2], fill=wall)
    for i in range(2):
        wx = x + w * (0.2 + i * 0.45)
        wy = base - h * 0.62
        d.rectangle([wx, wy, wx + w * 0.2, wy + h * 0.28], fill=light)
    d.rectangle([x + w * 0.42, base - h * 0.42, x + w * 0.58, base], fill=(70, 30, 20))


def reindeer(d, x, y, s, col, phase):
    """Running reindeer silhouette facing left, origin at body center."""
    d.ellipse([x - 16 * s, y - 6 * s, x + 14 * s, y + 7 * s], fill=col)
    d.polygon([(x - 12 * s, y - 3 * s), (x - 22 * s, y - 16 * s), (x - 17 * s, y - 18 * s), (x - 6 * s, y - 4 * s)], fill=col)
    d.ellipse([x - 30 * s, y - 21 * s, x - 18 * s, y - 13 * s], fill=col)
    # antlers
    for dx in (0, 3):
        ax, ay = x - 21 * s + dx * s, y - 20 * s
        d.line([(ax, ay), (ax + 4 * s, ay - 9 * s), (ax + 9 * s, ay - 13 * s)], fill=col, width=int(1.6 * s))
        d.line([(ax + 3 * s, ay - 6 * s), (ax - 1 * s, ay - 11 * s)], fill=col, width=int(1.4 * s))
    # legs (gallop)
    sw = 5 * math.sin(phase)
    for lx, ang in ((-10, -1), (-6, -0.6), (8, 1), (12, 0.6)):
        bx, by = x + lx * s, y + 4 * s
        ex = bx + (ang * 9 + sw) * s
        d.line([(bx, by), (ex, by + 12 * s)], fill=col, width=int(2.4 * s))
    d.line([(x + 13 * s, y - 2 * s), (x + 19 * s, y - 6 * s)], fill=col, width=int(2 * s))


def santa(d, x, y, s, col):
    """Sleigh with Santa, facing left, origin at sleigh floor center."""
    # runner
    d.line([(x - 34 * s, y + 10 * s), (x + 30 * s, y + 10 * s)], fill=col, width=int(2.4 * s))
    d.arc([x - 44 * s, y - 2 * s, x - 24 * s, y + 12 * s], 90, 270, fill=col, width=int(2.4 * s))
    d.line([(x - 18 * s, y + 10 * s), (x - 16 * s, y + 2 * s)], fill=col, width=int(2 * s))
    d.line([(x + 16 * s, y + 10 * s), (x + 18 * s, y + 2 * s)], fill=col, width=int(2 * s))
    # body of sleigh
    d.polygon([(x - 30 * s, y - 8 * s), (x - 22 * s, y + 4 * s), (x + 28 * s, y + 4 * s),
               (x + 34 * s, y - 18 * s), (x + 24 * s, y - 14 * s), (x + 18 * s, y - 6 * s), (x - 18 * s, y - 6 * s)], fill=col)
    # sack
    d.ellipse([x + 6 * s, y - 26 * s, x + 30 * s, y - 4 * s], fill=col)
    # santa
    d.ellipse([x - 14 * s, y - 24 * s, x + 4 * s, y - 4 * s], fill=col)
    d.ellipse([x - 13 * s, y - 34 * s, x - 3 * s, y - 23 * s], fill=col)
    d.polygon([(x - 13 * s, y - 31 * s), (x - 2 * s, y - 32 * s), (x + 4 * s, y - 40 * s), (x + 8 * s, y - 36 * s)], fill=col)
    d.ellipse([x + 5 * s, y - 39 * s, x + 10 * s, y - 34 * s], fill=col)
    # arm holding reins
    d.line([(x - 8 * s, y - 18 * s), (x - 22 * s, y - 16 * s)], fill=col, width=int(3 * s))


def noel(path, animated=True):
    w, h = W * S, H * S
    rnd = random.Random(2512)
    img = vgrad((w, h), [(0, (8, 14, 38)), (0.55, (22, 40, 86)), (0.8, (58, 72, 120)), (1, (90, 100, 140))]).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    stars(d, rnd, 420, h * 0.7, w)

    # moon in the visible top strip, Santa crossing it
    mx, my, mr = 1010 * S, 120 * S, 86 * S
    glow(img, (mx, my), mr * 2.6, (255, 240, 200), 70, 60 * S)
    glow(img, (mx, my), mr * 1.5, (255, 245, 215), 110, 25 * S)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(255, 248, 225))
    for cx, cy, cr in ((-25, -20, 16), (22, 18, 11), (30, -30, 8), (-10, 35, 9)):
        d.ellipse([mx + cx * S - cr * S, my + cy * S - cr * S, mx + cx * S + cr * S, my + cy * S + cr * S], fill=(238, 228, 200))

    sil = (14, 18, 40)
    if animated:
        return _noel_ground(img, rnd, w, h, path, snow=False)
    _noel_santa(img, d, rnd, mx, my, sil)
    _noel_ground(img, rnd, w, h, path, snow=True)


def _noel_santa(img, d, rnd, mx, my, sil):
    sx, sy, sc = mx + 60 * S, my + 30 * S, 1.25 * S
    santa(d, sx, sy, sc, sil)
    rein = []
    for i in range(4):
        rx = sx - (70 + i * 46) * sc / S * S
        ry = sy - (6 + i * 7) * sc / S * S + (4 * S if i % 2 else 0)
        rein.append((rx, ry))
        reindeer(d, rx, ry, sc * 0.95, sil, i * 1.4)
    # reins
    d.line([(sx - 22 * sc, sy - 16 * sc)] + [(rx + 10 * sc, ry - 2 * sc) for rx, ry in rein], fill=sil, width=int(1.4 * S))
    # Rudolph's nose
    rx, ry = rein[-1]
    glow(img, (rx - 30 * sc, ry - 17 * sc), 9 * S, (255, 40, 40), 220, 5 * S)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([rx - 33 * sc, ry - 20 * sc, rx - 27 * sc, ry - 14 * sc], fill=(255, 60, 50))
    # magic dust trail behind the sleigh
    for i in range(70):
        t = i / 70
        tx = sx + 40 * S + t * 420 * S
        ty = sy - 8 * S + math.sin(t * 6) * 18 * S + t * 60 * S + rnd.uniform(-10, 10) * S
        sparkle(d, tx, ty, rnd.uniform(2, 7) * S * (1 - t * 0.6), (255, 226, 140), int(230 * (1 - t)))


def _noel_ground(img, rnd, w, h, path, snow):
    d = ImageDraw.Draw(img, "RGBA")
    # snowy hills
    for i, (base, amp, col) in enumerate([(0.72, 40, (150, 170, 210)), (0.8, 30, (190, 205, 235)), (0.88, 24, (228, 236, 250))]):
        pts = [(0, h)]
        ph = rnd.uniform(0, 6)
        for x in range(0, w + 20, 20):
            y = h * base + math.sin(x / (380 * S) + ph) * amp * S + math.sin(x / (150 * S) + ph * 2) * amp * 0.35 * S
            pts.append((x, y))
        pts.append((w, h))
        d.polygon(pts, fill=col)
        if i == 0:
            for _ in range(38):
                x = rnd.uniform(0, w)
                yb = h * base + math.sin(x / (380 * S) + ph) * amp * S + 12 * S
                tree(d, x, yb, rnd.uniform(60, 120) * S, (18, 52, 42), (235, 242, 255))
        if i == 1:
            hx = 160 * S
            while hx < w - 200 * S:
                yb = h * base + math.sin(hx / (380 * S) + ph) * amp * S + 16 * S
                house(d, hx, yb, rnd.uniform(70, 100) * S, rnd.uniform(55, 75) * S,
                      rnd.choice([(120, 40, 40), (90, 60, 45), (60, 70, 100)]), (50, 30, 35), (245, 248, 255),
                      (255, 205, 110), rnd)
                hx += rnd.uniform(240, 420) * S
            for _ in range(14):
                x = rnd.uniform(0, w)
                yb = h * base + math.sin(x / (380 * S) + ph) * amp * S + 14 * S
                tree(d, x, yb, rnd.uniform(90, 150) * S, (16, 70, 50), (240, 246, 255))

    # falling snow (only for the static version: the app animates it otherwise)
    for depth, n, rmin, rmax, blur, a in (((0, 700, 1.0, 2.0, 0, 170), (1, 260, 2.2, 3.6, 1, 210), (2, 70, 4.5, 8.0, 3, 230)) if snow else ()):
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        for _ in range(n):
            x, y = rnd.uniform(0, w), rnd.uniform(0, h)
            r = rnd.uniform(rmin, rmax) * S
            ld.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, a))
        if blur:
            layer = layer.filter(ImageFilter.GaussianBlur(blur * S))
        img.alpha_composite(layer)

    img.convert("RGB").resize((W, H), Image.LANCZOS).save(path, quality=90, optimize=True, progressive=True)


# ---------------------------------------------------------------- Nouvel an

def firework(img, rnd, x, y, r, cols):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    n = rnd.randint(34, 48)
    for i in range(n):
        a = i / n * 2 * math.pi + rnd.uniform(-0.06, 0.06)
        rr = r * rnd.uniform(0.7, 1.0)
        col = rnd.choice(cols)
        steps = 9
        for k in range(1, steps + 1):
            t = k / steps
            px = x + math.cos(a) * rr * t
            py = y + math.sin(a) * rr * t + (t ** 2) * r * 0.22  # gravity droop
            s = (0.8 + 2.0 * t) * S
            d.ellipse([px - s, py - s, px + s, py + s], fill=col + (int(30 + 225 * t ** 1.5),))
        ex = x + math.cos(a) * rr
        ey = y + math.sin(a) * rr + r * 0.22
        if rnd.random() < 0.5:
            sparkle(d, ex, ey, rnd.uniform(4, 9) * S, (255, 255, 240), 255)
    halo = layer.filter(ImageFilter.GaussianBlur(10 * S))
    img.alpha_composite(halo)
    img.alpha_composite(halo)
    img.alpha_composite(layer)
    glow(img, (x, y), r * 0.35, cols[0], 90, r * 0.25)


def nouvel_an(path, animated=True):
    w, h = W * S, H * S
    rnd = random.Random(2027)
    img = vgrad((w, h), [(0, (5, 6, 18)), (0.6, (22, 18, 58)), (0.85, (60, 34, 96)), (1, (110, 60, 110))]).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    stars(d, rnd, 500, h * 0.8, w)

    gold = [(255, 205, 90), (255, 232, 160), (255, 180, 60)]
    pink = [(255, 90, 170), (255, 160, 210), (230, 60, 140)]
    cyan = [(90, 220, 255), (170, 240, 255), (60, 170, 255)]
    violet = [(180, 120, 255), (220, 190, 255), (140, 90, 255)]
    silver = [(240, 240, 255), (200, 210, 240), (255, 255, 255)]
    if not animated:  # the app launches real fireworks otherwise
        for (x, y, r, c) in ((330, 150, 170, gold), (1660, 170, 190, pink), (640, 470, 140, cyan),
                             (1290, 420, 160, violet), (130, 560, 110, silver), (1820, 560, 120, gold),
                             (980, 640, 100, pink), (1500, 760, 90, cyan)):
            firework(img, rnd, x * S, y * S, r * S, c)
        d = ImageDraw.Draw(img, "RGBA")
        # rising rocket trails
        for x0 in (640, 1290, 980):
            for k in range(40):
                t = k / 40
                d.ellipse([x0 * S - 2 * S, (1000 - t * 300) * S, x0 * S + 2 * S, (1000 - t * 300) * S + 4 * S],
                          fill=(255, 220, 150, int(200 * t)))

    d = ImageDraw.Draw(img, "RGBA")

    # skyline
    base = h * 0.93
    x = 0
    while x < w:
        bw = rnd.uniform(50, 120) * S
        bh = rnd.uniform(40, 130) * S
        d.rectangle([x, base - bh, x + bw, h], fill=(12, 10, 28))
        for wy in range(int(base - bh + 12 * S), int(h), int(20 * S)):
            for wx in range(int(x + 8 * S), int(x + bw - 12 * S), int(18 * S)):
                if rnd.random() < 0.22:
                    d.rectangle([wx, wy, wx + 7 * S, wy + 9 * S], fill=(255, 214, 120, rnd.randint(110, 220)))
        x += bw + rnd.uniform(4, 30) * S
    # Eiffel-ish spire for Paris vibes
    tx = 1120 * S
    d.polygon([(tx, base - 360 * S), (tx + 60 * S, h), (tx + 34 * S, h), (tx, base - 160 * S), (tx - 34 * S, h), (tx - 60 * S, h)], fill=(12, 10, 28))
    d.rectangle([tx - 40 * S, base - 90 * S, tx + 40 * S, base - 80 * S], fill=(12, 10, 28))
    d.rectangle([tx - 24 * S, base - 210 * S, tx + 24 * S, base - 202 * S], fill=(12, 10, 28))
    for _ in range(40):
        yy = rnd.uniform(base - 340 * S, base)
        sparkle(d, tx + rnd.uniform(-1, 1) * (yy - (base - 360 * S)) * 0.15, yy, rnd.uniform(3, 7) * S, (255, 235, 170), 255)

    # "2027" in gold in the top strip, between greeting and icons
    font = ImageFont.truetype(FONT, 150 * S)
    try:
        font.set_variation_by_name("Black")
    except Exception:
        pass
    text = "2027"
    bb = d.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    tx0, ty0 = (w - tw) / 2 - bb[0], 40 * S - bb[1]
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).text((tx0, ty0), text, font=font, fill=255)
    halo = Image.new("RGBA", (w, h), (255, 190, 70, 0))
    halo.putalpha(mask.filter(ImageFilter.GaussianBlur(22 * S)).point(lambda v: int(v * 0.9)))
    img.alpha_composite(halo)
    goldtex = vgrad((w, h), [(0, (255, 244, 200)), (0.07, (255, 214, 110)), (0.12, (200, 140, 40)), (0.18, (255, 226, 150)), (1, (255, 226, 150))]).convert("RGBA")
    goldtex.putalpha(mask)
    img.alpha_composite(goldtex)
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(60):
        px, py = rnd.uniform(tx0, tx0 + tw), rnd.uniform(ty0 + bb[1], ty0 + bb[3])
        if mask.getpixel((int(px), int(py))) > 128:
            sparkle(d, px, py, rnd.uniform(3, 8) * S, (255, 255, 245), 230)

    # glitter / paillettes and confetti everywhere
    for _ in range(300 if animated else 900):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        col = rnd.choice([(255, 215, 110), (255, 240, 190), (240, 240, 255), (255, 150, 200), (160, 220, 255)])
        if rnd.random() < 0.12:
            sparkle(d, x, y, rnd.uniform(4, 12) * S, col, rnd.randint(170, 255))
        elif rnd.random() < 0.4:
            a = rnd.uniform(0, math.pi)
            l = rnd.uniform(4, 9) * S
            d.line([(x - math.cos(a) * l, y - math.sin(a) * l), (x + math.cos(a) * l, y + math.sin(a) * l)], fill=col + (200,), width=int(3 * S))
        else:
            r = rnd.uniform(0.8, 2.2) * S
            d.ellipse([x - r, y - r, x + r, y + r], fill=col + (rnd.randint(120, 255),))

    img.convert("RGB").resize((W, H), Image.LANCZOS).save(path, quality=90, optimize=True, progressive=True)


if __name__ == "__main__":
    # Animated themes (app build 1.2-fx and later): the snow, Santa and fireworks are drawn live.
    noel(f"{OUT}/noel.jpg")
    nouvel_an(f"{OUT}/nouvel-an-2027.jpg")
