"""mix.py nl|en: voices, songs, music and effects become one sound track"""
import json, os, sys, numpy as np
from sound import *
EP = "/private/tmp/claude-502/s/858970565733/scratchpad/ep/"; FI = "/private/tmp/claude-502/s/858970565733/scratchpad/film/"; OUT = "/private/tmp/claude-502/s/858970565733/scratchpad/edit/"
PAN = dict(O=-.16, W=.16, R=.10, X=-.35, OW=0, Wx=.16); CLEAR = [(20, -50), (70, -16), (95, 0), (260, -1), (420, -1.5), (1200, 0), (3200, 2.2), (6000, 1.2), (12000, 1), (20000, 0)]
SET = [(20, -60), (170, -20), (330, -2), (700, 0), (2400, 4), (4800, 1), (7200, -20), (16000, -60)]
# Effects that belong to the song are part of the music; the rest of the levels come from the episode itself (dB against a fixed loudness)
LATER, LESS = {("en", "g11-Wubbo"): .51}, {"g11-Wubbo": 4}      # so that both say "stink" together
SPEECH, TUNE, NOISE, GAP = -16.5, -14., -15., 8.
def mix(lang):
    j = json.load(open(FI + f"ep_{lang}.sound.json")); N = int((j["length"] + .02) * SR); voice, far, music, song, fx = (np.zeros((N, 2), "f4") for _ in range(5)); who = {}
    for t, p, g, w in j["voices"]: who.setdefault(w, []).append(p)
    cache = {}; loud = {}
    for w, ps in who.items():
        for p in ps: cache[p] = load(EP + p); loud[p] = lufs(cache[p])
    k = 0
    for t, p, g, w in j["voices"]:
        x = compress(eq(cache[p], CLEAR), -24, 2.2); mid = np.median([loud[q] for q in who[w]]); l = lufs(x); aim = SPEECH + .35 * np.clip(loud[p] - mid, -3, 3) + g
        name_ = os.path.basename(p)[:-4]; aim -= LESS.get(name_, 0); t += LATER.get((lang, name_), 0)
        if w == "crowd": aim -= 3.5; k += 1
        if w == "R": x = eq(np.tanh(x * 3.2) / 3.2, SET); l = lufs(x)
        x = fade(x * 10 ** ((aim - l) / 20), .004, .02); q = PAN.get(w, [-.65, .7, -.3, .4][k % 4]); x = pan(x, q); put(voice, x, t)
        if w == "R": put(far, x * .16, t + .085)
    talk = follow((envelope(voice) > 10 ** (-42 / 20)).astype(float), .02 * SR / 96, .42 * SR / 96); hush = np.interp(np.arange(N), np.arange(len(talk)) * 96, np.clip(talk * 1.6, 0, 1))
    for t, end, name, start, g, a, b in j["music"]:
        x = cache.setdefault(name, load(EP + name + ".mp3")); isfx = name.startswith("fx/"); ref = lufs(x) if not isfx else loudest(x, .4); n = int((end - t) * SR); s = int(start * SR); y = x[s:s + n]
        while len(y) < n and not name.startswith("song/"):      # go round once more, with a soft seam
            m = int(1.2 * SR); y = np.concatenate([y[:-m], fade(y[-m:], 0, 1.2) + fade(x[int(2 * SR):int(2 * SR) + m], 1.2, 0), x[int(2 * SR) + m:]])[:n] if len(y) > 2 * m else np.pad(y, ((0, n - len(y)), (0, 0)))
        put(song if name.startswith("song/") else music, fade(y, a, b) * 10 ** ((TUNE + g - ref - (0 if name.startswith("song/") else 2)) / 20), t)
    music *= (10 ** (GAP * (1 - hush) / 20))[:, None].astype("f4")
    for t, name, g, q, speed, cut in j["fx"]:
        key = (name, round(speed, 3)); x = cache.setdefault(key, load(EP + f"fx/{name}.mp3", speed)); ref = loudest(x)
        if cut: x = fade(x[:int(cut * SR)], .002, min(.12, cut / 2))
        put(fx, pan(x, q) * 10 ** ((NOISE + g - ref) / 20), t)
    fx *= (10 ** (-5.0 * hush / 20))[:, None].astype("f4")
    wet = room(voice, -21) + room(fx, -17, seed=2); rest = far + music + song + fx + wet; full = voice + rest
    print(lang, "voice", round(lufs(voice), 1), "song", round(lufs(song), 1), "music", round(lufs(music), 1), "effects", round(lufs(fx), 1), "all", round(lufs(full), 1))
    weak = []
    for t, p, g, w in j["voices"]:
        a = int(t * SR); b = min(a + len(cache[p]), N); d = lufs(voice[a:b]) - lufs((music + song + fx)[a:b])
        if d < 11 and w not in ("crowd", "Wx"): weak.append(f"{os.path.basename(p)[:-4]}:{d:.0f}")
    print("  less than 11 above the rest:", " ".join(weak) or "none")
    for turn in range(3):
        g = -14 - lufs(full); full = full * 10 ** (g / 20); full, cut = limit(full); 
    print("  after the limiter", round(lufs(full), 2), "LUFS, pushed down at most", round(cut, 1), "dB"); save(OUT + f"mix_{lang}.wav", full)
    return full
if __name__ == "__main__":
    for l in sys.argv[1:]: mix(l)
