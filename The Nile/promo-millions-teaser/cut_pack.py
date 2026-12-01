"""Cuts the Millions pack out of its light grey/white background (pack pixels untouched).
Output: assets/millions-pack-cut.png"""
import cv2, numpy as np
im = cv2.imread("assets/millions-pack.png")
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
bg = (hsv[..., 1] < 28) & (hsv[..., 2] > 200)          # pale, unsaturated = background
m = (~bg).astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
n, lbl, st, _ = cv2.connectedComponentsWithStats(m, 8); m = (lbl == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
ff = np.pad(m, 1).copy(); cv2.floodFill(ff, None, (0, 0), 1); m = m | (ff[1:-1, 1:-1] == 0)
a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.8)
out = np.dstack([im, (a * 255).astype(np.uint8)])
ys, xs = np.where(a > 0.02); out = out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
cv2.imwrite("assets/millions-pack-cut.png", out); print(out.shape)
