#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast — v2 renderer.

Concept (ORIGINAL, not a copy of v1 or of the neighbour cluster):
"The One-Egg Shakshuka" — one egg poached in spiced tomato-pepper
sauce in a small cast-iron skillet, crumbled feta, parsley, chili,
two thick slices of crusty bread for dipping, espresso on a rustic
wooden table in warm morning light, steam rising.

Why this beats v1 (audit): v1 was a flat cartoon top-down plate —
sunny-side egg + toast soldiers + tomato + hash brown, R1 #444/1067
then R2 #549/1496 (score 526k -> 482k). The neighbour band is a
cluster of "sunrise / nest / rice / tornado omelette" titles. v2
leaves that cluster entirely: a rich red sauce + one glossy yolk
gives the strongest colour contrast on the board, the skillet reads
as a real cooked dish (not clip-art), and the single egg is the
undisputed hero of the frame — exactly what the judge brief weighs
first (appetite, clever use of ONE egg, idea, craft of shot).

Deterministic Pillow + numpy render, 1024x1024, < 1 MiB.
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SS = 2  # supersample factor
W = H = 1024 * SS
rng = random.Random(20261206)
nprng = np.random.default_rng(20261206)


def lerp(a, b, t):
    return a + (b - a) * t


def blob_points(cx, cy, r, n=64, wobble=0.14, seed=1):
    """Organic closed blob: radius modulated by a few sine waves."""
    r2 = random.Random(seed)
    phases = [r2.uniform(0, 2 * math.pi) for _ in range(3)]
    freqs = [2, 3, 5]
    amps = [wobble, wobble * 0.6, wobble * 0.35]
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = r * (1 + sum(am * math.sin(fr * a + ph)
                          for fr, am, ph in zip(freqs, amps, phases)))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def radial_gradient(size, inner, outer, cx=None, cy=None):
    """RGBA radial gradient image (inner at centre -> outer at edge)."""
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx = w / 2 if cx is None else cx
    cy = h / 2 if cy is None else cy
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    d = np.clip(d / (0.5 * math.hypot(w, h)), 0, 1)
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    for ch in range(4):
        arr[:, :, ch] = (inner[ch] + (outer[ch] - inner[ch]) * d).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def wood_table():
    """Warm rustic wood planks with grain, knots and morning light."""
    base = np.zeros((H, W, 3), dtype=np.float32)
    # plank bands (horizontal)
    plank_h = H // 5
    tones = [(122, 78, 44), (138, 90, 52), (112, 70, 40),
             (146, 96, 56), (128, 82, 46)]
    for i, t in enumerate(tones):
        base[i * plank_h:(i + 1) * plank_h, :, :] = t
    # grain: horizontal sinusoidal streaks + fine noise
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    grain = np.sin(yy * 0.012 + 3.0 * np.sin(xx * 0.0016)) * 9
    grain += np.sin(yy * 0.05 + xx * 0.002) * 5
    noise = nprng.normal(0, 3, (H, W, 1))
    base += grain[:, :, None] + noise
    # plank seams
    for i in range(1, 5):
        y = i * plank_h
        base[y - 2:y + 2, :, :] -= 26
    # warm light from top-left
    lx, ly = W * 0.18, H * 0.10
    d = np.sqrt((xx - lx) ** 2 + (yy - ly) ** 2) / (0.9 * W)
    glow = np.clip(1 - d, 0, 1) ** 2 * 42
    base += glow[:, :, None]
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB")
    # a couple of knots
    dr = ImageDraw.Draw(img, "RGBA")
    for (kx, ky, kr) in [(W * 0.86, H * 0.88, 26), (W * 0.10, H * 0.62, 20)]:
        for j in range(4, 0, -1):
            dr.ellipse([kx - kr * j / 4 * SS * 0 + (kr * j / 4) * -1,
                        ky - kr * j / 5, kx + kr * j / 4, ky + kr * j / 5],
                       outline=(70, 42, 22, 90), width=3)
    return img.convert("RGBA")


