"""shoot.py lang ...: films the whole episode in pieces that begin and end at a cut"""
import json, subprocess, sys, os, time
R="/private/tmp/claude-502/s/858970565733/scratchpad/film/"
def pieces(l, long=38.):
    j=json.load(open(R+f"ep_{l}.sound.json")); import struct; n=struct.unpack("<fiii",open(R+f"ep_{l}.anim","rb").read(16))[1]; import math
    cuts=sorted({math.ceil(c[0]*25-1e-6) for c in j["cuts"]}); out=[0]
    for c in cuts:
        if c-out[-1]>=long*25 and n-c>8*25: out.append(c)
    return list(zip(out,out[1:]+[n]))
if __name__=="__main__":
    for l in sys.argv[1:]:
        for k,(a,b) in enumerate(pieces(l)):
            name=f"{l}_{k:02d}"; out=R+f"final/{name}.mp4"
            if os.path.exists(out) and os.path.exists(R+f"final/{name}.ok"): continue
            t=time.time(); subprocess.run([R+"job.sh",name,json.dumps(dict(cmd="render",world=f"ep_{l}.json",anim=f"ep_{l}.anim",parts=f"ep_{l}.dots",output=out,**{"from":a},to=b,width=1920,height=1080,samples=48,shutter=.5,exposure=1))],capture_output=True)
            while not os.path.exists(R+f"jobs/{name}.done"): time.sleep(1)
            open(R+f"final/{name}.ok","w").write(f"{a} {b}"); print(name,a,b,round(time.time()-t),"s",round(os.path.getsize(out)/1e6),"MB",flush=True)
