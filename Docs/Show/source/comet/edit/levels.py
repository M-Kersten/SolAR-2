import json, sys, glob, os, numpy as np
from sound import *
EP="/private/tmp/claude-502/s/858970565733/scratchpad/ep/"; FI="/private/tmp/claude-502/s/858970565733/scratchpad/film/"
print("fx: loudest tenth of a second"); print("  ".join(f"{os.path.basename(f)[:-4]} {loudest(load(f)):.0f}" for f in sorted(glob.glob(EP+"fx/*.mp3"))))
print("music, songs: LUFS"); print("  ".join(f"{os.path.basename(f)[:-4]} {lufs(load(f)):.1f}" for f in sorted(glob.glob(EP+"music/*.mp3"))+[EP+"song/nl-c-0.mp3",EP+"song/en-c-1.mp3"]))
for l in ("nl","en"):
    j=json.load(open(FI+f"ep_{l}.sound.json")); w={}
    for t,p,g,who in j["voices"]: w.setdefault(who,[]).append((os.path.basename(p)[:-4],round(lufs(load(EP+p)),1),g))
    for k,v in w.items(): print(l,k,len(v),"middle",round(float(np.median([a[1] for a in v])),1)," ".join(f"{a}:{b}" for a,b,_ in v))
