"""Everything that is drawn over the film: sing-along words with a hopping suitcase, title, countdown, question, steps and the corrected brochure"""
import json, math, sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = "/private/tmp/claude-502/s/858970565733/scratchpad/"; P = "/Users/merijn.kersten/SolAR-2/Assets/Art/Fonts/"; sys.path.insert(0, S + "ep"); from script import SONG
W, H = 1920, 1080; TEAL, DEEP, CREAM, CORAL, RED, INK, SUN = (18, 69, 74), (13, 53, 57), (248, 236, 208), (240, 138, 93), (156, 36, 24), (20, 40, 42), (255, 208, 92)
show = lambda s: ImageFont.truetype(P + "Righteous/Righteous-Regular.ttf", s); bold = lambda s: ImageFont.truetype(P + "Poppins/Poppins-Bold.ttf", s); plain = lambda s: ImageFont.truetype(P + "Poppins/Poppins-Medium.ttf", s)
TEXT = dict(
    nl=dict(title="Waar ruikt een komeet naar?", think="Wat denk jij?", question="Wat is die staart dan?", steps=["In de vriezer", "Morgen ruiken", "Warm maken", "Nog eens ruiken"],
            head="KOMEET!", sub="IJskoud. En hij stinkt.", true="Echt waar!", fact="Ruimtesonde Rosetta rook in 2014 aan een echte komeet: rotte eieren, paardenstal en bittere amandelen.", end="Wubbo's Werelden   ·   stemmen en muziek: ElevenLabs"),
    en=dict(title="What does a comet smell like?", think="What do you think?", question="Then what is that tail?", steps=["Into the freezer", "Smell it tomorrow", "Warm it up", "Smell it again"],
            head="COMET!", sub="Freezing cold. And it stinks.", true="Really true!", fact="In 2014 the space probe Rosetta smelled a real comet: rotten eggs, horse stable and bitter almonds.", end="Wubbo's Worlds   ·   voices and music: ElevenLabs"))
