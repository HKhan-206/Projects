"""Builds a title overlay (1080x1920 PNG with transparency) in the same place and style as the
Strawberry Millions title: line 1 = the flavour word set in Barlow Condensed Bold, sized to the original's
cap height (96 px) and squeezed to its weight; line 2 = 'MILLIONS MILKSHAKE' taken pixel-for-pixel from the original.
Usage: python3 make_title.py WORD out.png [B,G,R colour, default the strawberry red 59,25,220] [LINE2, default: the original 'MILLIONS MILKSHAKE' pixels]"""
import sys, subprocess, json, cv2, numpy as np
word, out = sys.argv[1], sys.argv[2]
start = cv2.imread("../promo-poster-clip/source/poster-9x16-start-frame.png")
bg = np.array([213, 232, 245], np.float32); ink = np.array([59, 25, 220], np.float32)
def alpha_of(img):   # how much of the red ink colour each pixel holds (0..1)
    d = img.astype(np.float32) - bg; v = ink - bg
    return np.clip((d @ v) / (v @ v), 0, 1)
canvas = np.zeros((1920, 1080, 4), np.float32)
a2 = alpha_of(start[440:515]); canvas[440:515, :, 3] = a2; canvas[440:515, :, :3] = ink
# line 1: render the word, measure its cap height, rescale to 96 px tall, keep left edge at x=43, top at y=332
js = """
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }); const p = await b.newPage({ viewport: { width: 1400, height: 300 } });
  await p.goto('file://' + require('path').resolve('title_line.html') + '?size=200&text=' + encodeURIComponent(process.argv[2]));
  await p.waitForSelector('body[data-ready="1"]'); await p.screenshot({ path: process.argv[3], omitBackground: true }); await b.close(); })();"""
open("/tmp/claude-0/-home-user-Projects/6fdf4f1e-30ad-5a3e-a7f1-02f470e1a0a5/scratchpad/tl.js", "w").write(js)
tmp = "/tmp/claude-0/-home-user-Projects/6fdf4f1e-30ad-5a3e-a7f1-02f470e1a0a5/scratchpad/line1.png"
def render(text, top, h):
    subprocess.run(["node", "/tmp/claude-0/-home-user-Projects/6fdf4f1e-30ad-5a3e-a7f1-02f470e1a0a5/scratchpad/tl.js", text, tmp], check=True)
    im = cv2.imread(tmp, cv2.IMREAD_UNCHANGED); al = im[..., 3]
    ys, xs = np.where(al > 128); im = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    w = min(round(im.shape[1] * h / im.shape[0] * 0.885), 1080 - 43 - 40)
    im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
    a_ = im[..., 3].astype(np.float32) / 255
    a_ = np.maximum(a_, cv2.dilate(a_, np.ones((3, 3), np.uint8)) * 0.6)
    canvas[top:top + h, 43:43 + w, 3] = np.maximum(canvas[top:top + h, 43:43 + w, 3], a_)
    return w
if len(sys.argv) > 4:
    canvas[440:515, :, 3] = 0
    print("line2 width", render(sys.argv[4], 445, 63))
subprocess.run(["node", "/tmp/claude-0/-home-user-Projects/6fdf4f1e-30ad-5a3e-a7f1-02f470e1a0a5/scratchpad/tl.js", word, tmp], check=True)
l1 = cv2.imread(tmp, cv2.IMREAD_UNCHANGED); a = l1[..., 3]
ys, xs = np.where(a > 128); l1 = l1[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
h = 96; w = round(l1.shape[1] * h / l1.shape[0] * 0.885)       # original is a touch narrower than Barlow (matched on STRAWBERRY: 565 px)
w = min(w, 1080 - 43 - 40)
l1 = cv2.resize(l1, (w, h), interpolation=cv2.INTER_AREA)
la = l1[..., 3].astype(np.float32) / 255
la = np.maximum(la, cv2.dilate(la, np.ones((3, 3), np.uint8)) * 0.6)   # a touch heavier, like the original
canvas[332:332 + h, 43:43 + w, 3] = np.maximum(canvas[332:332 + h, 43:43 + w, 3], la)
canvas[332:332 + h, 43:43 + w, :3] = ink
if len(sys.argv) > 3: canvas[..., :3] = np.array([float(v) for v in sys.argv[3].split(',')], np.float32)
out_img = np.dstack([canvas[..., :3], canvas[..., 3] * 255]).clip(0, 255).astype(np.uint8)
cv2.imwrite(out, out_img); print("title", word, "line1 width", w)
