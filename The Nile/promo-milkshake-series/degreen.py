"""Free fix: one strawberry survived the Kling edit (biscuit-coloured, but with green leaves). Turns any green
pixels into the biscuit's golden brown, so it reads as a biscuit crumb cluster. Nothing else in the clip is green.
Usage: python3 degreen.py in.mp4 out.mp4"""
import sys, subprocess, cv2, numpy as np
c = cv2.VideoCapture(sys.argv[1]); fps = c.get(cv2.CAP_PROP_FPS)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", str(fps), "-i", "-",
                        "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
n = 0; hit = 0
while True:
    ok, f = c.read()
    if not ok: break
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV).astype(np.float32)
    g = ((((hsv[..., 0] > 27) & (hsv[..., 1] > 18)) | ((hsv[..., 0] > 21.5) & (hsv[..., 1] > 60))) & (hsv[..., 0] < 95) & (hsv[..., 2] > 40)).astype(np.float32)
    g = cv2.GaussianBlur(cv2.dilate(g, np.ones((5, 5), np.uint8)), (0, 0), 2)
    hit += g.sum() > 50
    new = hsv.copy(); new[..., 0] = 15; new[..., 1] = np.clip(hsv[..., 1] * 0.9 + 40, 0, 255); new[..., 2] = np.clip(hsv[..., 2] * 0.9 + 30, 0, 255)
    nb = cv2.cvtColor(new.clip(0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    out = f * (1 - g[..., None]) + nb * g[..., None]
    enc.stdin.write(out.clip(0, 255).astype(np.uint8).tobytes()); n += 1
enc.stdin.close(); enc.wait(); print("done", n, "frames; frames with green:", hit)
