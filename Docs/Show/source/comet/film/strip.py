"""strip.py lang name frame frame ...: five pictures around every jump, from the small film"""
import subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
R="/private/tmp/claude-502/s/858970565733/scratchpad/film/"; l,name=sys.argv[1:3]; F=[int(x) for x in sys.argv[3:]]; W,H=320,180; K=(-3,-2,-1,0,1,2)
want=sorted({f+k for f in F for k in K}); sel="+".join(f"eq(n\\,{w})" for w in want)
b=subprocess.run(["ffmpeg","-v","error","-i",R+f"small/{l}.mp4","-vf",f"select='{sel}'","-fps_mode","passthrough","-pix_fmt","rgb24","-f","rawvideo","-"],capture_output=True).stdout
v=dict(zip(want,np.frombuffer(b,"u1").reshape(-1,H,W,3))); im=Image.new("RGB",(W*len(K),H*len(F))); d=ImageDraw.Draw(im); fo=ImageFont.truetype("/Users/merijn.kersten/SolAR-2/Assets/Art/Fonts/Poppins/Poppins-Bold.ttf",15)
for r,f in enumerate(F):
    for c,k in enumerate(K): im.paste(Image.fromarray(v[f+k]),(c*W,r*H)); d.text((c*W+5,r*H+2),f"{(f+k)/25:.2f}",font=fo,fill=(255,240,120),stroke_width=2,stroke_fill=(0,0,0))
im.save(R+f"out/{name}.jpg",quality=85); print(im.size)
