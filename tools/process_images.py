"""Crop, enhance, rename and export product photos for the website.

Usage (from repo root):  python3 tools/process_images.py
Needs Pillow + numpy. Reads untouched photos from originals/<category>/ and writes
images/<category>/<slug>.jpg, <slug>.webp and <slug>-640.webp.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images"
MAX_SIDE = 1400
SMALL_W = 640

# Enhancement presets. "light" for good phone photos, "lift" for dim/flat ones.
PRESETS = {
    "light": dict(clip=0.4, wb=0.0, gamma=1.0, sat=1.06, contrast=1.03, sharpen=60),
    "lift": dict(clip=0.5, wb=0.2, gamma=0.9, sat=1.06, contrast=1.04, sharpen=70),
}

# (source, category, slug, preset, crop box as fractions x0,y0,x1,y1 or None)
SOURCES = [
    ("originals/keychains/evil-eye-keychains.jpg", "keychains", "evil-eye-keychains", "light", None),
    ("originals/bag-charms/blush-bow-bag-charm.jpg", "bag-charms", "blush-bow-bag-charm", "light", None),
    ("originals/keychains/fuchsia-bow-keychain.jpg", "keychains", "fuchsia-bow-keychain", "light", None),
    ("originals/keychains/heart-keychain-trio.jpg", "keychains", "heart-keychain-trio", "light", None),
    ("originals/keychains/puffy-flower-keychains.jpg", "keychains", "puffy-flower-keychains", "light", None),
    ("originals/beanies/ribbed-beanie-trio.jpg", "beanies", "ribbed-beanie-trio", "light", None),
    ("originals/keychains/daisy-leaf-keychain.jpg", "keychains", "daisy-leaf-keychain", "light", None),
    ("originals/amigurumi/bumble-bee.jpg", "amigurumi", "bumble-bee", "light", None),
    ("originals/flowers/pink-rose-stem.jpg", "flowers", "pink-rose-stem", "light", None),
    ("originals/amigurumi/sea-turtle-keychain.jpg", "amigurumi", "sea-turtle-keychain", "light", None),
    ("originals/amigurumi/bunny-keychains.jpg", "amigurumi", "bunny-keychains", "light", None),
    ("originals/keychains/strawberry-keychains.jpg", "keychains", "strawberry-keychains", "light", None),
    ("originals/bag-charms/cherry-bag-charm.jpg", "bag-charms", "cherry-bag-charm", "light", None),
    ("originals/bag-charms/tulip-bag-charm.jpg", "bag-charms", "tulip-bag-charm", "light", None),
    ("originals/bag-charms/lily-of-the-valley-bag-charm.jpg", "bag-charms", "lily-of-the-valley-bag-charm", "light", None),
    ("originals/flowers/tulip-bouquet.jpg", "flowers", "tulip-bouquet", "light", None),
    ("originals/hair-accessories/gajra-scrunchies.jpg", "hair-accessories", "gajra-scrunchies", "light", None),
    ("originals/hair-accessories/tulip-hair-tie.jpg", "hair-accessories", "tulip-hair-tie", "light", None),
    # Older photos: dimmer, some with vignettes or screenshot borders to crop away.
    ("originals/keychains/heart-keychain-duo.jpg", "keychains", "heart-keychain-duo", "light", (0, 0.12, 1, 0.80)),
    ("originals/flowers/red-rose-stem.jpg", "flowers", "red-rose-stem", "lift", (0.07, 0.20, 0.93, 0.82)),
    ("originals/flowers/pink-tulip-stem.jpg", "flowers", "pink-tulip-stem", "lift", (0.07, 0.20, 0.93, 0.82)),
    ("originals/hair-accessories/pink-bow-hair-clip.jpg", "hair-accessories", "pink-bow-hair-clip", "lift", (0, 0.18, 1, 0.82)),
    ("originals/keychains/sunflower-keychain.jpg", "keychains", "sunflower-keychain", "light", (0, 0.15, 1, 0.85)),
    ("originals/hair-accessories/daisy-hair-tie.jpg", "hair-accessories", "daisy-hair-tie", "lift", (0.12, 0.40, 0.95, 0.88)),
    ("originals/hair-accessories/daisy-hair-clips.jpg", "hair-accessories", "daisy-hair-clips", "lift", (0.08, 0.30, 0.92, 0.78)),
    ("originals/beanies/sage-bow-beanie.jpg", "beanies", "sage-bow-beanie", "lift", (0, 0.20, 1, 0.88)),
    ("originals/keychains/evil-eye-and-flower-keychains.png", "keychains", "evil-eye-and-flower-keychains", "light", (0.01, 0.01, 0.99, 0.99)),
    ("originals/keychains/bow-and-heart-keychains.png", "keychains", "bow-and-heart-keychains", "light", (0.015, 0.015, 0.985, 0.985)),
]


def crop(im, box):
    if not box:
        return im
    w, h = im.size
    return im.crop((round(box[0] * w), round(box[1] * h), round(box[2] * w), round(box[3] * h)))


def enhance(im, clip, wb, gamma, sat, contrast, sharpen):
    a = np.asarray(im).astype(np.float32) / 255.0
    # Partial gray-world white balance to soften colour casts.
    if wb:
        means = a.reshape(-1, 3).mean(0)
        gain = means.mean() / np.maximum(means, 1e-3)
        a *= 1 + wb * (gain - 1)
    # Levels stretch on luminance (same scale for all channels keeps hues intact).
    lum = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    lo, hi = np.percentile(lum, [clip, 100 - clip])
    a = np.clip((a - lo) / max(hi - lo, 1e-3), 0, 1)
    if gamma != 1.0:
        a = a ** gamma
    im = Image.fromarray((a * 255 + 0.5).astype(np.uint8))
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Color(im).enhance(sat)
    return im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=sharpen, threshold=3))


def main():
    for src, cat, slug, preset, box in SOURCES:
        im = ImageOps.exif_transpose(Image.open(ROOT / src)).convert("RGB")
        im = enhance(crop(im, box), **PRESETS[preset])
        im.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
        d = OUT / cat
        d.mkdir(parents=True, exist_ok=True)
        im.save(d / f"{slug}.jpg", quality=84, optimize=True, progressive=True)
        im.save(d / f"{slug}.webp", quality=82, method=6)
        small = im.resize((SMALL_W, round(im.height * SMALL_W / im.width)), Image.LANCZOS)
        small.save(d / f"{slug}-640.webp", quality=80, method=6)
        print(f"{cat}/{slug}  {im.width}x{im.height}")


if __name__ == "__main__":
    main()
