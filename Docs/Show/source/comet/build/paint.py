"""Everything flat: posters, the sign, the brochure, labels. Dutch and English."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/tex/"; F = "/Users/merijn.kersten/SolAR-2/Assets/Art/Fonts/"
R = lambda s: ImageFont.truetype(F + "Righteous/Righteous-Regular.ttf", s); B = lambda s: ImageFont.truetype(F + "Poppins/Poppins-Bold.ttf", s); M = lambda s: ImageFont.truetype(F + "Poppins/Poppins-Medium.ttf", s)
TEAL, DEEP, CREAM, CORAL, RED, INK, YEL = "#12454a", "#0d3539", "#f8ecd0", "#f08a5d", "#9c2418", "#14282a", "#f2c14e"
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def shade(w, h, a, b, c=None):
    y = np.linspace(0, 1, h)[:, None, None]; a, b = np.array(rgb(a), float), np.array(rgb(b), float); p = a + (b - a) * y if c is None else np.where(y < .5, a + (b - a) * y * 2, b + (np.array(rgb(c), float) - b) * (y * 2 - 1)); return Image.fromarray(np.broadcast_to(p, (h, w, 3)).astype("uint8")).convert("RGBA")
def ball(im, x, y, r, c, dark, light=None, bands=None):
    n = int(r * 2) + 4; Y, X = np.mgrid[0:n, 0:n]; dx, dy = (X - n / 2) / r, (Y - n / 2) / r; q = np.hypot(dx, dy); z = np.sqrt(np.clip(1 - q * q, 0, 1)); l = np.clip((-dx * .6 - dy * .5 + z * .62), 0, 1)[..., None]
    col = np.array(rgb(c), float); col = np.broadcast_to(col, (n, n, 3)).copy()
    if bands: 
        for a, b, k in bands: col[(dy + .06 * np.sin(dx * 5) > a) & (dy + .06 * np.sin(dx * 5) < b)] = rgb(k)
    p = np.array(rgb(dark), float) * (1 - l) + col * l; a = np.clip((1 - q) * r + .5, 0, 1); im.alpha_composite(Image.fromarray(np.dstack([p, a * 255]).astype("uint8"), "RGBA"), (int(x - n / 2), int(y - n / 2)))
def fit(d, text, x, y, w, f, size, fill, anchor="mm", spacing=0):
    while size > 8 and d.textlength(text, font=f(size)) > w: size -= 2
    d.text((x, y), text, font=f(size), fill=fill, anchor=anchor); return size
def paper(im, k=9):
    a = np.asarray(im.convert("RGB")).astype(float); n = np.random.default_rng(3).normal(0, 1, a.shape[:2]); n = np.asarray(Image.fromarray((n * 30 + 128).clip(0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2))).astype(float) - 128; return Image.fromarray((a + n[..., None] * k / 20).clip(0, 255).astype("uint8")).convert("RGBA")
def flame(d, x, y, w, h, colors, seed=1):
    r = random.Random(seed)
    for i, c in enumerate(colors):
        k = 1 - i * .27; p = []
        for j in range(41): t = j / 40; a = (t * 2 - 1); tip = (1 - abs(a) ** 1.4) * (.72 + .28 * abs(math.sin(t * 11 + i))); p.append((x + a * w * k / 2, y - h * k * tip))
        d.polygon(p + [(x, y + h * .10 * k)], fill=c)

def sign(lang):
    im = Image.new("RGBA", (2400, 420), rgb(DEEP) + (255,)); d = ImageDraw.Draw(im); d.rounded_rectangle((26, 26, 2374, 394), 60, outline=rgb(CORAL), width=9); t = dict(nl="WUBBO'S WERELDEN", en="WUBBO'S WORLDS")[lang]; fit(d, t, 1200, 212, 2060, R, 292, rgb(CREAM)); im.save(ROOT + f"sign_{lang}.png")
def poster(name, top, low, big, small, draw):
    w, h = 640, 920; im = shade(w, h, top, low); d = ImageDraw.Draw(im); draw(im, d, w, h); d = ImageDraw.Draw(im); d.rectangle((0, h - 190, w, h), fill=rgb(CREAM)); fit(d, big, w / 2, h - 130, w - 90, R, 112, rgb(RED)); fit(d, small, w / 2, h - 58, w - 100, B, 34, rgb(INK)); d.rectangle((14, 14, w - 15, h - 15), outline=rgb(CREAM), width=12); paper(im).save(ROOT + name + ".png")
def saturn(im, d, w, h):
    r = random.Random(5); [d.ellipse((x, y, x + 5, y + 5), fill=(255, 245, 220)) for x, y in ((r.randrange(30, w - 30), r.randrange(30, 640)) for _ in range(46))]
    ring = Image.new("RGBA", (w * 2, h * 2)); q = ImageDraw.Draw(ring); [q.ellipse((w - a * 2, h - 60 - a * .52, w + a * 2, h - 60 + a * .52), outline=c, width=26) for a, c in ((275, rgb(CREAM)), (244, rgb(CORAL)), (214, rgb(YEL)))]; ring = ring.rotate(14, center=(w, h - 60)).resize((w, h), 3)
    im.alpha_composite(ring); ball(im, w / 2, 430, 150, "#f3c98b", "#8a4b2c", bands=[(-.5, -.2, "#e8a968"), (.1, .28, "#d98d57"), (.5, .7, "#e8a968")]); f = ring.crop((0, 432, w, h)); mask = Image.new("RGBA", im.size); mask.alpha_composite(f, (0, 432)); im.alpha_composite(mask)
def jupiter(im, d, w, h):
    ball(im, w / 2, 470, 330, "#efc79b", "#6b3226", bands=[(-.78, -.55, "#c9754f"), (-.35, -.12, "#e3a071"), (-.12, .02, "#b75f43"), (.18, .4, "#d99062"), (.6, .8, "#b75f43")]); d.ellipse((330, 520, 500, 610), fill=rgb("#a8402c")); d.ellipse((350, 535, 480, 595), fill=rgb("#cf6a48"))
def moon(im, d, w, h):
    r = random.Random(8); [d.ellipse((x, y, x + 5, y + 5), fill=(255, 245, 220)) for x, y in ((r.randrange(30, w - 30), r.randrange(30, 420)) for _ in range(50))]; ball(im, 190, 210, 74, "#5fa8c9", "#123a57"); d.ellipse((-160, 470, w + 160, 1200), fill=rgb("#d8d2c4")); [d.ellipse((x - a, y - a * .34, x + a, y + a * .34), fill=rgb("#b5ad9d")) for x, y, a in ((140, 640, 56), (420, 560, 38), (520, 690, 64), (300, 700, 30))]; [d.ellipse((330 + i * 30 - 9, 380 - int(110 * math.sin(i / 7 * math.pi)) + 90, 330 + i * 30 + 9, 398 - int(110 * math.sin(i / 7 * math.pi)) + 90), fill=rgb(CORAL)) for i in range(8)]
def brochure(lang):
    w, h = 700, 980; im = shade(w, h, "#1b1440", "#5c1c3c", "#c2432a"); d = ImageDraw.Draw(im); r = random.Random(2); [d.ellipse((x, y, x + 6, y + 6), fill=(255, 240, 200)) for x, y in ((r.randrange(30, w - 30), r.randrange(30, 560)) for _ in range(40))]
    t = Image.new("RGBA", (w, h)); q = ImageDraw.Draw(t); flame(q, 350, 520, 210, 470, [rgb("#d8341c"), rgb("#f2732b"), rgb("#f9b233"), rgb("#ffe9a3")], 3); t = t.rotate(-52, center=(350, 470)); im.alpha_composite(t, (-60, 30)); ball(im, 250, 545, 100, "#ffcf5a", "#d8341c")
    d = ImageDraw.Draw(im); flame(d, 520, 760, 120, 150, [rgb("#e2481f"), rgb("#f9a633"), rgb("#ffe9a3")], 5); [d.line((455, 775 + s, 590, 752 - s), fill=rgb("#4a2413"), width=17) for s in (-12, 12)]
    d.rectangle((0, h - 178, w, h), fill=rgb(CREAM)); fit(d, dict(nl="KOMEET!", en="COMET!")[lang], w / 2, h - 122, w - 110, R, 120, rgb(RED)); fit(d, dict(nl="Lekker warm bij het vuur", en="So cosy by the fire")[lang], w / 2, h - 52, w - 110, B, 36, rgb(INK)); d.rectangle((13, 13, w - 14, h - 14), outline=rgb(CREAM), width=12); paper(im).save(ROOT + f"brochure_{lang}.png")
def label(lang):
    w, h = 900, 560; im = Image.new("RGBA", (w, h), rgb("#f6e6c2") + (255,)); d = ImageDraw.Draw(im); d.rectangle((16, 16, w - 17, h - 17), outline=rgb(RED), width=9); d.ellipse((38, h / 2 - 28, 94, h / 2 + 28), fill=rgb("#c9b083")); d.ellipse((52, h / 2 - 14, 80, h / 2 + 14), fill=rgb("#5b3a1e"))
    fit(d, dict(nl="STUKJE KOMEET", en="PIECE OF COMET")[lang], 505, 112, 690, R, 96, rgb(RED)); fit(d, "−70 °C", 505, 262, 640, R, 168, rgb(TEAL)); fit(d, dict(nl="Gemaakt: ruim 4,5 miljard", en="Made: more than 4.5 billion")[lang], 505, 398, 690, B, 52, rgb(INK)); fit(d, dict(nl="jaar geleden", en="years ago")[lang], 505, 466, 690, B, 52, rgb(INK)); paper(im, 7).save(ROOT + f"label_{lang}.png")
def perfume(lang):
    im = Image.new("RGBA", (512, 512)); d = ImageDraw.Draw(im); d.rounded_rectangle((40, 90, 472, 422), 44, fill=rgb(CREAM) + (255,), outline=rgb("#b98a2f"), width=12); fit(d, "Nº 67", 256, 232, 360, R, 150, rgb(RED)); fit(d, "Odette", 256, 352, 330, R, 70, rgb(TEAL)); im.save(ROOT + "perfume.clamp.png")
def drawer():
    im = Image.new("RGBA", (256, 128), rgb(CREAM) + (255,)); im.save(ROOT + "drawer.png")
def clock():
    im = Image.new("RGBA", (512, 512)); d = ImageDraw.Draw(im); d.ellipse((4, 4, 508, 508), fill=rgb(CREAM) + (255,)); 
    for i in range(12): a = i / 12 * math.tau; x, y = 256 + math.sin(a) * 205, 256 - math.cos(a) * 205; r = 21 if i % 3 == 0 else 11; d.ellipse((x - r, y - r, x + r, y + r), fill=rgb(CORAL if i % 3 == 0 else TEAL) + (255,))
    im.save(ROOT + "clock.clamp.png")
def stickers():
    for n, (a, b, c) in enumerate((("#f2c14e", "#9c2418", "ring"), ("#5fa8c9", "#0d3539", "stripes"), ("#f8ecd0", "#f08a5d", "star"))):
        im = Image.new("RGBA", (256, 256)); d = ImageDraw.Draw(im); d.ellipse((6, 6, 250, 250), fill=rgb(CREAM) + (255,)); d.ellipse((20, 20, 236, 236), fill=rgb(a) + (255,))
        if c == "ring": d.ellipse((82, 82, 174, 174), fill=rgb(b) + (255,)); d.ellipse((44, 104, 212, 152), outline=rgb(CREAM) + (255,), width=10)
        elif c == "stripes": [d.rectangle((44, 70 + i * 40, 212, 88 + i * 40), fill=rgb(b) + (255,)) for i in range(3)]
        else: d.polygon([(128 + (86 if i % 2 == 0 else 36) * math.sin(i / 10 * math.tau), 128 - (86 if i % 2 == 0 else 36) * math.cos(i / 10 * math.tau)) for i in range(10)], fill=rgb(b) + (255,))
        im.save(ROOT + f"sticker{n}.clamp.png")
def icon():
    """The small light on Wubbo's belly: a suitcase."""
    im = Image.new("RGBA", (512, 512)); d = ImageDraw.Draw(im); c = (150, 236, 255, 235); d.rounded_rectangle((110, 190, 402, 390), 34, outline=c, width=24); d.arc((196, 118, 316, 260), 180, 360, fill=c, width=24); d.line((110, 268, 402, 268), fill=c, width=18); d.rounded_rectangle((232, 246, 280, 294), 10, fill=c); im = im.filter(ImageFilter.GaussianBlur(1.5)); im.save(ROOT + "icon.clamp.png")
