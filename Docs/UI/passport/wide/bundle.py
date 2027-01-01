"""Puts the preview in one file, wide-passport.html, that opens with a double-click:   python3 bundle.py"""
import base64
import glob
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
read = lambda name: open(os.path.join(HERE, "preview", name)).read()
art = {os.path.basename(path)[:-5]: "data:image/webp;base64," + base64.b64encode(open(path, "rb").read()).decode()
       for path in sorted(glob.glob(os.path.join(HERE, "preview", "art", "*.webp")))}
style = re.sub(r"url\(art/([\w-]+)\.webp\)", lambda found: f"url({art[found[1]]})", read("style.css"))
script = read("preview.js").replace("art = name => `art/${name}.webp`", "art = name => ART[name]")
page = read("index.html").replace('<link rel="stylesheet" href="style.css">', f"<style>\n{style}</style>")
page = page.replace('<script src="slides.js"></script>', f"<script>\nconst ART = {json.dumps(art, indent=0)};\n{read('slides.js')}</script>")
page = page.replace('<script src="preview.js"></script>', f"<script>\n{script}</script>")
assert "art/" not in re.sub(r"base64,[^\"')]+", "", page)
open(os.path.join(HERE, "wide-passport.html"), "w").write(page)
print(len(page) // 1024, "KB")
