"""Build the static wallpaper site.

Drop 4K images into originals/<category>/<name>.jpg|png|webp and run:
    python3 tools/build.py
It makes the download files, previews, thumbnails, every page, the sitemap and the search data.
Optional per-image text lives in data/meta.json: {"slug": {"title": "...", "tags": ["..."], "description": "..."}}
"""
import json, os, re, shutil, html, datetime
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, "site.json")))
ORIG = os.path.join(ROOT, "originals")
META_F = os.path.join(ROOT, "data", "meta.json")
CAT_F = os.path.join(ROOT, "data", "catalog.json")
IMG = os.path.join(ROOT, "img")
EXTS = (".jpg", ".jpeg", ".png", ".webp")
E = html.escape


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def load(path, default):
    return json.load(open(path)) if os.path.exists(path) else default


def res_label(w, h):
    m = max(w, h)
    return "8K" if m >= 7680 else "5K" if m >= 5120 else "4K" if m >= 3840 else "2K" if m >= 2560 else "HD"


def human_size(n):
    return f"{n / 1048576:.1f} MB" if n >= 1048576 else f"{n // 1024} KB"


def normalize(src, slug):
    """Keep one web-ready JPG per wallpaper in originals/ (it is the 4K download itself)."""
    d = os.path.dirname(src)
    dst = os.path.join(d, slug + ".jpg")
    if src == dst:
        return dst
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    im.save(dst, "JPEG", quality=93, progressive=True, optimize=True)
    os.remove(src)
    return dst


def make_variants(src, slug, force=False):
    prev = os.path.join(IMG, "preview", slug + ".webp")
    thumb = os.path.join(IMG, "thumb", slug + ".webp")
    newer = lambda p: os.path.exists(p) and os.path.getmtime(p) >= os.path.getmtime(src)
    im = Image.open(src)
    im = ImageOps.exif_transpose(im).convert("RGB")
    if force or not newer(prev):
        p = im.copy(); p.thumbnail((1600, 1600), Image.LANCZOS); p.save(prev, "WEBP", quality=82)
    if force or not newer(thumb):
        t = im.copy(); t.thumbnail((640, 1138), Image.LANCZOS); t.save(thumb, "WEBP", quality=76)
    small = im.resize((1, 1), Image.BOX).getpixel((0, 0))
    tw, th = Image.open(thumb).size
    return dict(w=im.width, h=im.height, tw=tw, th=th, color="#%02x%02x%02x" % small,
                bytes=os.path.getsize(src))


def collect():
    meta = load(META_F, {})
    catalog = load(CAT_F, {})
    today = datetime.date.today().isoformat()
    items = []
    for cat in sorted(os.listdir(ORIG)):
        cdir = os.path.join(ORIG, cat)
        if not os.path.isdir(cdir):
            continue
        for fn in sorted(os.listdir(cdir)):
            if not fn.lower().endswith(EXTS):
                continue
            name = os.path.splitext(fn)[0]
            slug = slugify(name)
            m = meta.get(slug, {})
            src = normalize(os.path.join(cdir, fn), slug)
            info = make_variants(src, slug)
            date = catalog.get(slug, {}).get("date", today)
            catalog[slug] = {"date": date}
            small = {"a", "an", "the", "in", "of", "for", "at", "on", "and", "to", "from", "with"}
            ws = name.replace("_", "-").split("-")
            title = m.get("title") or " ".join(w if (k and w in small) else w.capitalize() for k, w in enumerate(ws))
            orient = "phone" if info["h"] > info["w"] else "desktop"
            words = [w for w in slugify(name).split("-") if len(w) > 2 and w not in small] + ["turtle", "cute"]
            words = list(dict.fromkeys(words))
            tags = m.get("tags") or words
            items.append(dict(slug=slug, cat=cat, title=title, tags=tags, date=date, orient=orient,
                              desc=m.get("description", ""), res=res_label(info["w"], info["h"]), **info))
    json.dump(catalog, open(CAT_F, "w"), indent=1, sort_keys=True)
    items.sort(key=lambda i: (i["date"], i["slug"]), reverse=True)
    return items


