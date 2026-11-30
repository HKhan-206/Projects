"""Cuts each product out of its flat orange studio background (colour difference from the backdrop,
largest piece, holes filled, edge smoothed and softened ~1.5 px). Photo pixels are untouched.
Usage: python3 make_cutouts.py"""
import cv2, numpy as np
ITEMS = ["donner-wrap", "mix-grill-starter", "kebab-roll", "nile-special", "hot-and-spicy-pizza"]
for name in ITEMS:
    im = cv2.imread(f"../promo-popart/assets/photos/{name}.jpg")
    h, w = im.shape[:2]
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
    border = np.concatenate([lab[:15].reshape(-1, 3), lab[:, :15].reshape(-1, 3), lab[:, -15:].reshape(-1, 3)])
    mu = np.median(border, 0)
    d = np.sqrt(0.25 * (lab[..., 0] - mu[0]) ** 2 + (lab[..., 1] - mu[1]) ** 2 + (lab[..., 2] - mu[2]) ** 2)
    m = (d > 30).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    n, lbl, st, _ = cv2.connectedComponentsWithStats(m, 8)
    m = (lbl == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    ff = np.pad(m, 1).copy(); cv2.floodFill(ff, None, (0, 0), 1); m = m | (ff[1:-1, 1:-1] == 0)
    m = cv2.erode(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5)
    out = np.dstack([im, (a * 255).astype(np.uint8)])
    ys, xs = np.where(a > 0.02); out = out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    cv2.imwrite(f"assets/cutouts/{name}.png", out); print(name, out.shape[1::-1])
