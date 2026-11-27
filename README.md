# Lumora: free 4K wallpapers

Static site, hosted for free on GitHub Pages.

## Adding wallpapers
1. Put the 4K image in `originals/<category>/<name>.jpg`. You can also use PNG or WebP; those are converted to JPG automatically.
   - The categories are listed in `site.json`: nature, space, abstract, dark, animals, cities, fantasy, minimal.
   - The file name becomes the title and the link: `golden-desert-dunes.jpg` → "Golden Desert Dunes".
2. Optional: set a custom title, tags or description in `data/meta.json`.
3. Run `python3 tools/build.py`. It needs Pillow.

The build produces:
- the thumbnails and previews (`img/`)
- one page per wallpaper (`w/`)
- the category pages (`c/`)
- `sitemap.xml`

The downloaded file is the original 4K file from `originals/`.

## Renaming the site
Edit `name`, `tagline` and `base_url` in `site.json`, then run the build again.