def page(title, desc, body, rel, canon, og_img=None, extra_head=""):
    name = CFG["name"]
    og = f'<meta property="og:image" content="{CFG["base_url"]}/{og_img}">\n<meta name="twitter:card" content="summary_large_image">' if og_img else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{CFG['base_url']}/{canon}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:type" content="website">
{og}
<meta name="theme-color" content="#000000">
<link rel="icon" href="{rel}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{rel}assets/style.css">
{extra_head}
</head>
<body>
<header class="top">
  <a class="logo" href="{rel}">{E(name)}</a>
</header>
{body}
<footer class="foot">
  <p><strong>{E(name)}</strong> · {E(CFG['tagline'])}</p>
  <p>All characters and wallpapers are original works by {E(name)}. Free for personal use.</p>
</footer>
<script src="{rel}assets/app.js" defer></script>
</body>
</html>
"""


def card(i, rel, eager=False):
    label = "Desktop" if i["orient"] == "desktop" else "Phone"
    return f"""<a class="card {i['orient']}" href="{rel}w/{i['slug']}/" data-w="{i['cat']}" style="--c:{i['color']}">
  <img src="{rel}img/thumb/{i['slug']}.webp" width="{i['tw']}" height="{i['th']}" alt="{E(i['title'])} {i['res']} wallpaper" {'fetchpriority="high"' if eager else 'loading="lazy"'} decoding="async">
  <span class="badge">{i['res']}</span>
  <span class="meta"><b>{E(i['title'])}</b><i>{label} · {i['w']}×{i['h']}</i></span>
</a>"""


def filters(items):
    tabs = '<button class="on" data-f="all">All</button>' + "".join(
        f'<button data-f="{k}">{E(v)}</button>' for k, v in CFG["categories"].items())
    return f"""<nav class="tabs" role="tablist">{tabs}</nav>"""


def grid(items, rel):
    return '<section class="grid" id="grid">' + "".join(card(i, rel, n < 6) for n, i in enumerate(items)) + \
           '</section><p class="empty" id="empty" hidden>No wallpapers here yet. Coming soon.</p>'


def write(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w").write(text)


def build():
    global USED
    for d in ("preview", "thumb"):
        os.makedirs(os.path.join(IMG, d), exist_ok=True)
    items = collect()
    USED = {i["cat"] for i in items}
    valid = {i["slug"] for i in items}
    for d in ("preview", "thumb"):  # drop files for removed originals
        for fn in os.listdir(os.path.join(IMG, d)):
            if os.path.splitext(fn)[0] not in valid:
                os.remove(os.path.join(IMG, d, fn))
    for sub in ("w", "c"):
        shutil.rmtree(os.path.join(ROOT, sub), ignore_errors=True)

    name = CFG["name"]
    hero = f"""<main>
<section class="hero">
  <h1>{E(CFG['headline'])}</h1>
  <p>{E(CFG['tagline'])}</p>
</section>
{filters(items)}
{grid(items, "")}
</main>"""
    ld = json.dumps({"@context": "https://schema.org", "@type": "WebSite", "name": name, "url": CFG["base_url"] + "/"})
    write("index.html", page(f"{name} · Free 4K Wallpapers for Desktop & Phone", CFG["description"], hero, "", "",
                             items[0] and f"img/preview/{items[0]['slug']}.webp",
                             f'<script type="application/ld+json">{ld}</script>'))

    for n, i in enumerate(items):
        rel = "../../"
        same = [j for j in items if j["cat"] == i["cat"] and j["slug"] != i["slug"]]
        other = [j for j in items if j["cat"] != i["cat"]]
        related = (same + other)[:8]
        cname = CFG["categories"].get(i["cat"], i["cat"].title())
        label = "desktop" if i["orient"] == "desktop" else "phone"
        desc = i["desc"] or f"Download the {i['title']} wallpaper free in {i['res']} ({i['w']}×{i['h']}). A cute original wallpaper of {"the turtle couple" if i["cat"] == "both" else cname} for {'desktop, laptop and TV' if label == 'desktop' else 'iPhone and Android'}."
        prv = items[n - 1] if n > 0 else None
        nxt = items[n + 1] if n + 1 < len(items) else None
        nav = (f'<a class="pn" href="{rel}w/{prv["slug"]}/" rel="prev">‹ Previous</a>' if prv else '<span></span>') + \
              (f'<a class="pn" href="{rel}w/{nxt["slug"]}/" rel="next">Next ›</a>' if nxt else '<span></span>')
        how = ("On Windows: right-click the downloaded image › <em>Set as desktop background</em>. On Mac: right-click › <em>Set Desktop Picture</em>."
               if label == "desktop" else
               "On iPhone: open the image in Photos › Share › <em>Use as Wallpaper</em>. On Android: open it in Gallery › ⋮ › <em>Set as wallpaper</em>.")
        body = f"""<main class="detail">
