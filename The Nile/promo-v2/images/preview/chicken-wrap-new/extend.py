"""Preview only: turns the new Chicken Wrap photo (1536x1024) into the promo's tall 1536x2402 layer,
with the original photo untouched at the same place as the others (y = 958):
  * above: the flat orange background continued
  * below: the wrap continues down off the bottom, by repeating its lowest band with soft seams
Also prints the bgStops line for items.js."""
import cv2, numpy as np, json
src = cv2.imread("../../../../promo-typography/assets/photos/chicken-wrap.jpg").astype(np.float32)
H, W, Y = 2402, 1536, 958
out = np.zeros((H, W, 3), np.float32)
out[Y:Y + 1024] = src
# above: each column continues the colour of the photo's top rows, softened
top = cv2.GaussianBlur(src[:40].mean(0, keepdims=True), (0, 0), 25)
out[:Y] = top
f = 60; r = np.linspace(0, 1, f)[:, None, None]
out[Y:Y + f] = out[Y - 1:Y] * (1 - r) + src[:f] * r
# below: repeat the bottom band (rows 824-1024), alternating flips, with feathered joins
band = src[824:1024]; bh = band.shape[0]; y = Y + 1024; k = 0
while y < H:
    piece = band[::-1] if k % 2 == 0 else band
    n = min(bh, H - y); out[y:y + n] = piece[:n]; y += n; k += 1
out = cv2.GaussianBlur(out, (1, 1), 0)
cv2.imwrite("chicken-wrap.jpg", out.clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
col = out[:, :120].mean(1)  # left edge colour down the layer
stops = []
for i in range(31):
    p = i / 30; yy = min(H - 1, int(p * (H - 1)))
    b, g, rr = col[yy]; stops.append([round(p * 100, 1), "#%02x%02x%02x" % (int(rr), int(g), int(b))])
stops.append([100, stops[-1][1]])
print(json.dumps(stops))
