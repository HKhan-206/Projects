"""Finishes a milkshake-series clip: puts the title overlay on every frame of the Kling edit, makes the
matching cream opening frame (title on cream), and adds the same 0.8 s fade back to the opening frame at the
end as the strawberry clip, so it loops. Usage: python3 finish.py <folder> [source.mp4] [output.mp4]   (default kling-raw.mp4 -> final-1080x1920.mp4; needs title.png)"""
import sys, subprocess, cv2, numpy as np
d = sys.argv[1]
src = sys.argv[2] if len(sys.argv) > 2 else "kling-raw.mp4"
out_name = sys.argv[3] if len(sys.argv) > 3 else "final-1080x1920.mp4"
t = cv2.imread(f"{d}/title.png", cv2.IMREAD_UNCHANGED).astype(np.float32); a = t[..., 3:4] / 255; ink = t[..., :3]
start = np.empty((1920, 1080, 3), np.float32); start[:] = (213, 232, 245)
cv2.imwrite(f"{d}/start-frame.png", (start * (1 - a) + ink * a).astype(np.uint8))
c = cv2.VideoCapture(f"{d}/{src}"); fps = c.get(cv2.CAP_PROP_FPS)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", str(fps), "-i", "-",
                        "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", f"{d}/titled.mp4"], stdin=subprocess.PIPE)
n = 0
while True:
    ok, f = c.read()
    if not ok: break
    if f.shape[:2] != (1920, 1080): f = cv2.resize(f, (1080, 1920), interpolation=cv2.INTER_CUBIC)
    enc.stdin.write((f * (1 - a) + ink * a).astype(np.uint8).tobytes()); n += 1
enc.stdin.close(); enc.wait()
dur = n / fps
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{d}/titled.mp4", "-loop", "1", "-t", "2", "-framerate", "24", "-i", f"{d}/start-frame.png",
  "-filter_complex", f"[0:v]fps=24,setsar=1,format=yuv420p,settb=1/24[p];[1:v]fps=24,setsar=1,format=yuv420p,settb=1/24[s];[p][s]xfade=transition=fade:duration=0.8:offset={dur-0.8:.3f},trim=end_frame={round(dur*24)}[v]",
  "-map", "[v]", "-an", "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", f"{d}/{out_name}"], check=True)
print("done", d, n, "frames", round(dur, 2), "s")
