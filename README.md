# Crafted by Kasturi

Website for Kasturi's handmade crochet pieces: keychains, bag charms, forever flowers, amigurumi, hair accessories and beanies. Plain HTML, CSS and JS with no build step. Open `index.html` or serve the folder.

```sh
python3 -m http.server 8000   # then visit http://localhost:8000
```

## Folders

| Path | What it holds |
| --- | --- |
| `originals/<category>/` | Untouched photos, renamed by product |
| `images/<category>/` | Enhanced web images: `<slug>.jpg`, `<slug>.webp`, `<slug>-640.webp` (mobile size) |
| `images/brand/` | Circular logo, favicon, Apple touch icon |
| `tools/` | Scripts that produce the images and gallery markup |

Categories: `keychains`, `bag-charms`, `flowers`, `amigurumi`, `hair-accessories`, `beanies`.

## Adding a new product

1. Put the photo in `originals/<category>/<product-name>.jpg`.
2. Add a line for it to `SOURCES` in `tools/process_images.py`, then run `python3 tools/process_images.py`. This crops, colour-corrects, sharpens and exports the web sizes. Needs Pillow and numpy (`pip3 install pillow numpy`).
3. Add a line to `ITEMS` in `tools/build_gallery.py` (title, extra filter tags, short description), then run `python3 tools/build_gallery.py`. This rewrites the gallery block in `index.html` between the `gallery:start` and `gallery:end` comments.

Collection counts on the page update automatically.

## Contact details

The email and WhatsApp number (`918421062263`) appear in `index.html` and `script.js`. Update both if they change.
