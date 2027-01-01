"""Makes the pictures and the words of the preview (preview/) from the renders and from the game itself. Run it from this folder, after
render_wide.py and render_wubbo.py:   python3 prepare.py"""
import json
import os
import re

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ART = os.path.join(ROOT, "Assets", "Art")
PROPS = os.path.join(ART, "Props", "Textures")
OUT = os.path.join(HERE, "preview", "art")
os.makedirs(OUT, exist_ok=True)
INK, RED, BROWN, SAND = "#1d2a29", "#9c2418", "#8b7552", "#f6ddb0"


def save(picture, name, quality=84):
    picture.save(os.path.join(OUT, name + ".webp"), quality=quality, method=3)


def tint(path, name, colour, size=None):
    """In the game the ink gets its colour from the style sheet."""
    source = Image.open(path).convert("RGBA")
    flat = Image.new("RGBA", source.size, colour)
    flat.putalpha(source.getchannel("A"))
    if size:
        flat.thumbnail((size, size), Image.LANCZOS)
    save(flat, name, 90)


for part in ("case-journal", "case-keys", "case-now", "rings", "key-main", "key", "case-keys-small", "key-small-main", "key-small", "clip", "label", "lesson-rod", "lesson-roll", "lesson-bar", "lesson-rail",
             "lesson-key", "lesson-key-main"):
    save(Image.open(os.path.join(HERE, "images", part + ".png")), part)
save(Image.open(os.path.join(HERE, "images", "case-journal.png")).convert("RGB").crop((84, 124, 1356, 896)), "paper", 80)

for planet in ("Earth", "Mars", "Venus", "Mercury", "Jupiter", "Saturn", "Uranus", "Neptune"):
    outline = os.path.join(PROPS, f"Map_{planet}_Outline.png")
    tint(outline, f"{planet}-later".lower(), BROWN)
    tint(outline, f"{planet}-next".lower(), INK)
    tint(os.path.join(PROPS, f"Map_{planet}.png"), f"{planet}-ink".lower(), RED)
for friend in ("Sputnik1", "Curiosity", "Venera13", "Mariner10", "Juno", "Cassini", "Voyager2"):
    tint(os.path.join(PROPS, f"Story_{friend}.png"), friend.lower(), INK)
tint(os.path.join(PROPS, "Story_Asker.png"), "asker", INK)
tint(os.path.join(PROPS, "Story_Pencil.png"), "pencil", RED)
tint(os.path.join(PROPS, "Story_Pencil.png"), "pencil-teal", "#17636a")
tint(os.path.join(PROPS, "Page_Arrow.png"), "arrow", INK)
tint(os.path.join(PROPS, "Page_Waves.png"), "waves", "#2d6a6a", 678)
tint(os.path.join(PROPS, "Map_Hills.png"), "hills", "#8f2d1b")
tint(os.path.join(PROPS, "Map_Pin.png"), "pin", INK)
tint(os.path.join(PROPS, "Map_Arrow.png"), "map-arrow", RED)
for icon in ("Explore", "Sun", "Back", "Settings", "Kiosk", "Done"):
    tint(os.path.join(PROPS, f"Icon_{icon}.png"), "icon-" + icon.lower(), "#14282a", 128)
for stamp in ("earth", "mars", "venus", "mercury", "jupiter", "saturn", "far"):
    tint(os.path.join(HERE, "..", "images", f"stamp-{stamp}.png"), "stamp-" + stamp, RED, 420)


