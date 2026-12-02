"""FREE touch-up for a milkshake-series clip: finds the round sweets in every frame (circle detection,
checked for solid blue colour, matte speckle texture and no glossy highlight, and away from the cup),
and turns only those into a paler, chalky pastel colour – closer to real Millions sweets.
The mask is smoothed over neighbouring frames so it does not flicker. The sauce and cup are untouched.
Usage: python3 pastel_sweets.py <in.mp4> <out.mp4> [preview_still.png at frame N]"""
import sys, subprocess, cv2, numpy as np
SRC, DST = sys.argv[1], sys.argv[2]
def detect(f):
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY); gb = cv2.GaussianBlur(g, (0, 0), 2)
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    white = ((hsv[..., 1] < 60) & (hsv[..., 2] > 170)).astype(np.uint8)
    n, l, st, _ = cv2.connectedComponentsWithStats(white, 8)
    big = np.isin(l, np.where(st[:, cv2.CC_STAT_AREA] > 20000)[0]) & (l > 0)      # the cup / cream / background
    near_cup = cv2.dilate(big.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61)))
    th = cv2.morphologyEx(g, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    dots = (th > 9).astype(np.float32)
    m = np.zeros(g.shape, np.float32)
    c = cv2.HoughCircles(gb, cv2.HOUGH_GRADIENT, dp=1.2, minDist=34, param1=90, param2=23, minRadius=20, maxRadius=48)
    if c is None: return m
    for x, y, r in c[0]:
        x, y, r = int(x), int(y), int(r)
        if near_cup[min(y, g.shape[0] - 1), min(x, g.shape[1] - 1)]: continue
        t = np.zeros(g.shape, np.uint8); cv2.circle(t, (x, y), int(r * 0.8), 1, -1)
        if t.sum() == 0: continue
        sel = t > 0; hue = hsv[..., 0][sel]; sat = hsv[..., 1][sel]
        if ((hue > 85) & (hue < 112) & (sat > 110)).mean() < 0.9: continue
        if dots[sel].mean() < 0.024: continue
        if (hsv[..., 2][sel] > 235).mean() > 0.03: continue
        cv2.circle(m, (x, y), int(r * 1.04), 1.0, -1)
    return m
def pastel(f):
    hv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV).astype(np.float32)
    hv[..., 0] = hv[..., 0] * 0.6 + 95 * 0.4          # nudge towards a sky/bubblegum blue
    hv[..., 1] *= 0.5                                 # chalky, less saturated
    hv[..., 2] = np.clip(hv[..., 2] * 0.55 + 120, 0, 255)   # lighter, flatter shading
    return cv2.cvtColor(hv.clip(0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
cap = cv2.VideoCapture(SRC); fps = cap.get(cv2.CAP_PROP_FPS); frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    frames.append(f)
masks = [detect(f) for f in frames]
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", str(fps), "-i", "-",
                        "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", DST], stdin=subprocess.PIPE)
for i, f in enumerate(frames):
    win = np.stack(masks[max(0, i - 5):i + 6])
    m = np.clip(win.mean(0) * 2.2, 0, 1)      # steady over 11 frames: a sweet found in roughly half of them stays fully pastel
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    m *= ((hsv[..., 0] > 80) & (hsv[..., 0] < 115)).astype(np.float32)         # only ever touch blue pixels
    a = cv2.GaussianBlur(m, (0, 0), 3)[..., None]
    out = f.astype(np.float32) * (1 - a) + pastel(f) * a
    enc.stdin.write(out.clip(0, 255).astype(np.uint8).tobytes())
    if len(sys.argv) > 3 and i == int(sys.argv[4]): cv2.imwrite(sys.argv[3], out.astype(np.uint8))
enc.stdin.close(); enc.wait(); print("done", len(frames), "frames")
