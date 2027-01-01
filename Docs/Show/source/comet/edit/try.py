"""try.py lang name t t t ...: cards over stills from the renderer"""
import subprocess, sys, json, numpy as np
from PIL import Image, ImageDraw
from cards import *
l, name = sys.argv[1:3]; T = [float(x) for x in sys.argv[3:]]; F = [int(round(t * 25)) for t in T]; R = S + "film/"
subprocess.run([R + "job.sh", "try", json.dumps(dict(cmd="render", world=f"ep_{l}.json", anim=f"ep_{l}.anim", parts=f"ep_{l}.dots", output=R + "out/look/try_%.jpg", frames=F, width=1920, height=1080, samples=10, shutter=.5, exposure=1))], capture_output=True)
c = Cards(l); n = len(T); C = 3 if n > 4 else 2; w = 640 if C == 3 else 960; h = w * 9 // 16; sheet = Image.new("RGB", (C * w, -(-n // C) * h))
for k, (t, f) in enumerate(zip(T, F)):
    a = np.array(Image.open(R + f"out/look/try_{f:05d}.jpg").convert("RGB")); over(a, c.at(f / 25)); im = Image.fromarray(a); im.save(S + f"edit/try_{k}.png") if n < 3 else None; sheet.paste(im.resize((w, h), 3), (k % C * w, k // C * h))
sheet.save(S + f"edit/{name}.jpg", quality=90); print(sheet.size)
