"""Writes the scripts and a read-through with the free voices of macOS (for timing only).

python3 make_script.py            both scripts
python3 make_script.py read nl    also the read-through, needs `say` and ffmpeg
"""
import hashlib, re, subprocess, sys, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import venus as v

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent
BAR = 2.0          # one line of the song
GAP = 0.30         # breath between two lines
NAMES = {"nl": {"ALL": "ALLEMAAL"}, "en": {"ALL": "EVERYBODY"}}
VOICE = {"nl": {"WUBBO": ("Xander", 195), "SAM": ("Ellen", 190), "VENERA": ("Xander", 150), "ALL": ("Ellen", 190)},
         "en": {"WUBBO": ("Daniel", 195), "SAM": ("Samantha", 190), "VENERA": ("Daniel", 150), "ALL": ("Samantha", 190)}}


def flat():
    for item in v.SCRIPT:
        if item[0] == "theme":
            yield from v.THEME
        elif item[0] == "reprise":
            yield from v.REPRISE
        else:
            yield item


def clock(t):
    return f"{int(t) // 60}:{int(t) % 60:02d}"


def speak(text, who, lang, target):
    """Seconds of a spoken line; writes a wav when target is a path."""
    voice, rate = VOICE[lang][who]
    text = re.sub(r"\([^)]*\)", "", text).replace("CO2", "C O 2").strip()
    mark = target.with_suffix(".txt")
    key = hashlib.md5(f"{voice}{rate}{text}".encode()).hexdigest()
    if not target.exists() or not mark.exists() or mark.read_text() != key:
        subprocess.run(["say", "-v", voice, "-r", str(rate), "-o", str(target), "--data-format=LEI16@22050", text], check=True)
        mark.write_text(key)
    with wave.open(str(target)) as w:
        return w.getnframes() / w.getframerate()


def build(lang, lengths):
    k = 0 if lang == "nl" else 1
    t, number, out, starts = 0.0, 0, [], []
    for i, item in enumerate(flat()):
        kind = item[0]
        if kind == "scene":
            out.append(f"\n## {item[1 + k]} · {clock(t)}\n")
        elif kind == "do":
            out.append(f"*{item[2 + k].replace('**', '§').replace('*', '').replace('§', '**')}*\n")
            t += item[1]
        elif kind == "sing":
            who = NAMES[lang].get(item[1], item[1])
            out.append(f"> ♪ **{who}** {item[2 + k]}  ")
            starts.append((t, i, item[1], item[2 + k]))
            t += BAR
        else:
            number += 1
            who, note, text = NAMES[lang].get(kind, kind), item[1 + k], item[3 + k]
            note = f" *({note.replace('*', '')})*" if note else ""
            out.append(f"{number}. **{who}**{note} {text}")
            starts.append((t, i, kind, text))
            t += lengths.get(i, len(text) / 15) + GAP
    lines = []
    for a, b in zip(out, out[1:] + [""]):
        lines.append(a)
        same = (a[:1] == ">" and b[:1] == ">") or (a[:1].isdigit() and b[:1].isdigit())
        if not same:
            lines.append("")
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip(), t, starts


def head(lang, total, letters):
    if lang == "nl":
        return (f"# {v.TITLE['nl']}\n\n**{v.EPISODE['nl']}** Proefaflevering, ongeveer {clock(total)}. [English](script-venus.en.md)\n\n"
                "**Wie:** Sam (een mens), Wubbo (de robot van het reisbureau), Venera 13 (op een scherm).  \n"
                "**De tijden** komen uit een voorgelezen proef. De nummers zijn van de zinnen, handig voor \"verander 23\".\n")
    return (f"# {v.TITLE['en']}\n\n**{v.EPISODE['en']}** Pilot, about {clock(total)}. [Nederlands](script-venus.nl.md)\n\n"
            "**Who:** Sam (a human), Wubbo (the robot of the travel agency), Venera 13 (on a screen).  \n"
            "**The times** come from a read-through. The numbers belong to the lines, handy for \"change 23\".\n")


def main():
    read = sys.argv[2:] if sys.argv[1:2] == ["read"] else []
    for lang in ("nl", "en"):
        k, lengths = (0 if lang == "nl" else 1), {}
        work = HERE / "_read" / lang
        if lang in read:
            work.mkdir(parents=True, exist_ok=True)
        if work.exists():
            def one(pair):
                i, item = pair
                who, text = (item[1], item[2 + k]) if item[0] == "sing" else (item[0], item[3 + k])
                return i, speak(text, who, lang, work / f"{i:03d}.wav")
            todo = [(i, x) for i, x in enumerate(flat()) if x[0] in VOICE[lang] or x[0] == "sing"]
            with ThreadPoolExecutor(4) as pool:
                lengths = dict(pool.map(one, todo))
        body, total, starts = build(lang, lengths)
        letters = {}
        for _, _, who, text in starts:
            letters[who] = letters.get(who, 0) + len(text)
        (OUT / f"script-venus.{lang}.md").write_text(head(lang, total, letters) + "\n" + body + "\n")
        words = sum(len(s[3].split()) for s in starts)
        print(lang, clock(total), f"{words} words", {w: n for w, n in letters.items()})
        spoken = {}
        for i, item in enumerate(flat()):
            if item[0] in VOICE[lang]:
                spoken[item[0]] = spoken.get(item[0], 0) + len(item[3 + k])
        print("   letters without the songs:", spoken)
        if lang in read:
            import numpy as np
            mix = np.zeros(int((total + 2) * 22050), np.float32)
            for t, i, _, _ in starts:
                with wave.open(str(work / f"{i:03d}.wav")) as w:
                    a = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32)
                s = int(t * 22050)
                mix[s:s + len(a)] += a[: len(mix) - s]
            target = OUT / "films" / f"readthrough-venus-{lang}"
            with wave.open(f"{target}.wav", "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050)
                w.writeframes(np.clip(mix, -32000, 32000).astype("<i2").tobytes())
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{target}.wav", "-af", "loudnorm=I=-18", "-ar", "44100", "-b:a", "96k", f"{target}.m4a"], check=True)
            Path(f"{target}.wav").unlink()


main()
