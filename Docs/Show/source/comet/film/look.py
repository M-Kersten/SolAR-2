"""look.py lang tag first last [per]   contact sheets: `per` pictures of every shot between two times, or with "at" a list of moments"""
import json, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
R = "/private/tmp/claude-502/s/858970565733/scratchpad/film/"; lang, tag = sys.argv[1:3]; j = json.load(open(R + f"ep_{lang}.sound.json")); cuts = [c[0] for c in j["cuts"]] + [j["length"]]; at = []
if sys.argv[3] == "at": at = [(0, float(x)) for x in sys.argv[4:]]
else:
    a, b = float(sys.argv[3]), float(sys.argv[4]); per = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    for i, (x, y) in enumerate(zip(cuts, cuts[1:])):
        if a <= x < b: at += [(i, x + (y - x) * (k + .5) / per if per > 1 else x + (y - x) * .6) for k in range(per)]
f = [int(t * 25) for _, t in at]; os.makedirs(R + "out/look", exist_ok=True); [os.remove(R + "out/look/" + n) for n in os.listdir(R + "out/look") if n.startswith(tag + "_")]
job = dict(cmd="render", world=f"ep_{lang}.json", anim=f"ep_{lang}.anim", parts=f"ep_{lang}.dots", output=R + f"out/look/{tag}_%.jpg", frames=f, width=960, height=540, samples=26, shutter=.5, exposure=1)
r = subprocess.run([R + "job.sh", tag, json.dumps(job)], capture_output=True, text=True).stdout; print(r[-300:].strip(), len(f), "pictures"); fo = ImageFont.truetype("/Users/merijn.kersten/SolAR-2/Assets/Art/Fonts/Poppins/Poppins-Bold.ttf", 19)
names = sorted(n for n in os.listdir(R + "out/look") if n.startswith(tag + "_")); C, W, H = (4, 480, 270) if len(names) > 12 else (3, 640, 360); per = 24
for s in range(0, len(names), per):
    part = names[s:s + per]; im = Image.new("RGB", (C * W, -(-len(part) // C) * H)); d = ImageDraw.Draw(im)
    for k, n in enumerate(part): x, y = k % C * W, k // C * H; im.paste(Image.open(R + "out/look/" + n).resize((W, H), 3), (x, y)); i, t = at[s + k]; lines = [q for q in j["starts"] if j["starts"][q] <= t < j["ends"][q] and not q.startswith("b5-")]; txt = f"{i} {t:.1f} {' '.join(lines)}"; d.rectangle((x, y, x + d.textlength(txt, font=fo) + 8, y + 24), fill=(0, 0, 0)); d.text((x + 4, y), txt, font=fo, fill=(255, 240, 180))
    im.save(R + f"out/{tag}_{s // per}.jpg", quality=86); print(R + f"out/{tag}_{s // per}.jpg")
