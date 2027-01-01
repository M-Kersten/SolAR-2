"""Cards over the small film (blurry, but quick)"""
import subprocess, sys, numpy as np, time, os
from PIL import Image
from cards import *
l, name = sys.argv[1:3]; T = [float(x) for x in sys.argv[3:]]; c = Cards(l); C = 3; w, h = 640, 360; n = len(T); sheet = Image.new("RGB", (C * w, -(-n // C) * h))
if not os.path.exists(S + "edit/comet.jpg"): Image.open(S + "film/out/sv_06012.jpg").crop((0, 200, 1920, 1080)).save(S + "edit/comet.jpg")
for k, t in enumerate(T):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", S + f"film/small/{l}.mp4", "-frames:v", "1", "-vf", "scale=1920:1080", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    a = np.frombuffer(b, "u1").reshape(H, W, 3).copy() if len(b) == H * W * 3 else np.full((H, W, 3), 60, "u1"); t0 = time.time(); over(a, c.at(t)); im = Image.fromarray(a); sheet.paste(im.resize((w, h), 3), (k % C * w, k // C * h))
sheet.save(S + f"edit/{name}.jpg", quality=90); print(sheet.size)
