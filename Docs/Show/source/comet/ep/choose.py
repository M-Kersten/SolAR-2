"""Picks a take for every line, cuts the silence off, brings all to one loudness and makes Wubbo a robot.
voice/<lang>/<id>.wav (48 kHz) and times.json: length, and the moment of every letter."""
import json, os, re, sys, wave, glob
import numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,"/Users/merijn.kersten/SolAR-2/Docs/Characters/Voices"); sys.dont_write_bytecode=True
from script import LINES
import feat
PICK={"nl":dict(a1="a1_2",e10="e10_r112",f5="f5_r111",g10="g10_r011",**{"g11-Odette":"g11-Odette_r011","g11-Wubbo":"g11-Wubbo_r012"}),"en":{}}
CROWD={"nl":["b5-0_r","b5-1","b5-1_r","b5-2_r","b5-3","b5-4"],"en":["b5-0","b5-1","b5-2","b5-3","b5-4"]}
def pick(lang):
    d={}
    for f in glob.glob(f"check_{lang}_*.json"): d.update(json.load(open(f)))
    out={}
    for l in LINES:
        i,who=l[0],l[1]
        if who=="All": continue
        for n in ([i+"-Odette",i+"-Wubbo"] if who=="Both" else [i]):
            if n in PICK[lang]: out[n]=PICK[lang][n]; continue
            if who=="Both": out[n]=n; continue
            t=[k for k in (i+"_1",i+"_2") if k in d]; best=max(d[k]["score"] for k in t); t=[k for k in t if d[k]["score"]>best-.045]
            def lively(k):
                x=feat.load(f"raw/{lang}/{k}.mp3"); h,e=feat.f0(x); v=h[~np.isnan(h)]
                return (12*np.log2(v/np.median(v))).std() if len(v)>4 else 0
            out[n]=max(t,key=lively)
    for k,n in enumerate(CROWD[lang]): out[f"b5-{k}"]=n
    return out
def save(p,x,r=48000):
    with wave.open(p,"wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(r); w.writeframes((np.clip(x,-1,1)*32767).astype("<i2").tobytes())
def one(a):
    lang,n,take=a
    os.environ["VOICE_LANGUAGE"]=lang
    import subprocess
    p=f"raw/{lang}/{take}.mp3"; wub="Wubbo" in n or next((l[1] for l in LINES if l[0]==n),"")=="Wubbo"
    raw=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar","48000","-f","f32le","-"],capture_output=True).stdout,"<f4").astype(float)
    pace=1
    if wub:
        import build_voices as b
        b.INFO["voices"].setdefault("Wubbo",{}); b.INFO["voices"]["Wubbo"]["pace"]=1
        y=b.robot("Wubbo",p); y=np.interp(np.arange(int(len(y)*48000/b.RATE))*b.RATE/48000,np.arange(len(y)),y)
    else: y=raw
    # Where the sound is: louder than -46 dB of its top, over 10 ms
    h=480; e=np.sqrt(np.array([np.mean(raw[k:k+h]**2) for k in range(0,len(raw)-h,h)])); on=np.where(e>e.max()*.006)[0]
    a0=max(on[0]*h-960,0); a1=min(on[-1]*h+h+(4800 if wub else 2400),len(y))
    y=y[a0:a1].copy(); loud=np.abs(y)>.08*np.abs(y).max(); y*=.115/np.sqrt(np.mean(y[loud]**2)); peak=np.abs(y).max()
    if peak>.89: y=np.tanh(y/.89*1.0)*.89
    y[:240]*=np.linspace(0,1,240); y[-960:]*=np.linspace(1,0,960)
    save(f"voice/{lang}/{n}.wav",y)
    al=json.load(open(f"raw/{lang}/{take}.json")); t=[[c,round(s-a0/48000,3),round(f-a0/48000,3)] for c,s,f in zip(al["characters"],al["character_start_times_seconds"],al["character_end_times_seconds"])]
    text="".join(al["characters"]); keep=[]; depth=0
    for c in t:
        if c[0]=="[": depth=1; continue
        if c[0]=="]": depth=0; continue
        if not depth: keep.append(c)
    return n,dict(take=take,length=round(len(y)/48000,3),chars=keep)
if __name__=="__main__":
    lang=sys.argv[1]; os.makedirs(f"voice/{lang}",exist_ok=True); c=pick(lang)
    with ProcessPoolExecutor(3) as p: r=dict(p.map(one,[(lang,n,t) for n,t in c.items()]))
    json.dump(r,open(f"voice/{lang}/times.json","w"),ensure_ascii=False)
    print(lang,len(r),"lines, together",round(sum(v["length"] for k,v in r.items() if not k.startswith("b5")),1),"s")
