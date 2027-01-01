"""song2.py nl|en take   the whole song in one go with the newest model, and the moment of every sung word."""
import json, sys, os, re
from eleven import call
from script import SONG
lang, take = sys.argv[1], int(sys.argv[2])
S = {k: v[lang] for k, v in SONG.items()}
LANG = dict(nl="sung in Dutch (Netherlands), clear native Dutch pronunciation", en="sung in British English, clear pronunciation")[lang]
STYLE = [["children's TV show theme song", "bouncy 1960s travel jingle", "ukulele, upright bass, brushed drums, glockenspiel, toy piano, muted trumpet", "132 BPM", "C major", "warm playful male lead singer with a smile in his voice", "dry close vocals far in front of the band, every word easy to understand"],
         ["cartoon theme song for children", "cheeky music hall swing", "clarinet, banjo, tuba, snare with brushes, glockenspiel", "138 BPM", "F major", "friendly funny male lead singer, storyteller", "dry close vocals far in front of the band, every word easy to understand"],
         ["joyful children's television title song", "retro space age pop", "organ, ukulele, a little theremin, walking bass, snappy drums", "136 BPM", "G major", "bright cheerful young male lead singer", "dry close vocals far in front of the band, every word easy to understand"]][take % 3]
def chunk(name, ms, lines, plus): return dict(text="\n".join([f"[{name}]"] + lines), duration_ms=ms, positive_styles=STYLE + [LANG] + list(plus) + ["great production quality"], negative_styles=["autotune", "long reverb", "sad", "slow", "electronic dance music"], context_adherence="high")
clap = lambda l: l  # a direction between the words gets sung
plan = dict(chunks=[
  chunk("Intro", 3600, ["{a shop door bell rings once: ding}", "{quick happy pick-up of the band}"], ["instrumental, no singing yet"]),
  chunk("Verse 1", 15600, S["verse1"], ["solo lead singer, one short line per bar, light and bouncy, no pauses between lines"]),
  chunk("Chorus 1", 9000, clap(S["chorus1"]), ["children's choir sings along loudly", "hand claps", "big and happy, short final hit"]),
  chunk("Break", 3200, ["{short instrumental turnaround}"], ["instrumental"]),
  chunk("Verse 2", 7800, S["verse2"], ["solo lead singer, same melody as verse 1"]),
  chunk("Chorus 2", 11000, clap(S["chorus2"]) + ["{big ending, one last shop bell: ding}"], ["children's choir sings along loudly", "hand claps", "same melody as chorus 1", "big ending"])])
os.makedirs("song", exist_ok=True); name = f"song/{lang}-c-{take}"
c = call("POST", "/v1/music/detailed", {"output_format": "mp3_48000_192"}, dict(composition_plan=plan, model_id="music_v2_5", with_timestamps=True, seed=100 + take), out=name + ".part", seconds=500)
raw = open(name + ".part", "rb").read()
b = raw[:raw.index(b"\r\n")]
for part in raw.split(b)[1:]:
    head, _, body = part.partition(b"\r\n\r\n"); body = body[:-2] if body.endswith(b"\r\n") else body
    if b"json" in head: json.dump(json.loads(body), open(name + ".json", "w"), ensure_ascii=False)
    elif b"audio" in head: open(name + ".mp3", "wb").write(body)
os.remove(name + ".part")
d = json.load(open(name + ".json")); print(lang, take, "credits", c)
print(" ".join(f"{w['word']}@{w['start_ms']/1000:.1f}" for w in d["words_timestamps"] or []))
