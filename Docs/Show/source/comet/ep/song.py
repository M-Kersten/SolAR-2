"""song.py nl|en take   the whole song in one go, so that the reprise has the same tune and the same singer."""
import json, sys, os
from eleven import call
from script import SONG
lang, take = sys.argv[1], int(sys.argv[2])
L = dict(nl="Dutch (Netherlands) lyrics, clear Dutch pronunciation", en="British English lyrics, clear pronunciation")[lang]
S = {k: v[lang] for k, v in SONG.items()}
STYLE = [["children's TV show theme song", "1960s travel jingle", "bouncy ukulele, upright bass, brushed drums, glockenspiel, toy piano, muted trumpet", "132 BPM", "C major", "warm playful male character singer", "every word easy to understand", L],
         ["catchy cartoon theme song for children", "cheeky music hall swing", "clarinet, banjo, tuba, hand claps, glockenspiel", "138 BPM", "F major", "friendly funny male lead singer, storyteller", "every word easy to understand", L],
         ["joyful children's television title song", "retro space age pop, organ, ukulele, theremin touches", "hand claps, walking bass, snappy drums", "136 BPM", "G major", "bright cheerful lead singer", "every word easy to understand", L]][take % 3]
def sec(name, ms, lines, plus, minus=()): return dict(section_name=name, duration_ms=ms, lines=lines, positive_local_styles=list(plus), negative_local_styles=list(minus))
plan = dict(positive_global_styles=STYLE, negative_global_styles=["autotune", "heavy metal", "sad", "slow", "rap", "long reverb", "electronic dance music"],
  sections=[sec("Intro", 3000, [], ["shop door bell rings once, then a quick upbeat pick-up", "instrumental"]),
            sec("Verse 1", 16000, S["verse1"], ["solo lead singer, light accompaniment, bouncy", "one short line per bar pair"]),
            sec("Chorus 1", 9500, S["chorus1"], ["children's choir joins loudly", "two hand claps after each of the first two lines", "big and happy, final hit at the end"]),
            sec("Break", 3000, [], ["instrumental turnaround"]),
            sec("Verse 2", 8000, S["verse2"], ["solo lead singer, same melody as the first verse"]),
            sec("Chorus 2", 10500, S["chorus2"], ["children's choir joins loudly", "two hand claps after each of the first two lines", "same melody as the first chorus", "big ending with one last shop bell ding"])])
os.makedirs("song", exist_ok=True)
for body in (dict(composition_plan=plan, model_id="music_v2_5", respect_sections_durations=True), dict(composition_plan=plan, model_id="music_v2_5"), dict(composition_plan=plan)):
    try:
        c = call("POST", "/v1/music", {"output_format": "mp3_48000_192"}, body, out=f"song/{lang}{take}.mp3", seconds=400); print(lang, take, "credits", c); break
    except RuntimeError as e: print(lang, take, str(e)[:500])
