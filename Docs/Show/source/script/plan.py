"""Draws filming-plan.png: where everything stands, and what the camera sees."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parents[2] / "filming-plan.png"
CREAM, TEAL, INK, CORAL, RED, WALL, YEL, WOOD = "#f8ecd0", "#12454a", "#14282a", "#f08a5d", "#9c2418", "#cfe0d6", "#e0a92e", "#b98352"
K = 2  # drawn twice as large, for smooth edges
F = ROOT / "Assets/Art/Fonts"


def font(size, bold=False, head=False):
    name = "Righteous/Righteous-Regular.ttf" if head else f"Poppins/Poppins-{'Bold' if bold else 'Medium'}.ttf"
    return ImageFont.truetype(str(F / name), size * K)


page = Image.new("RGB", (1800 * K, 1200 * K), CREAM)
d = ImageDraw.Draw(page)


def box(x0, y0, x1, y1, fill, r=0, line=None, w=3):
    d.rounded_rectangle([x0 * K, y0 * K, x1 * K, y1 * K], r * K, fill=fill, outline=line, width=w * K)


def dot(x, y, r, fill, line=INK, w=3):
    d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=fill, outline=line, width=w * K)


def text(x, y, s, size=22, fill=INK, bold=False, head=False, anchor="la"):
    d.multiline_text((x * K, y * K), s, font=font(size, bold, head), fill=fill, anchor=anchor, spacing=5 * K)


def path(pts, fill=INK, w=3):
    d.line([(x * K, y * K) for x, y in pts], fill=fill, width=w * K, joint="curve")


def poly(pts, fill, line=INK, w=3):
    d.polygon([(x * K, y * K) for x, y in pts], fill=fill)
    path(pts + [pts[0], pts[1]], line, w)


def wubbo(name, x, y, height, ghost=False):
    """Feet at x, y."""
    a = Image.open(ROOT / f"Docs/Shop/pictures/wubbo-{name}.png").convert("RGBA")
    a = a.crop(a.getbbox())
    a = a.resize((round(a.width * height * K / a.height), round(height * K)), Image.LANCZOS)
    page.paste(a, (round(x * K - a.width / 2), round(y * K - a.height)), a)


def sam(x, y, s=1.0, look=1, arms="down", body=YEL):
    """A person from head to waist; x, y is the middle of the shoulders."""
    def p(dx, dy): return (x + dx * s, y + dy * s)
    poly([p(-46, 6), p(-30, -8), p(30, -8), p(46, 6), p(52, 150), p(-52, 150)], body)
    box(*p(-11, -24), *p(11, 0), "#e9b48c")
    dot(*p(0, -58), 40 * s, "#e9b48c")
    d.pieslice([(x - 43 * s) * K, (y - 104 * s) * K, (x + 43 * s) * K, (y - 24 * s) * K], 180, 360, fill="#5a3a28", outline=INK, width=3 * K)
    for e in (-12, 14):
        dot(*p(e + 6 * look, -52), 4 * s, INK, INK, 1)
    path([p(-8 + 6 * look, -36), p(2 + 6 * look, -32), p(12 + 6 * look, -36)], INK, 3)
    if arms == "point":
        path([p(40, 20), p(84, 40), p(104, 4)], INK, 20); path([p(40, 20), p(84, 40), p(104, 4)], body, 14)


def suitcase(x, y, s=1.0):
    path([(x - 16 * s, y - 62 * s), (x - 16 * s, y - 76 * s), (x + 16 * s, y - 76 * s), (x + 16 * s, y - 62 * s)], INK, 5)
    box(x - 60 * s, y - 62 * s, x + 60 * s, y, "#8c4a2f", 8 * s, INK)
    for e in (-34, 26):
        box(x + e * s, y - 62 * s, x + (e + 9) * s, y, "#d9b27a", 0, INK, 2)


def frame(x, y, letter, title, note, w=520, h=292):
    global before
    before = page.copy()
    box(x, y, x + w, y + h, WALL)
    return x, y, w, h


def frame_end(x, y, letter, title, note, w=520, h=292):
    # only the inside of the picture is kept, so figures may stick out
    area = (x * K, y * K, (x + w) * K, (y + h) * K)
    inside = page.crop(area)
    page.paste(before, (0, 0))
    page.paste(inside, area[:2])
    box(x, y, x + w, y + h, None, 0, INK, 5)
    dot(x + 6, y + 6, 24, RED, CREAM, 4)
    text(x + 6, y + 6, letter, 26, CREAM, head=True, anchor="mm")
    text(x, y + h + 10, title, 21, TEAL, bold=True)
    text(x, y + h + 38, note, 17)


text(60, 40, "Filming plan", 50, TEAL, head=True)
text(60, 104, "One room, one table, a phone on a tripod. Wubbo is added afterwards.", 23)

# ---- the floor from above
x0, y0, x1, y1 = 60, 170, 660, 1010
box(x0, y0, x1, y1, "#fff7e4", 0, INK, 5)
box(x0, y0, x1, y0 + 16, INK)
text(360, 206, "plain wall, with two or three planet posters", 18, INK, anchor="ma")
for i, c in enumerate((CORAL, "#e6cf8b", "#7fb2a5")):
    box(190 + i * 130, y0 + 16, 270 + i * 130, y0 + 26, c, 0, INK, 2)
box(170, 430, 550, 540, WOOD, 6, INK)
text(360, 552, "table, 75 to 90 cm high", 17, INK, anchor="ma")
box(325, 455, 395, 505, "#8c4a2f", 5, INK)
dot(440, 480, 11, "#e6cf8b"); text(440, 498, "bell", 15, INK, anchor="ma")
dot(200, 372, 34, YEL); text(200, 372, "SAM", 17, INK, bold=True, anchor="mm")
dot(505, 372, 34, "#ffffff", CORAL, 5); text(505, 372, "WUBBO", 13, INK, bold=True, anchor="mm")
path([(245, 372), (455, 372)], TEAL, 3); poly([(455, 364), (469, 372), (455, 380)], TEAL, TEAL, 1)
text(350, 300, "Sam looks at two stickers\non a broomstick, 1.40 m high", 16, TEAL, anchor="ma")
box(x0, 300, x0 + 12, 420, CORAL, 0, INK, 2); text(82, 440, "door", 16)


def camera(x, y, letter, aim):
    ax, ay = aim
    n = ((ax - x) ** 2 + (ay - y) ** 2) ** .5
    ux, uy = (ax - x) / n, (ay - y) / n
    wide = [(x + ux * 70 - uy * 30, y + uy * 70 + ux * 30), (x + ux * 70 + uy * 30, y + uy * 70 - ux * 30)]
    poly([(x, y)] + wide, "#f6d9c4", RED, 2)
    dot(x, y, 24, RED, CREAM, 4); text(x, y, letter, 24, CREAM, head=True, anchor="mm")


camera(360, 900, "A", (360, 500)); text(394, 886, "3 m from the table,\n1.40 m high. Also C", 17)
camera(590, 590, "B", (200, 372)); text(520, 622, "next to\nWubbo's stick", 17)
camera(130, 640, "D", (72, 390)); text(164, 640, "at the door", 17)
box(90, 780, 150, 850, "#ffe9a8", 6, INK); text(162, 792, "soft light from\nthe left, always on", 16)

# ---- what the camera sees
a = (720, 170, "A", "A. The two of them (most of the film)", "The camera does not move at all. Leave Wubbo's side empty.")
x, y, w, h = frame(*a)
box(x + 200, y + 34, x + 270, y + 128, CORAL, 0, INK); dot(x + 235, y + 76, 22, "#e6cf8b")
wubbo("hand", x + 390, y + 246, 200)
sam(x + 120, y + 118, .95, 1, "point")
box(x - 10, y + 222, x + w + 10, y + h + 20, WOOD, 0, INK); suitcase(x + 258, y + 228, .95)
frame_end(*a)

b = (1270, 170, "B", "B. Sam close by", "For jokes and for the lines to the camera.")
x, y, w, h = frame(*b, w=470)
box(x + 330, y + 30, x + 420, y + 150, "#7fb2a5", 0, INK); dot(x + 375, y + 86, 26, CREAM)
sam(x + 200, y + 196, 1.65, 1)
frame_end(*b, w=470)

c = (720, 590, "C", "C. The blanket test: two Sams", "First the left Sam, then the right Sam. Hands off the camera!")
x, y, w, h = frame(*c)
box(x, y + 236, x + w, y + h, "#a9c4b8", 0)
path([(x + 40, y + 250), (x + 40, y + 96)], INK, 6); poly([(x + 22, y + 70), (x + 62, y + 54), (x + 82, y + 104), (x + 40, y + 116)], "#ffd75e")
for q in ((90, 74, 130, 62), (94, 94, 138, 98), (84, 114, 118, 140)):
    path([(x + q[0], y + q[1]), (x + q[2], y + q[3])], "#e09a1c", 5)
sam(x + 190, y + 136, .82, -1)
box(x + 160, y + 104 - 24, x + 206, y + 104 - 10, INK, 5)
sam(x + 400, y + 126, .82, -1)
for i, col in enumerate(("#9c2418", "#e6cf8b", "#12454a", "#f08a5d", "#7fb2a5", "#f8ecd0")):
    g = 58 + i * 11
    d.pieslice([(x + 400 - g * 1.25) * K, (y + 116 + i * 22) * K, (x + 400 + g * 1.25) * K, (y + 116 + i * 22 + 130) * K], 180, 360, fill=col, outline=INK, width=3 * K)
path([(x + 290, y + 14), (x + 290, y + h - 8)], RED, 3)
frame_end(*c)

e = (1270, 590, "D", "D. The door and the rain", "A rainy day, or somebody with a watering can.")
x, y, w, h = frame(*e, w=470)
box(x + 120, y + 20, x + 350, y + h + 10, "#8fa9b0", 0, INK, 6)
for i in range(9):
    for j in range(5):
        px, py = x + 134 + i * 25, y + 30 + j * 54 + (i % 3) * 16
        if py < y + h - 26: path([(px, py), (px - 6, py + 20)], "#e8f3f5", 3)
for side in (-1, 1):
    path([(x + 235 + side * 40, y + 148), (x + 235 + side * 100, y + 84)], INK, 24); path([(x + 235 + side * 40, y + 148), (x + 235 + side * 100, y + 84)], YEL, 17)
sam(x + 235, y + 136, 1.0, 0)
frame_end(*e, w=470)

text(720, 1010, "Before you start each camera position", 24, TEAL, head=True)
text(720, 1048, "1. Film the empty room for 5 seconds, without Sam and without the broomstick.\n"
                "2. Hold a white ball or an egg where Wubbo will be: it shows how the light falls.\n"
                "3. Lock focus and exposure (hold your finger on the picture until it says so).\n"
                "4. Say the number of the first line out loud, and clap once.", 19)
text(60, 1040, "Wubbo is white with an orange scarf,\nso Sam wears yellow or blue.\nNot white, not orange.", 19)
page.resize((1800, 1200), Image.LANCZOS).save(OUT, optimize=True)