# --- Wubbo ---
def eyes(name, happy):
    robot = Image.open(os.path.join(HERE, "images", name + ".png")).convert("RGBA")
    layer = Image.new("RGBA", robot.size)
    pen = ImageDraw.Draw(layer)
    for x, wide in ((335, 21), (413, 19)):
        if happy:
            pen.arc((x - wide - 5, 226, x + wide + 5, 290), 188, 352, "#86e4ff", 14)
        else:
            pen.ellipse((x - wide, 219, x + wide, 277), "#86e4ff")
    glow = layer.filter(ImageFilter.GaussianBlur(9))
    dark = ImageDraw.Draw(layer)
    for i in range(170, 330, 5):
        dark.line((260, i, 470, i), (0, 0, 0, 0))
    for i in range(260, 480, 5):
        dark.line((i, 170, i, 330), (0, 0, 0, 0))
    robot = Image.alpha_composite(Image.alpha_composite(robot, glow), layer)
    return robot.crop((170, 60, 610, 650))


save(eyes("wubbo", False), "wubbo")
save(eyes("wubbo-points", True), "wubbo-points")

# --- Pictures and words of the lessons ---
launch = Image.open(os.path.join(ROOT, "Docs", "Trips", "Earth", "images", "launch.jpg")).convert("RGB")
save(launch.crop((330, 60, 940, 670)).resize((640, 640), Image.LANCZOS), "earth-1", 80)
orbit = Image.open(os.path.join(ROOT, "Docs", "Characters", "Sputnik1", "sputnik1-and-mascot.jpg")).convert("RGB")
save(orbit.crop((960, 1000, 2400, 1350)), "sky", 78)

lines = open(os.path.join(ROOT, "Assets", "Settings", "Languages", "Dutch.txt")).read().split("\n")
plain = lambda text: re.sub(r"\s+", " ", text.replace("\\n", " ")).strip()
dutch = {plain(line): lines[i + 1][2:] for i, line in enumerate(lines[:-1]) if lines[i + 1].startswith("> ")}
asset = open(os.path.join(ROOT, "Assets", "Settings", "Lessons", "Lesson_Mars.asset")).read()


def unfold(text):
    """YAML: one line break is a space, an empty line is a break."""
    text = text.strip()
    if text[:1] in "'\"":
        text = text[1:-1].replace("''", "'").replace('\\"', '"')
    parts = [plain(part) for part in re.split(r"\n\s*\n", text)]
    return [part.encode().decode("unicode_escape") if "\\x" in part else part for part in parts if part]


pictures = ["Found", "Round", "Deep", "Lake", "Air", "Size", "Jar"]
slides, missing = [], []
for i, block in enumerate(asset.split("  - Title: ")[1:]):
    title, rest = block.split("\n", 1)
    text = unfold(re.search(r"    Text: (.*?)\n    Voice:", rest, re.S).group(1))
    caption = " ".join(unfold(re.search(r"    Caption: (.*?)(\n    \w+:|\n  \w|$)", rest + "\n", re.S).group(1)))
    title = " ".join(unfold(title))
    whole = " ".join(text)
    slide = {"en": [title, text, caption], "nl": [dutch.get(title), re.split(r"(?:\\n)+", dutch.get(whole, "")) if whole in dutch else None, dutch.get(caption)]}
    missing += [title for value in slide["nl"] if not value]
    slides.append(slide)
    for folder, name in (("", ""), ("Dutch", "-nl")):
        path = os.path.join(ART, "Lessons", "Mars", folder, f"Mars_{pictures[i]}.png")
        if os.path.exists(path):
            save(Image.open(path).convert("RGB").resize((560, 560), Image.LANCZOS), f"mars-{i + 1}{name}", 76)
            slide["pictureNl"] = slide.get("pictureNl") or bool(folder)
print("No Dutch for:", missing)
json.dump(slides, open(os.path.join(HERE, "preview", "slides.json"), "w"), ensure_ascii=False, indent=1)
with open(os.path.join(HERE, "preview", "slides.js"), "w") as file:
    file.write("// Written by prepare.py, from Lesson_Mars.asset and Dutch.txt\nconst MARS_SLIDES = " + json.dumps(slides, ensure_ascii=False, indent=1) + ";\n")
os.remove(os.path.join(HERE, "preview", "slides.json"))
