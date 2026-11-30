"""Prepares the photos for the edit (photo pixels untouched):
  assets/wide/<item>.png   the full photo with its edges faded to transparent, so it blends into a page of
                           its own background colour (colour written to assets/wide/colours.json)
  assets/wide/pizza-disc.png  the Hot and Spicy Pizza cut as a clean circle around its black tray"""
import cv2, json, numpy as np
ITEMS = ["donner-wrap", "mix-grill-starter", "kebab-roll", "nile-special", "hot-and-spicy-pizza"]
cols = {}
for name in ITEMS:
    im = cv2.imread(f"../promo-popart/assets/photos/{name}.jpg"); h, w = im.shape[:2]
    edge = np.concatenate([im[:12].reshape(-1, 3), im[:, :12].reshape(-1, 3), im[:, -12:].reshape(-1, 3)])
    b, g, r = np.median(edge, 0); cols[name] = "#%02x%02x%02x" % (int(r), int(g), int(b))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    f = 110.0
    a = np.minimum.reduce([yy / f, (h - 1 - yy) / f, xx / f, (w - 1 - xx) / f]).clip(0, 1)
    a = a * a * (3 - 2 * a)
    cv2.imwrite(f"assets/wide/{name}.png", np.dstack([im, (a * 255).astype(np.uint8)]))
json.dump(cols, open("assets/wide/colours.json", "w"), indent=1); print(cols)
# pizza disc: fit a circle to the dark tray rim
im = cv2.imread("../promo-popart/assets/photos/hot-and-spicy-pizza.jpg")
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
dark = ((hsv[..., 2] < 70)).astype(np.uint8)
ys, xs = np.nonzero(dark)
(cx, cy), (MA, ma), ang = cv2.fitEllipse(np.stack([xs, ys], 1).astype(np.float32))
R = max(MA, ma) / 2
print("tray centre", round(cx), round(cy), "axes", round(MA), round(ma), "angle", round(ang))
h, w = im.shape[:2]
m = np.zeros((h * 4, w * 4), np.uint8)   # draw the tray ellipse at 4x for a smooth edge, slightly inside the rim
cv2.ellipse(m, ((cx * 4, cy * 4), ((MA - 6) * 4, (ma - 6) * 4), ang), 255, -1, cv2.LINE_AA)
a = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
x0, y0, x1, y1 = int(cx - R - 3), int(cy - R - 3), int(cx + R + 3), int(cy + R + 3)
out = np.dstack([im, (a * 255).astype(np.uint8)])[max(0, y0):y1, max(0, x0):x1]
cv2.imwrite("assets/wide/pizza-disc.png", out); print("disc", out.shape[1::-1])