back = lambda u, k=1.9: 0. if u <= 0 else 1. if u >= 1 else 1 + (k + 1) * (u - 1) ** 3 + k * (u - 1) ** 2      # comes in with a little too much swing
soft = lambda u: 0. if u <= 0 else 1. if u >= 1 else u * u * (3 - 2 * u)
def blank(w, h): return Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0))
def plate(w, h, fill, edge=None, wide=0, r=40, pad=34, shade=110, alpha=255):
    """A smooth rounded plate with a soft shadow; pad = room around it"""
    q = 3; im = blank((w + 2 * pad) * q, (h + 2 * pad) * q); d = ImageDraw.Draw(im); box = (pad * q, pad * q, (pad + w) * q - 1, (pad + h) * q - 1); d.rounded_rectangle(box, r * q, fill=(*(edge or fill), alpha))
    if edge: d.rounded_rectangle((box[0] + wide * q, box[1] + wide * q, box[2] - wide * q, box[3] - wide * q), max(r - wide, 4) * q, fill=(*fill, alpha))
    im = im.resize((w + 2 * pad, h + 2 * pad), Image.LANCZOS); sh = blank(*im.size); sh.paste((0, 0, 0, shade), (0, 8), im.getchannel("A").point(lambda v: v * shade // 255)); sh = sh.filter(ImageFilter.GaussianBlur(11)); sh.alpha_composite(im); return sh
def words(d, xy, s, font, fill, anchor="lm"): d.text(xy, s, font=font, fill=fill, anchor=anchor)
def suitcase(w=112):
    q = 4; h = int(w * .74); im = blank(w * q, h * q); d = ImageDraw.Draw(im); g = lambda *v: [k * w * q / 100 for k in v]
    d.arc(g(36, 0, 64, 26), 180, 360, fill=(70, 38, 22, 255), width=int(5.2 * w * q / 100)); d.rounded_rectangle(g(3, 11, 97, 71), 9 * w * q / 100, fill=(122, 28, 18, 255)); d.rounded_rectangle(g(5, 13, 95, 67), 8 * w * q / 100, fill=(206, 62, 38, 255)); d.rounded_rectangle(g(5, 13, 95, 24), 6 * w * q / 100, fill=(228, 92, 60, 255)); d.line(g(4, 37, 96, 37), fill=(120, 30, 20, 255), width=int(2.4 * w * q / 100))
    for x in (22, 68): d.rectangle(g(x, 12, x + 9, 70), fill=(88, 48, 28, 255)); d.rounded_rectangle(g(x - 2, 31, x + 11, 42), 2 * w * q / 100, fill=(222, 176, 84, 255))
    for x, y in ((3, 10), (85, 10), (3, 59), (85, 59)): d.rounded_rectangle(g(x, y, x + 12, y + 12), 4 * w * q / 100, fill=(222, 176, 84, 255))
    return im.resize((w, h), Image.LANCZOS)
def icon(kind, n, s=122):
    """Round pictures for the four steps"""
    q = 4; im = blank(s * q, s * q); d = ImageDraw.Draw(im); u = s * q / 100; c = lambda x, y, r: (((x - r) * u), ((y - r) * u), ((x + r) * u), ((y + r) * u)); base = dict(cold=(62, 128, 176), smell=(18, 69, 74), warm=(230, 128, 52), again=(18, 69, 74))[kind]
    d.ellipse(c(50, 50, 48), fill=(*CREAM, 255)); d.ellipse(c(50, 50, 43), fill=(*base, 255))
    def peel(col, k=1.): 
        p = [((50 + math.cos(a) * r * k) * u, (52 + math.sin(a) * r * k * .62 + (a / 6.28 - .75) * 15) * u) for a, r in ((i / 40 * 9.4, 15 + 6 * math.sin(i / 40 * 3.14)) for i in range(41))]; d.line(p, fill=(*col, 255), width=int(9 * u), joint="curve"); [d.ellipse((x - 4.5 * u, y - 4.5 * u, x + 4.5 * u, y + 4.5 * u), fill=(*col, 255)) for x, y in (p[0], p[-1])]
    def nose():
        skin, dark = (238, 180, 132, 255), (122, 64, 42, 255)
        d.polygon([(x * u, y * u) for x, y in ((44, 17), (56, 17), (58, 40), (64, 60), (36, 60), (42, 40))], fill=skin); d.ellipse(c(50, 19, 6.2), fill=skin); d.ellipse(c(50, 62, 16.5), fill=skin); d.ellipse(c(34.5, 67, 9.5), fill=skin); d.ellipse(c(65.5, 67, 9.5), fill=skin)
        for x in (40, 60): d.ellipse(((x - 5) * u, 69 * u, (x + 5) * u, 76 * u), fill=dark)
        d.ellipse(c(45, 56, 4.2), fill=(255, 224, 190, 255))
    if kind == "cold":
        for k in range(6):
            a = k * math.pi / 3; e = (50 + 33 * math.cos(a), 50 + 33 * math.sin(a)); d.line([(50 * u, 50 * u), (e[0] * u, e[1] * u)], fill=(255, 255, 255, 255), width=int(5 * u))
            for b in (-.9, .9):
                x, y = 50 + 19 * math.cos(a), 50 + 19 * math.sin(a); d.line([(x * u, y * u), ((x + 13 * math.cos(a + b)) * u, (y + 13 * math.sin(a + b)) * u)], fill=(255, 255, 255, 255), width=int(4.4 * u))
    elif kind == "warm":
        for k in range(10): a = k * math.pi / 5; d.line([((50 + 27 * math.cos(a)) * u, (50 + 27 * math.sin(a)) * u), ((50 + 37 * math.cos(a)) * u, (50 + 37 * math.sin(a)) * u)], fill=(255, 226, 120, 255), width=int(6 * u))
        d.ellipse(c(50, 50, 20), fill=(255, 226, 120, 255))
    else:
        nose()
        if kind == "again":
            for x0 in (38, 50, 62): d.line([((x0 + 2.6 * math.sin(i * .8)) * u, (80 + i) * u) for i in range(0, 12)], fill=(*SUN, 255), width=int(3.8 * u), joint="curve")
    d.ellipse(c(16, 16, 15), fill=(*RED, 255)); d.text((16 * u, 16.6 * u), str(n), font=bold(int(22 * u)), fill=(*CREAM, 255), anchor="mm"); return im.resize((s, s), Image.LANCZOS)
def wrap(d, s, font, w):
    out, line = [], ""
    for x in s.split():
        if d.textlength((line + " " + x).strip(), font=font) > w: out.append(line); line = x
        else: line = (line + " " + x).strip()
    return out + [line]

class Cards:
    def __init__(s, lang):
        s.l = lang; s.t = TEXT[lang]; s.j = json.load(open(S + f"film/ep_{lang}.sound.json")); s.case = suitcase(); s.lines = []; s.made = {}; c = {k[0]: k[1:] for k in s.j["cards"]}; s.c = c
        name = [m[2] for m in s.j["music"] if m[2].startswith("song/")][0]; raw = json.load(open(S + f"ep/{name}.json"))["words_timestamps"]; seq = []; off = False
        for k in raw:
            off = off or k["word"].startswith("{")
            if not off: seq.append((k["word"], k["start_ms"] / 1000, k["end_ms"] / 1000))
            if k["word"].endswith("}"): off = False
        i = 0
        for part, (t0, a, b) in (("verse1", s.j["song1"]), ("chorus1", s.j["song1"]), ("verse2", s.j["song2"]), ("chorus2", s.j["song2"])):
            for text in SONG[part][lang]:
                ws = text.split(); got = seq[i:i + len(ws)]; assert [g[0].lower() for g in got] == [w.lower() for w in ws], (ws, got); i += len(ws); s.lines.append(dict(text=text, words=ws, a=[t0 + g[1] - a for g in got], b=[t0 + g[2] - a for g in got]))
        for k, q in enumerate(s.lines):
            before = s.lines[k - 1]["b"][-1] if k else -9; q["on"] = max(q["a"][0] - (.42 if q["a"][0] - before < 1.2 else .95), min(before + .02, s.lines[k - 1]["a"][-1] + .24) if k else -9)
        for k, q in enumerate(s.lines): nxt = s.lines[k + 1]["on"] if k + 1 < len(s.lines) else 1e9; q["off"] = min(nxt, q["b"][-1] + .7); q["last"] = nxt > q["b"][-1] + .7
        if "title" in c:      # the title comes when the last word is sung and stays until the shot after the next cut
            q = [q for q in s.lines if q["a"][0] < s.j["song1"][0] + 40][-1]; say = s.j["starts"]["b1"]; cut = min(t for t, _ in s.j["cuts"] if t > say + .8); c["title"] = [q["b"][-1] + .32, cut - .55]; q["off"] = min(q["off"], c["title"][0] - .10)
    # ---- the words of the song ----
    def line(s, q):
        if "im" not in q:
            f = bold(62); d = ImageDraw.Draw(blank(8, 8)); w = int(d.textlength(q["text"], font=f)); pw, ph, pad = w + 110, 112, 34; im = []
            for col in (CREAM, SUN): k = plate(pw, ph, DEEP, None, 0, 56, pad, 90, 226); dd = ImageDraw.Draw(k); words(dd, (pad + 55, pad + ph / 2 + 2), q["text"], f, col); im.append(np.asarray(k).astype("f4"))
            x = pad + 55; q["x0"], q["x1"] = [], []
            for n, wd in enumerate(q["words"]): pre = d.textlength(" ".join(q["words"][:n]) + (" " if n else ""), font=f); q["x0"].append(x + pre); q["x1"].append(x + pre + d.textlength(wd, font=f))
            q["im"] = im; q["px"] = (W - im[0].shape[1]) // 2; q["py"] = 1080 - 34 - 22 - ph - pad + 4
        return q
    def song(s, t, out):
        for k, q in enumerate(s.lines):
            if not q["on"] <= t < q["off"]: continue
            s.line(q); u = soft((t - q["on"]) / .16) * (soft((q["off"] - t) / .25) if q["last"] else 1); n = sum(a <= t for a in q["a"]) - 1
            if n >= 0: v = min(1, (t - q["a"][n]) / max(min(q["b"][n], q["off"] - .05) - q["a"][n], .05)); x = int(q["x0"][n] + (q["x1"][n] - q["x0"][n]) * v)
            else: x = 0
            im = q["im"][0]
            if x: im = im.copy(); im[:, :x] = q["im"][1][:, :x]
            out.append((im, q["px"], q["py"], u))
            # the suitcase hops from word to word and lands when the word begins
            mid = lambda m: q["px"] + (q["x0"][m] + q["x1"][m]) / 2; top = q["py"] + 34
            if n < 0: x1, t1 = mid(0), q["a"][0]; x0, t0 = q["px"] - 40, max(q["on"], t1 - .5)
            elif n + 1 < len(q["a"]): x0, t0, x1, t1 = mid(n), q["a"][n], mid(n + 1), q["a"][n + 1]; t0 = max(t0, t1 - .55)
            else: x0, t0, x1, t1 = mid(n), q["a"][n], mid(n), q["a"][n] + min(.4, max(q["b"][n] - q["a"][n], .2))
            v = min(max((t - t0) / max(t1 - t0, .04), 0), 1); high = min(74, 24 + 150 * (t1 - t0)) * 4 * v * (1 - v); turn = 0 if x1 == x0 else -10 * math.sin(v * math.pi * 2); hit = max(0, 1 - (t - (q["a"][n] if n >= 0 else -9)) / .10); sq = 1 - .22 * hit * (1 if n >= 0 else 0)
            key = ("case", round(turn), round(sq, 2))
            if key not in s.made: g = s.case.resize((int(112 * (2 - sq)), int(s.case.height * sq)), Image.LANCZOS); s.made[key] = np.asarray(g.rotate(turn, Image.BICUBIC, expand=True)).astype("f4")
            g = s.made[key]; out.append((g, int(x0 + (x1 - x0) * v - g.shape[1] / 2), int(top - high - g.shape[0] + 6), u))
    def once(s, key, make):
        if key not in s.made: s.made[key] = np.asarray(make()).astype("f4")
        return s.made[key]
    def title(s, t, a, b, out):
        a, b = a - .45, b + .55
        if not a <= t < b: return
        def make(k):
            f = show(82); d = ImageDraw.Draw(blank(8, 8)); w = int(d.textlength(s.t["title"], font=f)) + 170; h = 196; pad = 40; im = plate(w, h, TEAL, CORAL, 20, 44, pad, 150); d = ImageDraw.Draw(im); d.text((pad + w / 2, pad + h / 2 + 2), s.t["title"], font=f, fill=(*CREAM, 255), anchor="mm"); m = max(2, round(w / 62)); n = 2 * (m + 3)
            spots = [(pad + 10 + (w - 20) * i / m, pad + y) for y in (10, h - 10) for i in range(m + 1)] + [(pad + x, pad + h * j / 3 + (0)) for x in (10, w - 10) for j in (1, 2)]
            glow = blank(*im.size); gd = ImageDraw.Draw(glow); [gd.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 214, 120, 150)) for i, (x, y) in enumerate(spots) if (i + k) % 2]; im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(5))); big = im.resize((im.width * 2, im.height * 2), Image.LANCZOS); d = ImageDraw.Draw(big); [d.ellipse((2 * x - 13, 2 * y - 13, 2 * x + 13, 2 * y + 13), fill=(255, 250, 226, 255) if (i + k) % 2 else (226, 190, 140, 255)) for i, (x, y) in enumerate(spots)]; return big.resize(im.size, Image.LANCZOS)
        k = int(t * 5) % 2; im = s.once(("title", k), lambda: make(k)); u = back((t - a) / .42); v = soft((t - b + .28) / .28); out.append((im, (W - im.shape[1]) // 2, int(1080 - 26 - im.shape[0] + (1 - u) * 340 + v * 340), 1))
    def count(s, t, a, b, out):
        if not a - .3 <= t < b + .3: return
        u = back((t - a + .3) / .3) if t < b else 1 - soft((t - b) / .25); v = min(max((t - a) / (b - a), 0), .9999); n = 3 - int(v * 3); f = v * 3 % 1; R = 118
        def make():
            q = 3; m = 34; z = (2 * R + 2 * m) * q; im = blank(z, z); d = ImageDraw.Draw(im); c = z / 2; g = lambda r: (c - r * q, c - r * q, c + r * q, c + r * q); d.ellipse(g(R), fill=(*CREAM, 255)); d.ellipse(g(R - 9), fill=(*DEEP, 255)); d.pieslice(g(R - 18), -90 + 360 * v, 270, fill=(*CORAL, 255)); d.ellipse(g(R - 46), fill=(*DEEP, 255)); k = 1 + .45 * max(0, 1 - f / .22) ** 2; d.text((c, c + 3 * q), str(n), font=show(int(104 * q * k)), fill=(*CREAM, 255), anchor="mm"); return im.resize((z // q, z // q), Image.LANCZOS)
        im = np.asarray(make()).astype("f4"); z = im.shape[0]; out.append((im, W - z - 46 + int((1 - u) * 340), 40, 1)); s.sign(t, a - .1, b, s.t["think"], out)
    def sign(s, t, a, b, text, out, mark=True):
        if not a <= t < b + .25: return
        def make():
            f = show(70); d = ImageDraw.Draw(blank(8, 8)); w = int(d.textlength(text, font=f)) + (270 if mark else 140); h = 148; pad = 34; im = plate(w, h, TEAL, CREAM, 8, 74, pad, 130); d = ImageDraw.Draw(im)
            if mark:
                g = blank(130 * 3, 130 * 3); e = ImageDraw.Draw(g); e.ellipse((0, 0, 389, 389), fill=(*CORAL, 255)); e.text((195, 204), "?", font=show(300), fill=(*CREAM, 255), anchor="mm"); im.alpha_composite(g.resize((116, 116), Image.LANCZOS), (pad + 16, pad + 16))
            d.text((pad + (160 if mark else 70), pad + h / 2 + 2), text, font=f, fill=(*CREAM, 255), anchor="lm"); return im
        im = s.once(("sign", text), make); u = back((t - a) / .34); v = soft((t - b) / .25); out.append((im, (W - im.shape[1]) // 2, int(1080 - 26 - im.shape[0] + (1 - u + v) * 260), 1))
    def steps(s, t, a, b, *at, out):
        if not a <= t < b + 1.9: return
        for n, (k, t0) in enumerate(zip(("cold", "smell", "warm", "again"), at)):
            t0 -= .12
            if t < t0: continue
            def make(k=k, n=n):
                f = bold(34); d = ImageDraw.Draw(blank(8, 8)); text = s.t["steps"][n]; w = int(max(d.textlength(x, font=f) for x in s.t["steps"])) + 154; h = 84; pad = 30; im = plate(w, h, DEEP, None, 0, 48, pad, 110, 232); full = blank(im.width, 122 + 2 * 14); full.alpha_composite(im, (0, (full.height - im.height) // 2)); full.alpha_composite(icon(k, n + 1), (8, 14)); ImageDraw.Draw(full).text((142, full.height / 2 + 2), text, font=f, fill=(*CREAM, 255), anchor="lm"); return full
            im = s.once(("step", n), make); u = back((t - t0) / .32); v = soft((t - b - 1.6 - n * .05) / .25); out.append((im, int(W + 10 - im.shape[1] + (1 - u + v) * 520), 120 + n * 160, 1))
    def end(s, t, a, b, out):
        if t < a: return
        def make():
            w, h, pad = 640, 930, 40; im = plate(w, h, CREAM, None, 0, 14, pad, 170); pic = Image.open(S + f"edit/comet.jpg").convert("RGB"); d = ImageDraw.Draw(im); pw, ph = w - 44, 400; r = max(pw / pic.width, ph / pic.height); pic = pic.resize((int(pic.width * r + .5), int(pic.height * r + .5)), Image.LANCZOS); x0 = (pic.width - pw) // 2; y0 = (pic.height - ph) // 2; im.paste(pic.crop((x0, y0, x0 + pw, y0 + ph)), (pad + 22, pad + 22)); y = pad + 22 + ph + 14; cx = pad + w / 2
            d.text((cx, y), s.t["head"], font=show(104), fill=(*RED, 255), anchor="ma"); y += 122; d.text((cx, y), s.t["sub"], font=bold(32), fill=(*INK, 255), anchor="ma"); y += 62; d.line((pad + 40, y, pad + w - 40, y), fill=(*CORAL, 255), width=4); y += 18; d.text((cx, y), s.t["true"], font=show(46), fill=(*TEAL, 255), anchor="ma"); y += 62
            for k in wrap(d, s.t["fact"], plain(32), w - 70): d.text((cx, y), k, font=plain(32), fill=(*INK, 255), anchor="ma"); y += 45
            return im.rotate(2.4, Image.BICUBIC, expand=True)
        im = s.once("end", make); u = back((t - a) / .55, 1.3); out.append((im, int(4 - (1 - u) * 800), 16, 1))
        def small(): f = plain(25); d = ImageDraw.Draw(blank(8, 8)); w = int(d.textlength(s.t["end"], font=f)) + 60; k = plate(w, 48, DEEP, None, 0, 24, 14, 60, 205); ImageDraw.Draw(k).text((14 + 30, 14 + 25), s.t["end"], font=f, fill=(*CREAM, 255), anchor="lm"); return k
        k = s.once("small", small); out.append((k, W - k.shape[1] - 14, H - k.shape[0] - 6, soft((t - a - .8) / .4)))
    def at(s, t):
        out = []; c = s.c; s.song(t, out)
        if "title" in c: s.title(t, *c["title"], out)
        if "count" in c: s.count(t, *c["count"], out)
        if "question" in c: s.sign(t, c["question"][0], c["question"][1], s.t["question"], out)
        if "steps" in c: s.steps(t, *c["steps"], out=out)
        if "end" in c: s.end(t, *c["end"], out)
        return out
def over(frame, layers):
    """frame: H x W x 3, bytes. Layers are laid on top, in order"""
    for im, x, y, a in layers:
        if a <= 0: continue
        h, w = im.shape[:2]; x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, frame.shape[1]), min(y + h, frame.shape[0])
        if x1 <= x0 or y1 <= y0: continue
        p = im[y0 - y:y1 - y, x0 - x:x1 - x]; k = p[..., 3:] * (a / 255.); r = frame[y0:y1, x0:x1]; r[:] = np.clip(r * (1 - k) + p[..., :3] * k + .5, 0, 255).astype("u1")
    return frame
