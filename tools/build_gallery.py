"""Regenerate the gallery cards inside index.html.

Usage (from repo root):  python3 tools/build_gallery.py
Edit ITEMS below to add, remove or reorder products, then re-run.
Images must already exist in images/<category>/ (see process_images.py).
"""
import html
import re
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"

LABELS = {
    "keychains": "Keychain",
    "bag-charms": "Bag Charm",
    "flowers": "Forever Flower",
    "amigurumi": "Amigurumi",
    "hair-accessories": "Hair Accessory",
    "beanies": "Beanie",
}

# (folder, slug, title, extra filter tags, short description) in display order.
ITEMS = [
    ("flowers", "tulip-bouquet", "Forever Tulip Bouquet", "", "A rainbow bunch of crochet tulips that never wilt."),
    ("amigurumi", "bumble-bee", "Bumble Bee Buddy", "", "A chubby, smiley bee that fits right in your palm."),
    ("keychains", "evil-eye-keychains", "Evil Eye Keychains", "", "Classic blue nazar keychains for good luck on the go."),
    ("hair-accessories", "gajra-scrunchies", "Gajra Scrunchies", "", "Bobble-stitch scrunchies in rose red and jasmine white, tied with leafy green cords."),
    ("bag-charms", "blush-bow-bag-charm", "Blush Bow Bag Charm", "", "A soft pink bow with a bead accent for your handbag."),
    ("keychains", "puffy-flower-keychains", "Puffy Flower Keychains", "flowers", "Squishy six-petal flowers in sage, cream, blush and coral."),
    ("bag-charms", "cherry-bag-charm", "Cherry Bag Charm", "", "Deep red cherries on a leafy stem for totes and backpacks."),
    ("amigurumi", "bunny-keychains", "Bunny Keychains", "keychains", "Little bunny faces in white, cocoa and black."),
    ("flowers", "pink-rose-stem", "Long-stem Rose", "", "A single hot-pink rose with leaves, made to last."),
    ("keychains", "strawberry-keychains", "Strawberry Keychains", "", "Juicy red strawberries with tiny seeds and green tops."),
    ("keychains", "daisy-leaf-keychain", "Daisy & Leaf Keychain", "flowers", "A sunny white daisy with a little green leaf."),
    ("beanies", "ribbed-beanie-trio", "Ribbed Beanies", "", "Warm ribbed beanies in denim, navy and cream."),
    ("bag-charms", "lily-of-the-valley-bag-charm", "Lily of the Valley Charm", "flowers", "Delicate white bell flowers on a green stem."),
    ("keychains", "heart-keychain-trio", "Puffy Heart Keychains", "", "Plump hearts in blush, wine and mint."),
    ("amigurumi", "sea-turtle-keychain", "Sea Turtle Keychain", "keychains", "A sky-blue turtle with a swirl shell."),
    ("bag-charms", "tulip-bag-charm", "Tulip Bag Charm", "flowers", "Twin pink tulips with a bright green bow."),
    ("keychains", "fuchsia-bow-keychain", "Fuchsia Bow Keychain", "", "A bold pink bow for keys, zips and bags."),
    ("hair-accessories", "tulip-hair-tie", "Tulip Hair Tie", "flowers", "Pink tulips dangling from a stretchy hair tie."),
    ("flowers", "red-rose-stem", "Red Rose", "", "A classic red rose for someone special."),
    ("keychains", "sunflower-keychain", "Sunflower Keychain", "flowers", "A golden sunflower with a leaf, full of sunshine."),
    ("hair-accessories", "daisy-hair-clips", "Daisy Hair Clips", "flowers", "A pair of cheerful daisies to clip into your hair."),
    ("beanies", "sage-bow-beanie", "Sage Bow Beanie", "", "A moss-green beanie finished with a little white bow."),
    ("hair-accessories", "pink-bow-hair-clip", "Pink Bow Hair Clip", "", "A soft pink bow clip for ponytails and braids."),
    ("keychains", "bow-and-heart-keychains", "Bow & Heart Keychains", "", "A white bow and a pink heart, sweet as a pair."),
    ("flowers", "pink-tulip-stem", "Pink Tulip", "", "A single blush tulip on a tall stem."),
    ("keychains", "heart-keychain-duo", "Heart Duo Keychain", "", "Two stacked hearts in pink and white."),
    ("keychains", "evil-eye-and-flower-keychains", "Evil Eye & Flower Set", "flowers", "A navy evil eye with a latte-brown flower."),
    ("hair-accessories", "daisy-hair-tie", "Daisy Hair Tie", "flowers", "A single daisy that sits perfectly on a ponytail."),
]

SIZES = "(min-width: 1100px) 23vw, (min-width: 700px) 31vw, 47vw"


def card(i, folder, slug, title, extra, desc):
    base = f"images/{folder}/{slug}"
    w, h = Image.open(ROOT / f"{base}.jpg").size
    tags = " ".join([folder] + extra.split())
    e = html.escape
    alt = f"Handmade crochet {title.lower()} by Kasturi"
    loading = 'loading="eager"' if i < 4 else 'loading="lazy"'
    return f"""                <figure class="tile reveal" data-tags="{tags}">
                    <button class="tile-btn" data-full="{base}.webp" data-title="{e(title)}" data-cat="{LABELS[folder]}" data-desc="{e(desc)}" aria-label="View {e(title)}">
                        <picture>
                            <source type="image/webp" srcset="{base}-640.webp 640w, {base}.webp {w}w" sizes="{SIZES}">
                            <img src="{base}.jpg" alt="{e(alt)}" width="{w}" height="{h}" {loading} decoding="async">
                        </picture>
                    </button>
                    <figcaption><span class="tile-cat">{LABELS[folder]}</span><span class="tile-title">{e(title)}</span></figcaption>
                </figure>"""


def main():
    body = "\n".join(card(i, *item) for i, item in enumerate(ITEMS))
    block = f"<!-- gallery:start (generated by tools/build_gallery.py) -->\n{body}\n                <!-- gallery:end -->"
    src = INDEX.read_text()
    pattern = re.compile(r"<!--GALLERY-->|<!-- gallery:start.*?<!-- gallery:end -->", re.S)
    if not pattern.search(src):
        raise SystemExit("gallery markers not found in index.html")
    INDEX.write_text(pattern.sub(lambda _: block, src, count=1))
    print(f"wrote {len(ITEMS)} gallery items")


if __name__ == "__main__":
    main()
