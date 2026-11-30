"""Lines the AI cartoon up exactly with the real photo (small scale/shift found automatically), then
builds a portrait version of the cartoon that matches the promo screen's extended portrait photo:
the cartoon sits where the photo sits; above and below it the cartoon's orange halftone background continues.
Usage: python3 align_cartoon.py <item-id>"""
import sys, cv2, numpy as np
item = sys.argv[1]
real = cv2.imread(f"assets/real/{item}.webp")                       # 1536x1024 original photo
cart = cv2.imread(f"assets/cartoon/{item}.png")
cart = cv2.resize(cart, (real.shape[1], real.shape[0]), interpolation=cv2.INTER_AREA)
def prep(im):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    return cv2.GaussianBlur(g, (0, 0), 6)
warp = np.eye(2, 3, dtype=np.float32)
crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6)
_, warp = cv2.findTransformECC(prep(real), prep(cart), warp, cv2.MOTION_AFFINE, crit, None, 5)
print("affine (cartoon -> real):", np.round(warp, 4).tolist())
al = cv2.warpAffine(cart, warp, (real.shape[1], real.shape[0]), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
cv2.imwrite(f"assets/cartoon/{item}-aligned.png", al)

# portrait: find where the photo sits inside the promo's extended portrait image
port = cv2.imread(f"../promo-v2/images/items/{item}.jpg")
res = cv2.matchTemplate(port, real, cv2.TM_CCOEFF_NORMED); _, score, _, (x0, y0) = cv2.minMaxLoc(res)
print("photo inside portrait at", (x0, y0), "match", round(score, 3), "portrait", port.shape[1::-1])
H, W = port.shape[:2]; h, w = real.shape[:2]
# continue the cartoon's background: flat colour from its edges + halftone dots
top = np.median(al[:40].reshape(-1, 3), 0).astype(np.float32)        # colour along the cartoon's top edge
bot = np.median(al[-40:].reshape(-1, 3), 0).astype(np.float32)       # and its bottom edge
canvas = np.empty((H, W, 3), np.float32)
canvas[:y0 + h // 2] = top; canvas[y0 + h // 2:] = bot
yy, xx = np.mgrid[0:H, 0:W]
cell = 14
d = np.hypot((xx % cell) - cell / 2, (((yy + (xx // cell) % 2 * cell // 2) % cell) - cell / 2))
dots = (d < 2.6)[..., None]
canvas = np.where(dots, canvas * 0.88, canvas)
pc = canvas.copy()
feather = np.ones((h, 1), np.float32)
f = 260
r = np.linspace(0, 1, f); r = r * r * (3 - 2 * r); feather[:f, 0] = r; feather[-f:, 0] = r[::-1]
if y0 == 0: feather[:f, 0] = 1
if y0 + h >= H: feather[-f:, 0] = 1
region = pc[y0:y0 + h, x0:x0 + w]
pc[y0:y0 + h, x0:x0 + w] = al.astype(np.float32) * feather[..., None] + region * (1 - feather[..., None])
cv2.imwrite(f"assets/cartoon/{item}-portrait.png", pc.clip(0, 255).astype(np.uint8))
cv2.imwrite(f"assets/real/{item}-portrait.jpg", port, [cv2.IMWRITE_JPEG_QUALITY, 96])
# outline layer (black ink lines only), for the "inking" step
gray = cv2.cvtColor(pc.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY)
ink = np.clip((90 - gray.astype(np.float32)) / 50, 0, 1)
out = np.zeros((H, W, 4), np.uint8); out[..., 3] = (ink * 255).astype(np.uint8)
cv2.imwrite(f"assets/cartoon/{item}-ink.png", out)
print("done")
