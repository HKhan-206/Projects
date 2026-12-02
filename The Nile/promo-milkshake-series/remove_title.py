"""Makes the base clip for the milkshake series: the strawberry clip with the
'STRAWBERRY MILLIONS MILKSHAKE' title removed. The title never moves, so the letter shapes are taken
once from the first frame (plain cream background) and only those pixels are filled from their surroundings
in every frame; the cup, sauce and strawberries are not touched."""
import cv2, numpy as np, subprocess, sys
SRC, DST = sys.argv[1], sys.argv[2]
c = cv2.VideoCapture(SRC); fps = c.get(cv2.CAP_PROP_FPS)
ok, f0 = c.read(); c.set(cv2.CAP_PROP_POS_FRAMES, 0)
b, g, r = [f0[..., i].astype(np.int16) for i in range(3)]
mask = ((r - g > 18) & (r - b > 10)).astype(np.uint8)
mask[:250] = 0; mask[600:] = 0; mask[:, 760:] = 0          # title area only
mask = cv2.dilate(mask, np.ones((9, 9), np.uint8))
cv2.imwrite(DST.replace(".mp4", "-mask.png"), mask * 255)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", str(fps), "-i", "-",
                        "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", DST], stdin=subprocess.PIPE)
while True:
    ok, f = c.read()
    if not ok: break
    f = cv2.inpaint(f, mask, 9, cv2.INPAINT_TELEA)
    enc.stdin.write(f.tobytes())
enc.stdin.close(); enc.wait(); print("done", DST, "mask px", int(mask.sum()))
