# usage: uv run --with numpy --with pillow python extend_sky.py photo.png out.png <extra rows> <photo rows to keep>
import sys
import numpy as np
from PIL import Image

FIT_ROWS, FADE_ROWS = 420, 260
src, dst, extra, keep = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])

def basis(x, y):
    # quadratic inside the photo, straight-line continuation above it
    y2 = np.where(y > 0, y, 0) ** 2
    return np.stack([x**0, x, x**2, x**3, y, x * y, y2], -1)

def fit_clear_sky(img):
    h, w, _ = img.shape
    ys, xs = np.mgrid[0:FIT_ROWS:6, 0:w:6]
    A = basis(xs.ravel() / w, ys.ravel() / FIT_ROWS)
    px = img[:FIT_ROWS:6, ::6].reshape(-1, 3)
    ok = np.ones(len(A), bool)
    for _ in range(12):
        coef = np.linalg.lstsq(A[ok], px[ok], rcond=None)[0]
        ok = (px - A @ coef)[:, 0] < 4   # clouds are redder than clear sky
    return coef

def sky(coef, rows, w):
    y, x = np.meshgrid(rows / FIT_ROWS, np.arange(w) / w, indexing='ij')
    return basis(x, y) @ coef

img = np.asarray(Image.open(src).convert('RGB')).astype(float)[:keep]
w, coef = img.shape[1], fit_clear_sky(img)
t = np.clip(np.arange(FADE_ROWS) / FADE_ROWS, 0, 1)[:, None, None]
clear = sky(coef, np.arange(FADE_ROWS), w)
img[:FADE_ROWS] = clear + (img[:FADE_ROWS] - clear) * (t * t * (3 - 2 * t))
above = sky(coef, np.arange(-extra, 0), w)
out = np.concatenate([above, img])
out[:extra + FADE_ROWS] += np.random.default_rng(1).normal(0, .7, (extra + FADE_ROWS, w, 1))
Image.fromarray(np.clip(out, 0, 255).astype('uint8')).save(dst)