def ask():
    im = Image.new("RGBA", (256, 256)); d = ImageDraw.Draw(im); fit(d, "?", 128, 122, 240, R, 250, rgb(RED)); im.save(ROOT + "ask.clamp.png")
def street():
    """What you see when the door is open: a small street with gables, in the morning"""
    w = 1800; im = shade(w, w, "#9fd3e6", "#d9ecdf", "#f6e3bd"); d = ImageDraw.Draw(im); r = random.Random(11)
    for x, y, s in ((250, 330, 1), (1250, 240, 1.3), (760, 420, .8)): [d.ellipse((x + a * s, y + b * s, x + (a + c) * s, y + (b + e) * s), fill=(250, 248, 238)) for a, b, c, e in ((0, 40, 200, 90), (60, 0, 150, 120), (150, 30, 190, 100))]
    x = -60; ground = 1330
    for i, (ww, hh, c, g) in enumerate(((330, 620, "#c96f4e", "step"), (290, 760, "#e8b45e", "neck"), (310, 660, "#7fa8a0", "bell"), (300, 800, "#d98a72", "step"), (320, 640, "#efdcae", "neck"), (330, 740, "#8f6f8a", "bell"), (300, 640, "#c96f4e", "step"))):
        top = ground - hh; m = x + ww / 2; k = rgb(c); d.rectangle((x, top, x + ww - 6, ground), fill=k)
        if g == "step": [d.rectangle((x + s * ww * .115, top - (s + 1) * 34, x + ww - 6 - s * ww * .115, top + 2), fill=k) for s in range(4)]
        elif g == "neck": d.rectangle((m - ww * .22, top - 150, m + ww * .22, top + 2), fill=k); d.polygon([(m - ww * .26, top - 148), (m, top - 210), (m + ww * .26, top - 148)], fill=rgb(CREAM)); d.pieslice((x, top - 90, x + ww * .56, top + 90), 180, 270, fill=k); d.pieslice((x + ww * .44, top - 90, x + ww - 6, top + 90), 270, 360, fill=k)
        else: d.pieslice((x, top - 170, x + ww - 6, top + 170), 180, 360, fill=k)
        for row in range(int(hh / 175)):
            for col in range(3): wx, wy = x + 34 + col * (ww - 60) / 3, top + 40 + row * 170; d.rectangle((wx - 6, wy - 6, wx + 62, wy + 106), fill=rgb(CREAM)); d.rectangle((wx, wy, wx + 56, wy + 100), fill=(76, 110, 122)); d.rectangle((wx + 25, wy, wx + 31, wy + 100), fill=rgb(CREAM))
        d.rectangle((m - 38, ground - 170, m + 38, ground), fill=[(30, 80, 78), (156, 36, 24), (52, 70, 110)][i % 3]); x += ww
    d.rectangle((0, ground, w, w), fill=(206, 176, 142)); [d.line((0, y, w, y), fill=(188, 158, 126), width=4) for y in range(ground + 26, w, 36)]
    for x in (430, 1090, 1560): d.rectangle((x - 11, ground - 230, x + 11, ground + 30), fill=(92, 66, 44)); [d.ellipse((x + a - 82, ground - 370 + b - 74, x + a + 82, ground - 370 + b + 74), fill=k) for a, b, k in ((-58, 30, (84, 134, 72)), (60, 24, (94, 146, 78)), (0, -46, (112, 164, 88)))]
    im.filter(ImageFilter.GaussianBlur(11)).save(ROOT + "street.png")
