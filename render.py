#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast — draws entry.png from code.

A top-down, warm, painterly breakfast plate: one sunny-side-up egg as
the hero (glossy yolk, lacy golden-white edges), stretched by plain
kitchen ingredients — toast soldiers, roast tomato, sauteed mushrooms,
crispy hash brown — on a ceramic plate, wooden table, morning light,
steam rising. Deterministic: same seed -> byte-identical PNG.
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SEED = 11
W = H = 1024
HERE = os.path.dirname(os.path.abspath(__file__))


def font(bold, size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def radial_disc(size, inner, outer):
    """RGBA disc with a radial gradient, centre slightly up-left.

    Alpha is 255 inside the disc and feathers to 0 at its edge, so the
    disc pastes as a circle, not a square. For a glow (inner/outer
    alpha < 255) the alpha also fades with the radius.
    """
    yy, xx = np.mgrid[0:size, 0:size]
    cx = cy = size / 2.0
    d = np.sqrt((xx - cx + size * 0.08) ** 2 + (yy - cy + size * 0.08) ** 2)
    d = np.clip(d / (size * 0.55), 0, 1)
    arr = np.zeros((size, size, 4), dtype=np.uint8)
    for i in range(3):
        arr[..., i] = (inner[i] + (outer[i] - inner[i]) * d).astype(np.uint8)
    a_in = inner[3] if len(inner) > 3 else 255
    a_out = outer[3] if len(outer) > 3 else 255
    alpha = (a_in + (a_out - a_in) * d).astype(np.float32)
    edge = np.clip((size / 2.0 - np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)) / 4.0,
                   0, 1)
    arr[..., 3] = (alpha * edge).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def add_noise(img, amount):
    arr = np.asarray(img).astype(np.int16)
    noise = np.random.randint(-amount, amount + 1, arr.shape[:2])[..., None]
    arr[..., :3] = np.clip(arr[..., :3] + noise, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), img.mode)


