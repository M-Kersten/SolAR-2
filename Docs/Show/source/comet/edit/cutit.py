"""cutit.py nl|en: joins the filmed pieces, draws the cards on top and adds the sound"""
import glob, json, os, subprocess, sys, time, numpy as np
from cards import *
def subtitles(lang):
    """What everybody says and sings, for YouTube's own subtitles"""
    j = json.load(open(S + f"film/ep_{lang}.sound.json")); from script import LINES; import re; clean = lambda x: re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", "", x)).strip(); say = {k[0]: clean(k[2] if lang == "nl" else k[3]) for k in LINES}; r = []
    for k, a in j["starts"].items():
        n = k.split("-")[0]; b = j["ends"][k]
        if k in say: r.append((a, b, say[k]))
        elif n in say and not any(x[2] == say[n] for x in r): r.append((a, b, say[n]))
    for q in Cards(lang).lines: r.append((q["a"][0], q["b"][-1], "♪ " + q["text"]))
    r.sort(); out = []
    for i, (a, b, x) in enumerate(r):
        b = max(b + .25, a + 1.1); b = min(b, r[i + 1][0] - .04) if i + 1 < len(r) else b; parts = [x]
        if len(x) > 84:      # two short ones are easier to read than one long one
            s = re.split(r"(?<=[.!?]) ", x); best = min(range(1, len(s)), key=lambda m: abs(len(" ".join(s[:m])) - len(x) / 2)) if len(s) > 1 else 0
            if best: parts = [" ".join(s[:best]), " ".join(s[best:])]
        total = sum(map(len, parts)); t = a
        for p in parts: e = t + (b - a) * len(p) / total; out.append((t, e, p)); t = e
    f = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000)
    def two(x):
        if len(x) <= 42: return x
        w = x.split(" "); m = min(range(1, len(w)), key=lambda m: abs(len(" ".join(w[:m])) - len(x) / 2)); return " ".join(w[:m]) + "\n" + " ".join(w[m:])
    open(S + f"edit/film_{lang}.srt", "w").write("\n".join(f"{i + 1}\n{f(a)} --> {f(b)}\n{two(x)}\n" for i, (a, b, x) in enumerate(out))); return len(out)
def join(lang, out, crf=17, ps=None):
    ps = ps or sorted(glob.glob(S + f"film/final/{lang}_??.mp4")); open(S + f"edit/{lang}.txt", "w").write("".join(f"file '{p}'\n" for p in ps)); c = Cards(lang); t0 = time.time()
    src = subprocess.Popen(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0", "-i", S + f"edit/{lang}.txt", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, bufsize=W * H * 3)
    col = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]
    dst = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "25", "-i", "-", "-i", S + f"edit/mix_{lang}.wav", "-map", "0:v", "-map", "1:a", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-maxrate", "24M", "-bufsize", "48M", "-g", "50", *col, "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE); n = 0
    while True:
        b = src.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        L = c.at(n / 25)
        if L: a = np.frombuffer(b, "u1").reshape(H, W, 3).copy(); b = over(a, L).tobytes()
        dst.stdin.write(b); n += 1
    dst.stdin.close(); dst.wait(); src.wait(); print(lang, n, "pictures", round(time.time() - t0), "s", round(os.path.getsize(out) / 1e6), "MB")
if __name__ == "__main__":
    for l in sys.argv[1:]: print(l, subtitles(l), "subtitles"); join(l, S + f"edit/film_{l}.mp4")
