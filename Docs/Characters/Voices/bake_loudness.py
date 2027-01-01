"""How loud every voice is, 20 times per second, in one small file: Assets/Resources/VoiceLoudness.bytes. The game can't look into a
compressed sound, so this has to run again after new recordings. A voice that is not in the file moves no eyes, that is all.
    python3 bake_loudness.py                 English
    python3 bake_loudness.py Dutch           the voices in Assets/Art/VoicesDutch, to Assets/Settings/Languages/Dutch_Loudness.bytes
The file: int32 number of voices; for each voice: name (BinaryWriter string), int32 number of values, that many bytes (0 to 255)."""
import os,sys,wave,struct,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(os.environ.get('SOLAR_ASSETS',os.path.join(HERE,'..','..','..','Assets')),''); LANGUAGE=sys.argv[1] if len(sys.argv)>1 else ''; V=ASSETS+'Art/Voices'+LANGUAGE+'/'; RATE=20
def curve(path):
    w=wave.open(path); f=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768
    n=int(np.ceil(len(a)/f*RATE))+1; half=int(f*.03); c=np.concatenate([[0],np.cumsum(a*a)]); out=np.zeros(n)
    for i in range(n):
        m=int(i*f/RATE); lo,hi=max(m-half,0),min(m+half,len(a))
        if hi>lo: out[i]=np.sqrt(max(c[hi]-c[lo],0)/(hi-lo))
    return out,len(a)/f
def bake():
    r={}
    for who in sorted(os.listdir(V)):
        if not os.path.isdir(V+who): continue
        cs={f[:-4]:curve(V+who+'/'+f) for f in sorted(os.listdir(V+who)) if f.endswith('.wav')}
        if not cs: continue
        loud=np.percentile(np.concatenate([c for c,_ in cs.values()]),92)         # the same person is always as loud
        for n,(c,l) in cs.items(): r[n]=(np.clip(c/loud,0,1)**.7,l,who)
    return r
if __name__=='__main__':
    r=bake(); out=ASSETS+(f'Settings/Languages/{LANGUAGE}_Loudness.bytes' if LANGUAGE else 'Resources/VoiceLoudness.bytes')
    with open(out,'wb') as f:
        f.write(struct.pack('<i',len(r)))
        for n,(c,l,w) in r.items():
            b=n.encode(); assert len(b)<128; f.write(bytes([len(b)])+b+struct.pack('<i',len(c))+(c*255).round().astype(np.uint8).tobytes())
    print(len(r),'clips',os.path.getsize(out),'bytes; same name twice:',len(r)!=sum(len([x for x in os.listdir(V+w) if x.endswith('.wav')]) for w in os.listdir(V) if os.path.isdir(V+w)))
    a=np.concatenate([c for c,_,w in r.values() if w=='Wubbo']); print('Wubbo: silent part of the time (<.08)',(a<.08).mean().round(2),'mean',a.mean().round(2),'p50',np.median(a).round(2),'p90',np.percentile(a,90).round(2))
