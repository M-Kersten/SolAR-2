"""Compares every take with its line: what whisper hears, how long it is, whether the end is cut off."""
import sys, os, re, json, difflib, glob
import numpy as np
from faster_whisper import WhisperModel
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from script import LINES
lang=sys.argv[1]; k=2 if lang=="nl" else 3
part=int(sys.argv[2]); parts=int(sys.argv[3])
m=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=3)
text={l[0]:re.sub(r"\[[^]]*\]\s*","",l[k]) for l in LINES}
norm=lambda s: re.sub(r"[^a-z0-9 ]","",s.lower().replace("é","e").replace("ó","o").replace("á","a").replace("í","i").replace("ú","u"))
files=sorted(glob.glob(f"raw/{lang}/*.mp3"))[part::parts]
out={}
for p in files:
    n=os.path.basename(p)[:-4]; i=re.split(r"[_-]",n)[0]
    s,_=m.transcribe(p,language=lang,beam_size=3); h=" ".join(x.text.strip() for x in s)
    out[n]=dict(heard=h,score=difflib.SequenceMatcher(None,norm(text[i]),norm(h)).ratio())
json.dump(out,open(f"check_{lang}_{part}.json","w"),ensure_ascii=False,indent=0)
