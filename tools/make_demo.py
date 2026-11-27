"""Generate abstract 4K demo wallpapers so the site can be previewed before real AI images arrive."""
import numpy as np, os, sys
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "originals")

def lerp(a, b, t):
    return a + (b - a) * t

def aurora(w, h, c1, c2, c3, seed):
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    x /= w; y /= h
    img = np.zeros((h, w, 3), np.float32)
    base = np.array(c1, np.float32) / 255
    img[:] = base * (0.35 + 0.65 * (1 - y[..., None]))
    for i in range(5):
        f = rng.uniform(1.5, 4); ph = rng.uniform(0, 6.28); amp = rng.uniform(0.05, 0.15)
        cy = rng.uniform(0.25, 0.7)
        band = np.exp(-((y - cy - amp * np.sin(x * f * 6.28 + ph)) ** 2) / rng.uniform(0.002, 0.01))
        col = np.array(c2 if i % 2 else c3, np.float32) / 255
        img += band[..., None] * col * rng.uniform(0.4, 0.8)
    stars = rng.random((h, w)) > 0.9994
    img[stars] = 1.0
    return img

def blobs(w, h, cols, seed):
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    img = np.zeros((h, w, 3), np.float32) + np.array(cols[0], np.float32) / 255
    for i in range(7):
        cx, cy = rng.uniform(0, w), rng.uniform(0, h)
        r = rng.uniform(0.25, 0.6) * max(w, h)
        m = np.exp(-(((x - cx) ** 2 + (y - cy) ** 2) / (r * r)) * 2.2)
        col = np.array(cols[1 + i % (len(cols) - 1)], np.float32) / 255
        img = img * (1 - m[..., None] * 0.8) + col * m[..., None] * 0.8
    return img

def dunes(w, h, sky1, sky2, sand, seed):
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    x /= w; y /= h
    img = lerp(np.array(sky1, np.float32), np.array(sky2, np.float32), y[..., None]) / 255
    sun = np.exp(-(((x - 0.68) ** 2) * (w / h) ** 2 + (y - 0.42) ** 2) / 0.004)
    img += sun[..., None] * np.array([1, .85, .6]) * 0.9
    for i in range(4):
        base = 0.55 + i * 0.1
        ridge = base + 0.06 * np.sin(x * rng.uniform(2, 5) + rng.uniform(0, 6)) + 0.03 * np.sin(x * 11 + i)
        mask = (y > ridge)[..., None]
        shade = np.array(sand, np.float32) / 255 * (0.55 + 0.15 * i)
        img = np.where(mask, shade * (0.85 + 0.25 * (y[..., None] - ridge[..., None])), img)
    return img

def save(img, cat, name, grain=0.012):
    img = np.clip(img + np.random.default_rng(1).normal(0, grain, img.shape), 0, 1)
    im = Image.fromarray((img * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    d = os.path.join(OUT, cat); os.makedirs(d, exist_ok=True)
    im.save(os.path.join(d, name + ".jpg"), quality=92)
    print("ok", cat, name, im.size)

L = (3840, 2160); P = (2160, 3840)
jobs = [
    ("space", "northern-lights-night", lambda s: aurora(*s, (8, 14, 40), (40, 220, 160), (120, 80, 230), 3), L),
    ("space", "violet-aurora-sky", lambda s: aurora(*s, (14, 6, 30), (190, 70, 220), (60, 160, 255), 7), P),
    ("abstract", "sunset-gradient-blur", lambda s: blobs(*s, [(20, 10, 40), (255, 110, 90), (255, 190, 90), (150, 60, 200)], 11), L),
    ("abstract", "ocean-glass-flow", lambda s: blobs(*s, [(4, 20, 40), (30, 150, 220), (20, 220, 200), (40, 60, 180)], 21), P),
    ("abstract", "cotton-candy-mesh", lambda s: blobs(*s, [(250, 220, 240), (255, 150, 200), (160, 200, 255), (200, 170, 255)], 31), L),
    ("nature", "golden-desert-dunes", lambda s: dunes(*s, (255, 170, 110), (120, 60, 120), (220, 140, 80), 5), L),
    ("nature", "blue-hour-dunes", lambda s: dunes(*s, (30, 40, 90), (240, 150, 140), (90, 70, 110), 9), P),
    ("dark", "midnight-emerald", lambda s: blobs(*s, [(2, 4, 6), (0, 90, 70), (10, 40, 60), (0, 20, 30)], 41), L),
    ("dark", "black-ember-glow", lambda s: blobs(*s, [(3, 2, 2), (140, 30, 10), (60, 10, 30), (10, 5, 5)], 51), P),
]
only = sys.argv[1:]
for cat, name, fn, size in jobs:
    if only and name not in only:
        continue
    save(fn(size), cat, name)
