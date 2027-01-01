"""pops.py lang: pictures that jump in the middle of a shot, found in the small film"""
import json, subprocess, sys, numpy as np
R="/private/tmp/claude-502/s/858970565733/scratchpad/film/"; l=sys.argv[1]; W,H=160,90
b=subprocess.run(["ffmpeg","-v","error","-i",R+f"small/{l}.mp4","-vf",f"scale={W}:{H}:flags=area","-pix_fmt","gray","-f","rawvideo","-"],capture_output=True).stdout
v=np.frombuffer(b,"u1").reshape(-1,H,W).astype("f4"); n=len(v); j=json.load(open(R+f"ep_{l}.sound.json")); cuts={int(round(c[0]*25)) for c in j["cuts"]}|{int(np.ceil(c[0]*25-1e-6)) for c in j["cuts"]}
d=np.abs(np.diff(v,axis=0)); m=d.mean((1,2)); near=lambda i: any(i+1+k in cuts for k in (-1,0,1)); out=[]
for i in range(2,n-3):
    if near(i): continue
    a=[m[i+k] for k in (-3,-2,-1,1,2,3) if 0<=i+k<len(m) and not near(i+k)]
    if not a: continue
    base=np.median(a); 
    if m[i]>2.2 and m[i]>2.6*base+.8: out.append((round(m[i]/(base+.3),1),i+1,round((i+1)/25,2),round(float(m[i]),1),round(float(base),1)))
starts=sorted(j["starts"].items(),key=lambda q:q[1])
def line(t): c=[k for k,s in starts if s<=t]; return c[-1] if c else "-"
print(l,n,"pictures",len(out),"jumps"); [print(f"picture {i} at {t}  change {a} against {b_}  after {line(t)}") for r,i,t,a,b_ in sorted(out,key=lambda q:q[2])]
