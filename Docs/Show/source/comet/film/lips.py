"""lips.py lang tag t0 t1 step x0 x1 y0 y1: a strip of one mouth while it talks, with the letters that sound"""
import json, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
R="/private/tmp/claude-502/s/858970565733/scratchpad/film/"; lang,tag=sys.argv[1:3]; t0,t1=float(sys.argv[3]),float(sys.argv[4]); st=int(sys.argv[5]); box=[float(v) for v in sys.argv[6:10]]
j=json.load(open(R+f"ep_{lang}.sound.json")); T=json.load(open(R+f"../ep/voice/{lang}/times.json")); f=list(range(int(t0*25),int(t1*25),st))
[os.remove(R+"out/look/"+n) for n in os.listdir(R+"out/look") if n.startswith(tag+"_")]
subprocess.run([R+"job.sh",tag,json.dumps(dict(cmd="render",world=f"ep_{lang}.json",anim=f"ep_{lang}.anim",parts=f"ep_{lang}.dots",output=R+f"out/look/{tag}_%.jpg",frames=f,width=960,height=540,samples=16,shutter=.5,exposure=1))],capture_output=True)
C=8; W,H=240,int(240*(box[3]-box[2])*540/((box[1]-box[0])*960)); im=Image.new("RGB",(C*W,-(-len(f)//C)*(H+22))); d=ImageDraw.Draw(im); fo=ImageFont.truetype("/Users/merijn.kersten/SolAR-2/Assets/Art/Fonts/Poppins/Poppins-Bold.ttf",16)
for k,n in enumerate(f):
    a=Image.open(R+f"out/look/{tag}_{n:05d}.jpg"); a=a.crop((int(box[0]*960),int(box[2]*540),int(box[1]*960),int(box[3]*540))).resize((W,H),3); x,y=k%C*W,k//C*(H+22); im.paste(a,(x,y+22)); t=n/25; s=""
    for q in j["starts"]:
        if j["starts"][q]<=t<j["ends"][q] and q in T: s+="".join(("["+c+"]") if a_<=t-j["starts"][q]<b_ else c for c,a_,b_ in T[q]["chars"] if abs((a_+b_)/2-(t-j["starts"][q]))<.35)
    d.text((x+4,y+1),f"{t:.2f} {s}",font=fo,fill=(255,240,180))
im.save(R+f"out/{tag}.jpg",quality=88); print(R+f"out/{tag}.jpg",im.size)