def soft_shadow(canvas, box, blur, alpha=110):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(layer)
    dr.ellipse(box, fill=(20, 10, 5, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    canvas.alpha_composite(layer)


def steam_layer():
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(layer)
    cx0, cy0 = W * 0.47, H * 0.50 - 330 * SS  # just above the skillet rim
    for k, (dx, amp, wdt, al) in enumerate(
            [(-70, 26, 15, 46), (0, 34, 19, 60), (75, 24, 14, 42)]):
        pts = []
        for t in range(0, 101):
            y = cy0 - t * 1.5 * SS
            x = cx0 + dx * SS + amp * SS * math.sin(t * 0.09 + k * 1.7) * (t / 100)
            pts.append((x, y))
        dr.line(pts, fill=(255, 250, 240, al), width=wdt * SS, joint="curve")
    return layer.filter(ImageFilter.GaussianBlur(9 * SS))


def main():
    img = wood_table()
    dr = ImageDraw.Draw(img, "RGBA")

    # ---- linen napkin, bottom-left corner, slightly rotated ----
    nap = Image.new("RGBA", (420 * SS, 320 * SS), (0, 0, 0, 0))
    nd = ImageDraw.Draw(nap)
    nd.rounded_rectangle([6, 6, 420 * SS - 6, 320 * SS - 6], radius=18 * SS,
                         fill=(238, 228, 205, 255), outline=(200, 185, 155, 255),
                         width=3 * SS)
    # weave: fine cross-hatch
    for x in range(0, 420 * SS, 14 * SS):
        nd.line([(x, 0), (x, 320 * SS)], fill=(210, 196, 165, 60), width=2)
    for y in range(0, 320 * SS, 14 * SS):
        nd.line([(0, y), (420 * SS, y)], fill=(210, 196, 165, 60), width=2)
    # blue stripe near the edge
    nd.rectangle([10, 250 * SS, 420 * SS - 10, 268 * SS], fill=(96, 130, 170, 220))
    nap = nap.rotate(8, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh.alpha_composite(nap, (int(-60 * SS), int(H - 330 * SS)))
    sh = sh.filter(ImageFilter.GaussianBlur(6 * SS))
    shd = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shd)
    sd.rectangle([0, H - 330 * SS, 420 * SS, H], fill=(20, 10, 5, 60))
    img.alpha_composite(shd.filter(ImageFilter.GaussianBlur(10 * SS)))
    img.alpha_composite(nap, (int(-60 * SS), int(H - 330 * SS)))

    # ---- cast-iron skillet (centre, slightly left) ----
    scx, scy, sr = W * 0.47, H * 0.50, 330 * SS
    soft_shadow(img, [scx - sr - 10, scy - sr + 46 * SS, scx + sr + 60 * SS,
                      scy + sr + 60 * SS], 22 * SS, alpha=120)
    # handle to the lower-right, fully inside the frame, with a hole
    hx0, hy0 = scx + sr * 0.72, scy + sr * 0.28
    hx1, hy1 = scx + sr * 1.28, scy + sr * 0.62
    dr.rounded_rectangle([hx0, hy0, hx1, hy1], radius=26 * SS,
                         fill=(30, 28, 30, 255))
    dr.rounded_rectangle([hx0, hy0, hx1, hy1], radius=26 * SS,
                         outline=(88, 84, 86, 255), width=3 * SS)
    dr.line([hx0 + 6 * SS, hy0 + 5 * SS, hx1 - 6 * SS, hy1 - 30 * SS],
            fill=(120, 116, 118, 90), width=3 * SS)
    dr.ellipse([hx1 - 34 * SS, (hy0 + hy1) / 2 - 11 * SS,
                hx1 - 12 * SS, (hy0 + hy1) / 2 + 11 * SS],
               fill=(110, 72, 44, 255))
    # pan body: radial iron gradient
    pan = radial_gradient((int(sr * 2), int(sr * 2)), (58, 56, 60, 255),
                          (16, 15, 17, 255))
    mask = Image.new("L", (int(sr * 2), int(sr * 2)), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, int(sr * 2), int(sr * 2)], fill=255)
    img.paste(pan, (int(scx - sr), int(scy - sr)), mask)
    # rim highlight (top-left arc)
    dr.arc([scx - sr, scy - sr, scx + sr, scy + sr], start=150, end=300,
           fill=(150, 145, 150, 130), width=6 * SS)

    # ---- sauce: rich tomato-pepper, inside the pan ----
    sauce_r = sr * 0.88
    sauce = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd2 = ImageDraw.Draw(sauce)
    sd2.ellipse([scx - sauce_r, scy - sauce_r, scx + sauce_r, scy + sauce_r],
                fill=(178, 44, 26, 255))
    # tomato chunks / onion / pepper texture (small, dense, low contrast)
    for _ in range(340):
        a = rng.uniform(0, 2 * math.pi)
        rr = math.sqrt(rng.random()) * sauce_r * 0.94
        x, y = scx + rr * math.cos(a), scy + rr * math.sin(a)
        r = rng.uniform(4, 15) * SS
        col = rng.choice([(198, 66, 36), (158, 34, 20), (214, 88, 42),
                          (184, 56, 28), (170, 42, 24), (222, 108, 54)])
        sd2.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7],
                    fill=col + (rng.randint(130, 205),))
    # oil sheen arcs
    for _ in range(14):
        a0 = rng.uniform(0, 2 * math.pi)
        r0 = rng.uniform(sauce_r * 0.3, sauce_r * 0.85)
        sd2.arc([scx - r0, scy - r0, scx + r0, scy + r0],
                start=math.degrees(a0), end=math.degrees(a0) + rng.uniform(25, 70),
                fill=(255, 170, 90, 70), width=4 * SS)
    sauce = sauce.filter(ImageFilter.GaussianBlur(2 * SS))
    img.alpha_composite(sauce)

    # ---- THE EGG: white blob + one glossy yolk ----
    ecx, ecy = scx - 30 * SS, scy - 20 * SS
    # soft shadow under the white
    soft_shadow(img, [ecx - 210 * SS, ecy - 150 * SS, ecx + 210 * SS, ecy + 190 * SS],
                14 * SS, alpha=70)
    white = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(white)
    wd.polygon(blob_points(ecx, ecy, 205 * SS, seed=7), fill=(253, 246, 236, 245))
    wd.polygon(blob_points(ecx + 12 * SS, ecy + 8 * SS, 175 * SS, seed=11),
               fill=(255, 251, 244, 245))
    white = white.filter(ImageFilter.GaussianBlur(3 * SS))
    img.alpha_composite(white)
    # yolk: radial gradient dome
    yr = 108 * SS
    yolk = radial_gradient((int(yr * 2), int(yr * 2)),
                           (255, 214, 74, 255), (238, 138, 18, 255),
                           cx=yr * 0.85, cy=yr * 0.8)
    ymask = Image.new("L", (int(yr * 2), int(yr * 2)), 0)
    ImageDraw.Draw(ymask).ellipse([0, 0, int(yr * 2), int(yr * 2)], fill=255)
    img.paste(yolk, (int(ecx - yr), int(ecy - yr)), ymask)
    dr = ImageDraw.Draw(img, "RGBA")
    # yolk specular highlight (soft, irregular) + rim light
    dr.ellipse([ecx - 46 * SS, ecy - 58 * SS, ecx + 14 * SS, ecy - 4 * SS],
               fill=(255, 242, 200, 170))
    dr.ellipse([ecx - 24 * SS, ecy - 36 * SS, ecx + 6 * SS, ecy - 14 * SS],
               fill=(255, 250, 225, 200))
    dr.arc([ecx - yr, ecy - yr, ecx + yr, ecy + yr], start=200, end=340,
           fill=(255, 190, 60, 160), width=5 * SS)

    # ---- garnish: parsley, feta, chili, pepper ----
    for _ in range(90):
        a = rng.uniform(0, 2 * math.pi)
        rr = math.sqrt(rng.random()) * sauce_r * 0.92
        x, y = scx + rr * math.cos(a), scy + rr * math.sin(a)
        # keep the yolk clear
        if math.hypot(x - ecx, y - ecy) < yr * 1.05:
            continue
        r = rng.uniform(3, 7) * SS
        kind = rng.random()
        if kind < 0.45:  # parsley
            dr.polygon(blob_points(x, y, r, n=8, wobble=0.3, seed=rng.randint(1, 999)),
                       fill=(34, 110, 44, 235))
        elif kind < 0.75:  # feta crumble
            dr.rectangle([x - r, y - r * 0.8, x + r, y + r * 0.8],
                         fill=(250, 246, 235, 240))
        elif kind < 0.9:  # chili flakes
            dr.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6],
                       fill=(140, 20, 10, 230))
        else:  # black pepper
            dr.ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6],
                       fill=(30, 20, 15, 230))
    # a few herb flecks on the white itself
    for _ in range(10):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(yr * 1.15, 185 * SS)
        x, y = ecx + rr * math.cos(a), ecy + rr * math.sin(a)
        r = rng.uniform(3, 6) * SS
        dr.polygon(blob_points(x, y, r, n=8, wobble=0.3, seed=rng.randint(1, 999)),
                   fill=(34, 110, 44, 235))

    # ---- crusty bread, two slices leaning on the pan's lower-right ----
    for (bx, by, ang, s) in [(W * 0.76, H * 0.86, -18, 0.85),
                             (W * 0.88, H * 0.79, -34, 0.78)]:
        bw, bh = int(150 * SS * s), int(210 * SS * s)
        sl = Image.new("RGBA", (bw + 40 * SS, bh + 40 * SS), (0, 0, 0, 0))
        sd3 = ImageDraw.Draw(sl)
        sd3.rounded_rectangle([14 * SS, 14 * SS, bw + 20 * SS, bh + 20 * SS],
                              radius=34 * SS, fill=(196, 128, 52, 255))
        sd3.rounded_rectangle([26 * SS, 26 * SS, bw + 8 * SS, bh + 8 * SS],
                              radius=26 * SS, fill=(243, 222, 178, 255))
        # crumb speckle
        for _ in range(70):
            x = rng.uniform(34 * SS, bw)
            y = rng.uniform(34 * SS, bh)
            r = rng.uniform(2, 5) * SS
            sd3.ellipse([x - r, y - r, x + r, y + r],
                        fill=(214, 186, 138, 200))
        # toasted edge shading
        sd3.rounded_rectangle([14 * SS, 14 * SS, bw + 20 * SS, bh + 20 * SS],
                              radius=34 * SS, outline=(140, 84, 30, 160), width=4 * SS)
        sl = sl.rotate(ang, expand=True, resample=Image.BICUBIC)
        img.alpha_composite(sl, (int(bx - bw / 2), int(by - bh / 2)))

    # ---- espresso cup, top-right ----
    ccx, ccy, cr = W * 0.88, H * 0.13, 62 * SS
    soft_shadow(img, [ccx - cr, ccy - cr + 26 * SS, ccx + cr + 30 * SS,
                      ccy + cr + 26 * SS], 10 * SS, alpha=90)
    dr.ellipse([ccx - cr, ccy - cr, ccx + cr, ccy + cr], fill=(245, 238, 224, 255))
    dr.ellipse([ccx - cr, ccy - cr, ccx + cr, ccy + cr],
               outline=(200, 186, 160, 255), width=3 * SS)
    dr.ellipse([ccx - cr * 0.78, ccy - cr * 0.78, ccx + cr * 0.78, ccy + cr * 0.78],
               fill=(52, 28, 14, 255))
    dr.ellipse([ccx - cr * 0.78, ccy - cr * 0.78, ccx + cr * 0.78, ccy + cr * 0.78],
               outline=(30, 16, 8, 255), width=2 * SS)
    dr.ellipse([ccx - 12 * SS, ccy - 16 * SS, ccx + 14 * SS, ccy + 6 * SS],
               fill=(120, 72, 38, 200))
    # handle
    dr.arc([ccx + cr * 0.55, ccy - cr * 0.55, ccx + cr * 1.35, ccy + cr * 0.55],
           start=270, end=90, fill=(245, 238, 224, 255), width=10 * SS)

    # ---- steam above the skillet ----
    img.alpha_composite(steam_layer())

    # ---- finish: downscale, vignette, warm grade, grain ----
    img = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    arr = np.asarray(img).astype(np.float32)
    yy, xx = np.mgrid[0:1024, 0:1024].astype(np.float32)
    d = np.sqrt((xx - 512) ** 2 + (yy - 512) ** 2) / 724.0
    vig = 1 - 0.16 * np.clip(d - 0.55, 0, 1) ** 2
    arr *= vig[:, :, None]
    arr[:, :, 0] *= 1.02  # warm
    arr[:, :, 2] *= 0.98
    arr += nprng.normal(0, 0.8, arr.shape)
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    out.save(os.path.join(HERE, "entry.jpg"), quality=90, optimize=True,
             progressive=True)
    print("wrote", os.path.join(HERE, "entry.jpg"),
          os.path.getsize(os.path.join(HERE, "entry.jpg")), "bytes")


if __name__ == "__main__":
    main()
