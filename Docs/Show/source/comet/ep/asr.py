import sys, os
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=4)
for p in sys.argv[2:]:
    s,_=m.transcribe(p,language=sys.argv[1],beam_size=2); print(os.path.basename(p),"|"," ".join(x.text.strip() for x in s))
