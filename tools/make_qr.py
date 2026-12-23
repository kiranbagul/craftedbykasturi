"""Make the branded QR code for the website.

Usage (from repo root):  python3 tools/make_qr.py [--fonts DIR]
Needs: pip3 install segno pillow  (opencv-python is optional, used to verify the code scans)
Fonts (Google Fonts TTFs) in --fonts DIR: PinyonScript-Regular.ttf, CormorantGaramond-VF.ttf
(variable), CormorantGaramond-Italic.ttf, Jost-Regular.ttf, Jost-Light.ttf.
Writes qr/kasturi-qr.png (code only) and qr/kasturi-qr-card.png (printable card).
"""
import argparse
import math
from pathlib import Path

import segno
from PIL import Image, ImageDraw, ImageFont

URL = "https://www.kiranbagul.com/craftedbykasturi/"
ROOT = Path(__file__).resolve().parent.parent
LOGO = ROOT / "images/brand/logo-circle.png"
OUT = ROOT / "qr"

# Palette from styles.css. Dots stay dark so phones read them easily.
CREAM = (248, 241, 234)
PAPER = (255, 250, 245)
LINE = (229, 213, 203)
ROSE = (166, 92, 88)
ROSE_DEEP = (138, 70, 67)
COCOA = (58, 41, 37)
SAGE = (125, 143, 109)
SAGE_DEEP = (86, 102, 74)
MUTED = (117, 96, 90)

M = 48          # pixels per module
QUIET = 4       # quiet-zone modules (QR spec minimum)
LOGO_FRAC = 0.27
FINDER_R = (0.25, 0.1, 1.5)   # corner radii (modules) of the finder squares: outer, gap, centre


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def is_finder(r, c, n):
    return (r < 7 and c < 7) or (r < 7 and c >= n - 7) or (r >= n - 7 and c < 7)