def crowd():
    """Who is behind the window of the door? Dark shapes on frosted glass."""
    def base(): return Image.new("L", (512, 512), 0)
    out = []
    def head(d, x=256, y=250, r=88): d.ellipse((x - r, y - r, x + r, y + r), fill=255); d.rounded_rectangle((x - r * 1.5, y + r * .95, x + r * 1.5, 700), 60, fill=255); d.rectangle((x - 30, y + 60, x + 30, y + 130), fill=255)
    im = base(); d = ImageDraw.Draw(im); head(d, 256, 270, 80); d.ellipse((110, 170, 402, 226), fill=255); d.rounded_rectangle((176, 60, 336, 205), 30, fill=255); out.append(im)                       # a high hat
    im = base(); d = ImageDraw.Draw(im); head(d, 256, 260, 118); d.ellipse((190, 214, 322, 306), fill=70); d.line((370, 180, 420, 60), fill=255, width=16); d.ellipse((400, 36, 440, 76), fill=255); out.append(im)   # an astronaut
    im = base(); d = ImageDraw.Draw(im); d.ellipse((168, 190, 344, 372), fill=255); d.polygon([(176, 260), (120, 96), (250, 200)], fill=255); d.polygon([(336, 260), (392, 96), (262, 200)], fill=255); d.ellipse((196, 290, 316, 400), fill=255); d.rounded_rectangle((180, 340, 332, 700), 50, fill=255); out.append(im)  # a dog
    im = base(); d = ImageDraw.Draw(im); d.rectangle((215, 150, 300, 700), fill=255); d.ellipse((190, 60, 380, 170), fill=255); d.line((230, 80, 215, 20), fill=255, width=12); d.line((270, 70, 270, 10), fill=255, width=12); d.ellipse((205, 6, 228, 30), fill=255); d.ellipse((259, 0, 282, 22), fill=255); out.append(im)  # a giraffe
    im = base(); d = ImageDraw.Draw(im); head(d, 256, 280, 84); d.ellipse((180, 90, 332, 214), fill=255); d.polygon([(330, 262), (470, 300), (330, 316)], fill=255); d.line((160, 100, 360, 160), fill=255, width=9); d.ellipse((350, 146, 376, 174), fill=255); out.append(im)  # Odette
    for i, im in enumerate(out):
        a = np.asarray(im.filter(ImageFilter.GaussianBlur(9))).astype(float); rgba = np.zeros((512, 512, 4)); rgba[..., :3] = (20, 44, 48); rgba[..., 3] = a * .94; Image.fromarray(rgba.astype("uint8"), "RGBA").save(ROOT + f"crowd{i}.clamp.png")
if __name__ == "__main__":
    for l in ("nl", "en"): sign(l); brochure(l); label(l); perfume(l)
    for l, a in (("nl", (("SATURNUS", "Neem een paraplu mee"), ("JUPITER", "Wat een storm!"), ("MAAN", "Hier spring je hoger"))), ("en", (("SATURN", "Bring an umbrella"), ("JUPITER", "What a storm!"), ("MOON", "Jump higher here")))):
        poster(f"poster1_{l}", "#12306a", "#4b6fa8", *a[0], saturn); poster(f"poster2_{l}", "#3a1a2c", "#9c4a34", *a[1], jupiter); poster(f"poster3_{l}", "#0d2036", "#2d5068", *a[2], moon)
    clock(); stickers(); icon(); ask(); crowd(); street(); print(len(os.listdir(ROOT)), "pictures")