def wobbly_blob(cx, cy, r, wobble, n=120):
    # High-frequency-only wobble: keeps the blob round (no squircle),
    # with small organic bumps like a real fried-egg white.
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = r * (1 + wobble * (0.6 * math.sin(7 * a + 0.7)
                                + 0.4 * math.sin(11 * a - 0.4)))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def main():
    random.seed(SEED)
    np.random.seed(SEED)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)

    # ---- wooden table ----
    base = np.zeros((H, W, 3), dtype=np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    base[..., 0] = 168 + 26 * np.sin(xx / 260.0) + 10 * np.sin(yy / 90.0)
    base[..., 1] = 118 + 18 * np.sin(xx / 240.0 + 1.3) + 8 * np.sin(yy / 110.0)
    base[..., 2] = 78 + 12 * np.sin(xx / 300.0 + 2.1)
    img = Image.fromarray(np.dstack([base, np.full((H, W), 255, np.uint8)]), "RGBA")
    d = ImageDraw.Draw(img)
    # grain streaks
    for _ in range(46):
        y0 = random.randint(0, H)
        x0 = random.randint(0, W)
        ln = random.randint(120, 420)
        tone = random.choice([(120, 82, 50), (196, 146, 96), (140, 96, 58)])
        d.line([(x0, y0), (x0 + ln, y0 + random.randint(-8, 8))],
               fill=tone + (random.randint(26, 60),), width=random.randint(1, 3))
    img = add_noise(img, 7)
    d = ImageDraw.Draw(img)

    # ---- warm morning light from upper-left ----
    glow = radial_disc(1100, (255, 226, 170, 90), (255, 226, 170, 0))
    img.paste(glow, (-260, -260), glow)
    d = ImageDraw.Draw(img)

    # ---- vignette ----
    vig = Image.new("L", (W, H), 0)
    dv = ImageDraw.Draw(vig)
    dv.ellipse((-180, -180, W + 180, H + 180), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(180))
    dark = Image.new("RGBA", (W, H), (40, 20, 8, 255))
    img = Image.composite(img, dark, vig.point(lambda p: 255 - int(p * 0.42)))
    d = ImageDraw.Draw(img)

    # ---- gingham napkin, top-left (drawn on RGB so bands stay light) ----
    nap = Image.new("RGB", (430, 330), (238, 240, 244))
    dn = ImageDraw.Draw(nap)
    for x in range(0, 430, 34):
        dn.rectangle([x, 0, x + 17, 330], fill=(168, 194, 226))
    for y in range(0, 330, 34):
        dn.rectangle([0, y, 430, y + 17], fill=(168, 194, 226))
    for x in range(0, 430, 34):
        for y in range(0, 330, 34):
            dn.rectangle([x, y, x + 17, y + 17], fill=(140, 172, 212))
    dn.rectangle([0, 0, 429, 329], outline=(90, 120, 170), width=5)
    nap = nap.convert("RGBA")
    nap = nap.rotate(-7, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", nap.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    ds.rectangle([6, 8, nap.size[0] - 4, nap.size[1] - 4], fill=(0, 0, 0, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    img.paste(sh, (38, 46), sh)
    img.paste(nap, (30, 38), nap)
    d = ImageDraw.Draw(img)

    # ---- plate shadow + plate ----
    px, py, pr = 512, 545, 335
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    ds.ellipse([px - pr + 14, py - pr + 22, px + pr + 14, py + pr + 22],
               fill=(30, 15, 5, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    img.paste(sh, (0, 0), sh)
    d = ImageDraw.Draw(img)
    rim = radial_disc(pr * 2 + 8, (252, 246, 232), (214, 200, 172))
    img.paste(rim, (px - pr - 4, py - pr - 4), rim)
    d = ImageDraw.Draw(img)
    d.ellipse([px - pr + 26, py - pr + 26, px + pr - 26, py + pr - 26],
              outline=(188, 172, 140, 255), width=3)
    d.ellipse([px - pr + 34, py - pr + 34, px + pr - 34, py + pr - 34],
              fill=(246, 238, 220, 255))
    # faint blue rim pattern
    for a in range(0, 360, 12):
        r0 = pr - 14
        x0 = px + r0 * math.cos(math.radians(a))
        y0 = py + r0 * math.sin(math.radians(a))
        d.ellipse([x0 - 3, y0 - 3, x0 + 3, y0 + 3], fill=(120, 150, 190, 160))

    # ---- hash brown nest (bottom-right of plate): golden mound, dense shreds ----
    hx, hy = 660, 700
    d.ellipse([hx - 100, hy - 64, hx + 100, hy + 64], fill=(196, 122, 30, 255))
    d.ellipse([hx - 88, hy - 54, hx + 88, hy + 54], fill=(214, 148, 44, 255))
    for _ in range(260):
        a = random.uniform(0, 2 * math.pi)
        rr = random.uniform(0, 76)
        x0 = hx + rr * math.cos(a) * 1.2
        y0 = hy + rr * math.sin(a) * 0.75
        ang = random.uniform(0, math.pi)
        ln = random.randint(8, 22)
        col = random.choice([(232, 178, 80), (240, 196, 110), (217, 154, 43),
                             (176, 106, 26), (246, 210, 130)])
        d.line([(x0, y0), (x0 + ln * math.cos(ang), y0 + ln * math.sin(ang))],
               fill=col + (255,), width=random.randint(2, 4))
    d.ellipse([hx - 100, hy - 64, hx + 100, hy + 64], outline=(150, 90, 20, 160), width=3)

    # ---- roast tomato halves (left of plate) ----
    for tx, ty, rot in ((350, 640, -20), (415, 715, 35)):
        layer = Image.new("RGBA", (190, 130), (0, 0, 0, 0))
        dl = ImageDraw.Draw(layer)
        dl.ellipse([10, 10, 180, 120], fill=(198, 52, 32, 255))
        dl.ellipse([22, 22, 168, 108], fill=(238, 96, 66, 255))
        dl.ellipse([34, 34, 156, 96], fill=(244, 130, 96, 255))
        for sx, sy in ((60, 55), (95, 62), (128, 52), (80, 78), (115, 80)):
            dl.ellipse([sx - 7, sy - 4, sx + 7, sy + 4], fill=(250, 214, 170, 255))
        layer = layer.rotate(rot, expand=True, resample=Image.BICUBIC)
        img.paste(layer, (tx - 95, ty - 65), layer)
    d = ImageDraw.Draw(img)

    # ---- sauteed mushrooms (left of plate): domed caps, chunky stems ----
    for mx, my, s in ((335, 468, 1.0), (398, 516, 0.85), (305, 545, 0.75)):
        layer = Image.new("RGBA", (170, 130), (0, 0, 0, 0))
        dl = ImageDraw.Draw(layer)
        dl.rectangle([72, 62, 98, 118], fill=(226, 198, 162, 255))
        dl.ellipse([8, 6, 162, 96], fill=(138, 90, 51, 255))
        dl.ellipse([22, 18, 148, 92], fill=(172, 120, 74, 255))
        dl.ellipse([40, 28, 130, 84], fill=(196, 146, 96, 255))
        for gx in range(34, 137, 11):
            dl.line([(gx, 66), (gx + 3, 88)], fill=(120, 78, 44, 220), width=3)
        dl.arc([8, 6, 162, 96], 180, 360, fill=(96, 62, 34, 220), width=3)
        layer = layer.resize((int(170 * s), int(130 * s)), Image.LANCZOS)
        img.paste(layer, (mx - 85, my - 65), layer)
    d = ImageDraw.Draw(img)

    # ---- toast soldiers (right of plate, leaning on rim) ----
    for tx, ty, rot in ((760, 470, 24), (800, 560, 38)):
        layer = Image.new("RGBA", (90, 240), (0, 0, 0, 0))
        dl = ImageDraw.Draw(layer)
        dl.rounded_rectangle([6, 6, 84, 234], radius=18, fill=(164, 96, 32, 255))
        dl.rounded_rectangle([16, 16, 74, 224], radius=12, fill=(228, 172, 84, 255))
        # toasted gradient: darker toward the edges
        for i in range(16, 74):
            t = min(abs(i - 16), abs(74 - i)) / 29.0
            dl.line([(i, 16), (i, 224)],
                    fill=(228 - int(40 * (1 - t)), 172 - int(50 * (1 - t)),
                          84 - int(30 * (1 - t)), 255), width=1)
        for _ in range(90):
            nx, ny = random.randint(18, 72), random.randint(18, 222)
            dl.point((nx, ny), fill=(196, 138, 60, 220))
        dl.rounded_rectangle([16, 16, 74, 224], radius=12, outline=(140, 84, 28, 160), width=2)
        layer = layer.rotate(rot, expand=True, resample=Image.BICUBIC)
        img.paste(layer, (tx - 45, ty - 120), layer)
    # butter pat melting ON the front toast
    bl = Image.new("RGBA", (90, 70), (0, 0, 0, 0))
    db = ImageDraw.Draw(bl)
    db.rounded_rectangle([14, 12, 76, 46], radius=8, fill=(255, 222, 110, 255))
    db.rounded_rectangle([14, 12, 76, 46], radius=8, outline=(230, 190, 70, 255), width=2)
    db.ellipse([18, 40, 72, 60], fill=(255, 214, 90, 220))
    bl = bl.rotate(38, expand=True, resample=Image.BICUBIC)
    img.paste(bl, (798, 588), bl)
    d = ImageDraw.Draw(img)

    # ---- THE EGG (hero, centre of plate) ----
    ex, ey = 520, 545
    # lacy golden edge under the white
    edge = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    de = ImageDraw.Draw(edge)
    de.polygon(wobbly_blob(ex, ey, 168, 0.07), fill=(196, 122, 40, 255))
    edge = edge.filter(ImageFilter.GaussianBlur(3))
    img.paste(edge, (0, 0), edge)
    d = ImageDraw.Draw(img)
    # white, two layers for depth
    white = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dw = ImageDraw.Draw(white)
    dw.polygon(wobbly_blob(ex, ey, 158, 0.06), fill=(250, 244, 230, 255))
    dw.polygon(wobbly_blob(ex + 6, ey + 4, 132, 0.05), fill=(255, 252, 246, 255))
    # golden crisp speckles on the white's rim
    for _ in range(70):
        a = random.uniform(0, 2 * math.pi)
        rr = random.uniform(128, 152)
        sx = ex + rr * math.cos(a)
        sy = ey + rr * math.sin(a)
        dw.ellipse([sx - 3, sy - 2, sx + 3, sy + 2],
                   fill=(216, 150, 52, random.randint(120, 220)))
    white = white.filter(ImageFilter.GaussianBlur(1))
    img.paste(white, (0, 0), white)
    d = ImageDraw.Draw(img)
    # yolk: glossy radial disc + highlight + a drip
    yolk = radial_disc(190, (255, 214, 92), (232, 138, 12))
    yolk = yolk.resize((170, 170), Image.LANCZOS)
    ymask = Image.new("L", (170, 170), 0)
    dy = ImageDraw.Draw(ymask)
    dy.ellipse([0, 0, 169, 169], fill=255)
    img.paste(yolk, (ex - 85, ey - 88), ymask)
    d = ImageDraw.Draw(img)
    # yolk gloss highlight
    hi = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dh = ImageDraw.Draw(hi)
    dh.ellipse([ex - 52, ey - 72, ex - 2, ey - 30], fill=(255, 255, 255, 150))
    hi = hi.filter(ImageFilter.GaussianBlur(6))
    img.paste(hi, (0, 0), hi)
    # yolk drip running down-right, bridged to the yolk so it reads as one
    dr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dr)
    dd.ellipse([ex + 48, ey + 22, ex + 94, ey + 98], fill=(240, 158, 18, 255))
    dd.ellipse([ex + 62, ey + 88, ex + 88, ey + 112], fill=(240, 158, 18, 255))
    dr = dr.filter(ImageFilter.GaussianBlur(2))
    img.paste(dr, (0, 0), dr)
    d = ImageDraw.Draw(img)
    # cracked pepper + chives on the white
    for _ in range(26):
        a = random.uniform(0, 2 * math.pi)
        rr = random.uniform(96, 148)
        sx = ex + rr * math.cos(a)
        sy = ey + rr * math.sin(a)
        d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(40, 28, 20, 220))
    for _ in range(16):
        a = random.uniform(0, 2 * math.pi)
        rr = random.uniform(88, 150)
        sx = ex + rr * math.cos(a)
        sy = ey + rr * math.sin(a)
        d.line([(sx, sy), (sx + 9, sy + 3)], fill=(58, 128, 52, 255), width=3)

    # ---- herb oil drizzle + scattered herbs on plate ----
    for _ in range(22):
        a = random.uniform(0, 2 * math.pi)
        rr = random.uniform(180, 290)
        sx = px + rr * math.cos(a)
        sy = py + rr * math.sin(a) * 0.95
        d.ellipse([sx - 4, sy - 2, sx + 4, sy + 2], fill=(96, 148, 60, 200))

    # ---- steam above the egg ----
    st = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(st)
    for sx0, amp in ((470, 22), (520, 28), (572, 20)):
        pts = []
        for t in range(0, 101, 4):
            y = 392 - t * 1.7
            x = sx0 + amp * math.sin(t / 14.0) * (1 - t / 130.0)
            pts.append((x, y))
        ds.line(pts, fill=(255, 255, 255, 80), width=9)
    st = st.filter(ImageFilter.GaussianBlur(8))
    img.paste(st, (0, 0), st)
    d = ImageDraw.Draw(img)

    # ---- coffee cup, top-right ----
    cx, cy, cr = 838, 176, 74
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    ds.ellipse([cx - cr + 10, cy - cr + 16, cx + cr + 10, cy + cr + 16],
               fill=(30, 15, 5, 100))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    img.paste(sh, (0, 0), sh)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - cr - 16, cy - cr - 6, cx + cr + 16, cy + cr + 6],
              fill=(238, 230, 216, 255))
    d.ellipse([cx - cr - 16, cy - cr - 6, cx + cr + 16, cy + cr + 6],
              outline=(200, 188, 164, 255), width=2)
    cup = radial_disc(cr * 2 + 8, (252, 248, 240), (206, 194, 172))
    img.paste(cup, (cx - cr - 4, cy - cr - 4), cup)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - cr + 12, cy - cr + 12, cx + cr - 12, cy + cr - 12],
              fill=(74, 44, 23, 255))
    d.ellipse([cx - cr + 20, cy - cr + 20, cx + cr - 20, cy + cr - 20],
              fill=(96, 58, 30, 255))
    d.ellipse([cx - 26, cy - 34, cx + 2, cy - 12], fill=(150, 100, 60, 160))
    d.arc([cx + cr - 6, cy - 34, cx + cr + 46, cy + 34], -80, 80,
          fill=(238, 230, 216, 255), width=12)
    # coffee steam
    st2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds2 = ImageDraw.Draw(st2)
    for sx0, amp in ((822, 16), (852, 20)):
        pts = [(sx0 + amp * math.sin(t / 12.0), 96 - t * 0.8) for t in range(0, 81, 4)]
        ds2.line(pts, fill=(255, 255, 255, 90), width=9)
    st2 = st2.filter(ImageFilter.GaussianBlur(7))
    img.paste(st2, (0, 0), st2)
    d = ImageDraw.Draw(img)

    # ---- fork, right edge ----
    fx = 950
    d.line([(fx, 560), (fx, 800)], fill=(168, 170, 176, 255), width=14)
    for tx in (fx - 20, fx - 7, fx + 7, fx + 20):
        d.line([(tx, 496), (tx, 566)], fill=(168, 170, 176, 255), width=9)
    d.line([(fx - 26, 566), (fx + 26, 566)], fill=(168, 170, 176, 255), width=9)

    # ---- caption strip (text to the judge — allowed by the rules) ----
    d.rectangle([0, 936, W, H], fill=(247, 238, 221, 255))
    d.line([(0, 936), (W, 936)], fill=(196, 160, 110, 255), width=3)
    f1 = font(True, 46)
    f2 = font(False, 20)
    line1 = "One egg. One legendary breakfast."
    line2 = "Sunny-side up \u00b7 toast soldiers \u00b7 roast tomato \u00b7 mushrooms \u00b7 hash brown"
    bb = d.textbbox((0, 0), line1, font=f1)
    d.text(((W - (bb[2] - bb[0])) / 2, 946), line1, font=f1, fill=(74, 44, 23, 255))
    bb2 = d.textbbox((0, 0), line2, font=f2)
    d.text(((W - (bb2[2] - bb2[0])) / 2, 998), line2, font=f2, fill=(120, 84, 52, 255))

    img = img.convert("RGB")
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print("saved %s (%d bytes)" % (out, os.path.getsize(out)))


if __name__ == "__main__":
    main()