def render_qr():
    qr = segno.make(URL, error="h", boost_error=False)
    matrix = [list(row) for row in qr.matrix]
    n = len(matrix)
    size = (n + 2 * QUIET) * M
    img = Image.new("RGB", (size, size), PAPER)
    d = ImageDraw.Draw(img)

    # Keep a round clear area for the logo (error level H restores the covered modules).
    cx = cy = size / 2
    clear_r = size * LOGO_FRAC / 2 + M * 0.6

    for r in range(n):
        for c in range(n):
            if not matrix[r][c] or is_finder(r, c, n):
                continue
            x = (c + QUIET) * M
            y = (r + QUIET) * M
            mx, my = x + M / 2, y + M / 2
            if math.hypot(mx - cx, my - cy) < clear_r:
                continue
            # diagonal rose -> cocoa gradient
            t = (r + c) / (2 * n)
            col = lerp(ROSE_DEEP, COCOA, t)
            pad = M * 0.08
            d.ellipse((x + pad, y + pad, x + M - pad, y + M - pad), fill=col)

    # Finder patterns: softly rounded squares in brand colours. Very round corners
    # stop some decoders, so only change FINDER_R if verify() still passes.
    for (fr, fc) in [(0, 0), (0, n - 7), (n - 7, 0)]:
        x = (fc + QUIET) * M
        y = (fr + QUIET) * M
        d.rounded_rectangle((x, y, x + 7 * M, y + 7 * M), radius=M * FINDER_R[0], fill=ROSE_DEEP)
        d.rounded_rectangle((x + M, y + M, x + 6 * M, y + 6 * M), radius=M * FINDER_R[1], fill=PAPER)
        d.rounded_rectangle((x + 2 * M, y + 2 * M, x + 5 * M, y + 5 * M), radius=M * FINDER_R[2], fill=COCOA)

    # Logo in the centre with a thin ring.
    logo_d = round(size * LOGO_FRAC)
    ring = round(M * 0.35)
    d.ellipse((cx - logo_d / 2 - ring, cy - logo_d / 2 - ring, cx + logo_d / 2 + ring, cy + logo_d / 2 + ring),
              fill=PAPER, outline=LINE, width=max(2, M // 10))
    logo = Image.open(LOGO).convert("RGBA").resize((logo_d, logo_d), Image.LANCZOS)
    img.paste(logo, (round(cx - logo_d / 2), round(cy - logo_d / 2)), logo)
    return img, n


def flower(d, cx, cy, s, color, width):
    """The little four-petal flower used across the site."""
    for dx, dy, rx, ry in [(0, -1, .5, .8), (0, 1, .5, .8), (-1, 0, .8, .5), (1, 0, .8, .5)]:
        ex, ey = cx + dx * s, cy + dy * s
        d.ellipse((ex - rx * s, ey - ry * s, ex + rx * s, ey + ry * s), outline=color, width=width)
    d.ellipse((cx - .34 * s, cy - .34 * s, cx + .34 * s, cy + .34 * s), fill=color)


def arch_path(x0, y0, x1, y1, corner, steps=90):
    """Closed outline of an arch: semicircle top, straight sides, rounded bottom corners."""
    r = (x1 - x0) / 2
    cx, cy = x0 + r, y0 + r
    pts = [(cx + r * math.cos(math.pi + math.pi * k / steps), cy + r * math.sin(math.pi + math.pi * k / steps))
           for k in range(steps + 1)]
    for (ccx, ccy), start in [((x1 - corner, y1 - corner), 0), ((x0 + corner, y1 - corner), 90)]:
        pts += [(ccx + corner * math.cos(math.radians(start + 90 * k / 20)),
                 ccy + corner * math.sin(math.radians(start + 90 * k / 20))) for k in range(21)]
    pts.append(pts[0])
    return pts


def dashed(d, pts, color, width, dash, gap):
    """Draw a polyline as evenly spaced dashes (a 'stitched' line)."""
    period, t = dash + gap, 0.0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        seg = math.hypot(bx - ax, by - ay)
        pos = 0.0
        while pos < seg:
            phase = t % period
            run = (dash - phase) if phase < dash else (period - phase)
            step = min(run, seg - pos)
            if phase < dash and step > 0:
                f0, f1 = pos / seg, (pos + step) / seg
                d.line((ax + (bx - ax) * f0, ay + (by - ay) * f0, ax + (bx - ax) * f1, ay + (by - ay) * f1),
                       fill=color, width=width)
            pos += step
            t += step


def text_center(d, y, text, font, fill, width, tracking=0):
    if tracking:
        chars = [(ch, d.textlength(ch, font=font)) for ch in text]
        total = sum(w for _, w in chars) + tracking * (len(chars) - 1)
        x = (width - total) / 2
        for ch, w in chars:
            d.text((x, y), ch, font=font, fill=fill)
            x += w + tracking
    else:
        w = d.textlength(text, font=font)
        d.text(((width - w) / 2, y), text, font=font, fill=fill)


def make_card(qr_img, fonts):
    W, H = 1800, 2500                     # 6 x 8.3 in at 300 dpi
    card = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(card)

    def font(name, size, wght=None):
        f = ImageFont.truetype(str(fonts / name), size)
        if wght:
            f.set_variation_by_axes([wght])
        return f

    script = font("PinyonScript-Regular.ttf", 120)
    serif = font("CormorantGaramond-VF.ttf", 150, 500)
    serif_it = font("CormorantGaramond-Italic.ttf", 62)
    sans = font("Jost-Regular.ttf", 40)
    sans_small = font("Jost-Light.ttf", 34)

    # Arch-topped panel, the same shape as the site's photos.
    px0, py0, px1, py1 = 130, 130, W - 130, H - 130
    arch = Image.new("L", (W, H), 0)
    ad = ImageDraw.Draw(arch)
    r = (px1 - px0) / 2
    ad.ellipse((px0, py0, px1, py0 + 2 * r), fill=255)
    ad.rounded_rectangle((px0, py0 + r, px1, py1), radius=60, fill=255)
    shadow = Image.new("RGB", (W, H), (226, 210, 200))
    card.paste(shadow, (0, 14), arch.point(lambda v: v * 0.45))
    card.paste(Image.new("RGB", (W, H), PAPER), (0, 0), arch)

    # stitched inner outline following the arch
    inset = 28
    dashed(d, arch_path(px0 + inset, py0 + inset, px1 - inset, py1 - inset, 40), LINE, 4, 22, 16)

    # Header text
    text_center(d, 330, "Crafted by", script, SAGE_DEEP, W)
    text_center(d, 455, "Kasturi", serif, COCOA, W)
    flower(d, W / 2, 680, 26, ROSE, 4)
    d.line((W / 2 - 260, 680, W / 2 - 70, 680), fill=LINE, width=3)
    d.line((W / 2 + 70, 680, W / 2 + 260, 680), fill=LINE, width=3)

    # QR on its own soft tile
    q = 1180
    qr_small = qr_img.resize((q, q), Image.LANCZOS)
    qx, qy = (W - q) // 2, 770
    d.rounded_rectangle((qx - 10, qy - 10, qx + q + 10, qy + q + 10), radius=70, fill=PAPER, outline=LINE, width=3)
    card.paste(qr_small, (qx, qy))

    # Footer text
    text_center(d, qy + q + 70, "scan to see the collection", serif_it, ROSE_DEEP, W)
    text_center(d, qy + q + 170, "HANDMADE CROCHET  ·  KALYAN, MUMBAI", sans, MUTED, W, tracking=6)
    text_center(d, qy + q + 245, "kiranbagul.com/craftedbykasturi", sans_small, MUTED, W)

    # corner flowers
    for fx, fy, s in [(300, qy + q + 200, 28), (W - 300, qy + q + 200, 28)]:
        flower(d, fx, fy, s, SAGE, 4)
    return card


def verify(path):
    """Decode the image at several print/screen sizes with every decoder available."""
    decoders = {}
    try:
        import zxingcpp
        decoders["zxing"] = lambda im: [r.text for r in zxingcpp.read_barcodes(im)]
    except ImportError:
        pass
    try:
        import cv2
        import numpy as np
        decoders["opencv"] = lambda im: [cv2.QRCodeDetector().detectAndDecode(
            cv2.cvtColor(np.asarray(im.convert("RGB")), cv2.COLOR_RGB2BGR))[0]]
    except ImportError:
        pass
    if not decoders:
        print("  (no decoder installed: pip3 install zxing-cpp or opencv-python; scan check skipped)")
        return
    img = Image.open(path)
    for scale in (1.0, 0.7, 0.5, 0.4, 0.3, 0.22, 0.18, 0.14, 0.12):
        small = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
        for name, decode in decoders.items():
            if URL not in decode(small):
                raise SystemExit(f"{path.name}: {name} could not decode at {small.width}px wide")
    print(f"  scans OK with {', '.join(decoders)} from {img.width}px down to {round(img.width * 0.12)}px wide")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fonts", type=Path, default=ROOT / "tools/fonts")
    args = ap.parse_args()

    OUT.mkdir(exist_ok=True)
    qr_img, n = render_qr()
    qr_path = OUT / "kasturi-qr.png"
    qr_img.save(qr_path, optimize=True, dpi=(300, 300))
    print(f"{qr_path.relative_to(ROOT)}  {qr_img.width}px, version {(n - 17) // 4}, {n}x{n} modules")
    verify(qr_path)

    card = make_card(qr_img, args.fonts)
    card_path = OUT / "kasturi-qr-card.png"
    card.save(card_path, optimize=True, dpi=(300, 300))
    print(f"{card_path.relative_to(ROOT)}  {card.width}x{card.height}px")
    verify(card_path)


if __name__ == "__main__":
    main()
