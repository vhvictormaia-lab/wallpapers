# Ollie Wallpapers: free 4K wallpapers

Static site, hosted for free on GitHub Pages.

## Adding wallpapers
1. Put the image in the folder for who is in it. You can also use PNG or WebP; those are converted to JPG automatically.
   - `originals/both/`: the two of them together
   - `originals/ollie/`: only Ollie
   - `originals/her/`: only her
   - The tab names shown on the site are set in `site.json` under `categories`.
   - The file name becomes the title and the link: `golden-desert-dunes.jpg` → "Golden Desert Dunes".
2. Optional: set a custom title, tags or description in `data/meta.json`.
3. Run `python3 tools/build.py`. It needs Pillow.

The build produces:
- the thumbnails and previews (`img/`)
- one page per wallpaper (`w/`)
- `sitemap.xml`

The downloaded file is the original 4K file from `originals/`.

## Renaming the site
Edit `name`, `headline`, `tagline` and `base_url` in `site.json`, then run the build again.