<p class="crumb"><a href="{rel}">All</a> / <a href="{rel}?w={i['cat']}">{E(cname)}</a></p>
<div class="view {i['orient']}">
  <figure style="--c:{i['color']}"><img src="{rel}img/preview/{i['slug']}.webp" alt="{E(i['title'])} {i['res']} wallpaper" width="{i['w']}" height="{i['h']}" fetchpriority="high"></figure>
  <aside>
    <h1>{E(i['title'])}</h1>
    <p class="sub">{E(desc)}</p>
    <dl>
      <div><dt>Resolution</dt><dd>{i['w']} × {i['h']} <span class="badge in">{i['res']}</span></dd></div>
      <div><dt>Best for</dt><dd>{'Desktop · Laptop · TV' if label == 'desktop' else 'iPhone · Android'}</dd></div>
      <div><dt>File</dt><dd>JPG · {human_size(i['bytes'])}</dd></div>
      <div><dt>In this one</dt><dd><a href="{rel}?w={i['cat']}">{E(cname)}</a></dd></div>
    </dl>
    <a class="dl" href="{rel}originals/{i['cat']}/{i['slug']}.jpg" download="{i['slug']}-{i['res'].lower()}-{name.lower()}.jpg">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v11m0 0-4.5-4.5M12 15l4.5-4.5M5 20h14"/></svg>Download {i['res']}</a>
    <button class="share" data-title="{E(i['title'])}">Share</button>
    <p class="how">{how}</p>
    <nav class="pager">{nav}</nav>
  </aside>
</div>
<h2 class="more">More like this</h2>
<section class="grid">{''.join(card(j, rel) for j in related)}</section>
</main>"""
        ld = json.dumps({"@context": "https://schema.org", "@type": "ImageObject", "name": i["title"],
                         "contentUrl": f"{CFG['base_url']}/originals/{i['cat']}/{i['slug']}.jpg",
                         "thumbnailUrl": f"{CFG['base_url']}/img/thumb/{i['slug']}.webp",
                         "width": i["w"], "height": i["h"], "datePublished": i["date"],
                         "description": desc, "creditText": name})
        write(f"w/{i['slug']}/index.html",
              page(f"{i['title']} {i['res']} Wallpaper · Free Download · {name}", desc, body, rel, f"w/{i['slug']}/",
                   f"img/preview/{i['slug']}.webp", f'<script type="application/ld+json">{ld}</script>'))

    nf = """<main class="hero"><h1>Page not found</h1><p>That wallpaper moved or never existed.</p>
<p><a class="dl" href="./">Browse all wallpapers</a></p></main>"""
    write("404.html", page(f"Not found · {name}", CFG["description"], nf, "./", "404.html").replace(
        'href="./', f'href="{CFG["base_url"]}/').replace('src="./', f'src="{CFG["base_url"]}/'))

    BY_SLUG = {i["slug"]: i for i in items}
    urls = [""] + [f"w/{i['slug']}/" for i in items]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
    for u in urls:
        img = ""
        if u.startswith("w/"):
            it = BY_SLUG[u[2:-1]]
            img = f"<image:image><image:loc>{CFG['base_url']}/originals/{it['cat']}/{it['slug']}.jpg</image:loc></image:image>"
        sm.append(f"<url><loc>{CFG['base_url']}/{u}</loc>{img}</url>")
    sm.append("</urlset>")
    write("sitemap.xml", "\n".join(sm))
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {CFG['base_url']}/sitemap.xml\n")
    write(".nojekyll", "")
    print(f"built {len(items)} wallpapers, {len(USED)} categories")


USED = set()
if __name__ == "__main__":
    build()
