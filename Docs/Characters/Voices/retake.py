"""Records lines again that sound flat or say something else, and keeps the best take in lines.json. Costs credits.

    python3 retake.py nl [name of a recording]...     without names: every line that "check" finds flat

It makes two livelier takes of every line, listens if the words are right, and takes the one with the most melody. Then run
"build_voices.py nl effects" again. Only for voices with Eleven v4, because it changes the mood in brackets."""
import json
import os
import re
import sys
import unicodedata
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

names = sys.argv[2:]
sys.argv = sys.argv[:2]
from build_voices import DATA, INFO, all_lines, listen, melody_of, slug, speak  # noqa: E402  It reads the language from sys.argv

ENOUGH = 7.5
MOODS = ("very lively, sing-song", "expressive, full of emotion")


def plain(text):
    letters = unicodedata.normalize("NFD", re.sub(r"\[.*?\]", "", text.lower()))
    return re.sub(r"[^a-z]", "", letters)


def is_right(heard, text):
    """A number can be written in digits, so then only the other words count."""
    if heard is None or re.search(r"\d", heard):
        words = re.findall(r"[a-zà-ÿ]+", re.sub(r"\[.*?\]", "", (heard or "").lower()))
        return bool(words) and all(word in text.lower() for word in words)
    return plain(heard) == plain(text)


def main():
    lines = all_lines()
    with ProcessPoolExecutor(4) as pool:
        melody = dict(zip(lines, pool.map(melody_of, lines, [who for who, *_ in lines.values()])))
        # One or two words have no melody
        bad = names or [name for name, (_, text, *_) in lines.items() if melody[name] < ENOUGH and len(text.split()) > 2]
        tries = {}
        for name in bad:
            who, text, mood, *_ = lines[name]
            for number, extra in enumerate(MOODS):
                line = (who, text, f"[{mood.strip('[]')}, {extra}]" if len(text.split()) > 2 else mood, 21 + number)
                tries[slug(*line)] = (name, line)
        with ThreadPoolExecutor(3) as threads:
            print("credits used:", sum(threads.map(speak, [(new, line) for new, (_, line) in tries.items()])))
            heard = dict(zip(tries, threads.map(listen, tries)))
            said = dict(zip(names, threads.map(listen, names)))
        range_ = dict(zip(tries, pool.map(melody_of, tries, [line[0] for _, line in tries.values()])))

    for name in bad:
        who, text, *_ = lines[name]
        right = [new for new, (old, _) in tries.items() if old == name and is_right(heard[new], text)]
        best = max(right, key=range_.get, default=None)
        if best is None or (range_[best] <= melody[name] and (not names or is_right(said[name], text))):
            print("STAYS  ", f"{melody[name]:5.1f}", name, text, [heard[new] for new, (old, _) in tries.items() if old == name])
            continue
        print("CHANGED", f"{melody[name]:5.1f} ->{range_[best]:5.1f}", name, "->", best, text)
        for scene in INFO["scenes"].values():
            for row in scene:
                for one in row[1:] if row[0] == "Both" else [row]:
                    if one[0] == who and one[1] == text:
                        one[2:] = tries[best][1][2:]
    with open(os.path.join(DATA, "lines.json"), "w") as file:
        json.dump(INFO, file, ensure_ascii=False, indent=1)
    used = set(all_lines())
    for name in [*tries, *bad]:
        if name not in used:
            os.remove(os.path.join(DATA, "raw", name + ".mp3"))


if __name__ == "__main__":
    main()
