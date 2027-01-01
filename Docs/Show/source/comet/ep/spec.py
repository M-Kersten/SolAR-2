import numpy as np, sys, os, json
from PIL import Image, ImageDraw
from feat import load,R
out=sys.argv[1]; rows=[]
for p in sys.argv[2:]:
    x=load(p); n,h=1024,256
    f=np.lib.stride_tricks.sliding_window_view(np.pad(x,(0,n)),n)[::h]*np.hanning(n); s=20*np.log10(np.abs(np.fft.rfft(f))+1e-4)
    s=np.clip((s-s.max()+75)/75,0,1)[:, :372].T[::-1]
    im=Image.fromarray((s*255).astype("uint8")).resize((1500,190)); d=ImageDraw.Draw(im); d.text((4,2),os.path.basename(p)+f"  {len(x)/R:.1f}s",fill=255)
    j=p.rsplit(".",1)[0]+".json"
    if os.path.exists(j):
        a=json.load(open(j)); L=len(x)/R
        for c,t in zip(a["characters"],a["character_start_times_seconds"]): d.text((t/L*1500,176),c,fill=255)
    rows.append(im)
W=Image.new("L",(1500,195*len(rows)));
for i,r in enumerate(rows): W.paste(r,(0,195*i))
W.save(out,quality=80)
