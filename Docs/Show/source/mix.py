"""mix.py nl|en   makes out/LANG.wav, out/LANG.srt and the whole film out/LANG.mp4 from the sections"""
import sys, json, subprocess, os
import numpy as np
import edit as e
from edit import S,P,L,NL,tr,ORDER,frames,FPS,said,GREEN,SOCK,SLAM,ST,COUNT
R=48000; A=P+'Assets/Art/'
start,n={},0
for s in ORDER: start[s]=n/FPS; n+=frames(s)
total=n/FPS; N=int(total*R)+R//10
def load(path,ch=1,raw=False):
    b=subprocess.check_output(['ffmpeg','-loglevel','error',*(['-f','f32le','-ar','48000','-ac','2'] if raw else []),'-i',path,'-f','f32le','-ar',str(R),'-ac',str(ch),'-'])
    return np.frombuffer(b,np.float32).reshape(-1,ch).copy()
bus={k:np.zeros((N,2),np.float32) for k in('voice','fx','music','air')}
def lay(k,x,t,gain=1.,pan=0.):
    i=int(t*R); x=x[:max(0,N-i)]; bus[k][i:i+len(x)]+=x*gain*np.array([1-max(0,pan),1+min(0,pan)],np.float32)
def fade(x,a,b):
    x=x.copy(); a,b=int(a*R),int(b*R)
    if a: x[:a]*=np.linspace(0,1,a)[:,None]
    if b: x[-b:]*=np.linspace(1,0,b)[:,None]
    return x
def level(x):
    """Loudness of speech: the loud half of it."""
    q=x[:len(x)//2400*2400,0].reshape(-1,2400); q=np.sqrt((q**2).mean(1)); return np.sqrt((np.sort(q)[len(q)//2:]**2).mean())
SAY=10**(-17/20); subs=[]
def voice(x,t,text=None,who=0):
    lay('voice',x,t,SAY/level(x))
    if text: subs.append((t,t+len(x)/R,text))
D=A+tr('VoicesDutch/','Voices/')
for s in('s1','s2','s3','s4','s5','s8'):
    for l in map(json.loads,open(f'{S}stage/{L}/{s}.jsonl')):
        c=l['clip']; voice(load(f"{D}{c.split('_')[0]}/{c}.wav"),start[s]+l['t'],l['text'])
def cuts(file,c,at,lines):
    x=load(P+'Docs/Characters/Voices/'+tr('nl/','')+'robot/'+file+'.wav'); g=SAY/level(x); t=at
    for a,b in c['cut']: lay('voice',fade(x[int(a*R):int(b*R)],.008,.03),t,g); t+=b-a
    for a,b,w in lines: subs.append((at+a,at+b,w))
if NL:
    cuts('Wubbo_775f7dc7',GREEN,start['green'],[(0,2.5,'Zonlicht verwarmt de grond van Venus.'),(2.95,7.0,'De grond geeft die warmte weer af,\nmaar ze kan bijna niet weg.'),(7.15,12.2,'De lucht is bijna helemaal koolstofdioxide,\nen dat gas houdt warmte vast.'),(12.45,14.3,'Dat heet het broeikaseffect.'),(14.45,17.2,'Maar Venus heeft er veel te veel van.')])
    cuts('Wubbo_e42f0f4b',SOCK,start['sock'],[(0,2.6,'Pak twee ijsblokjes die even groot zijn.'),(2.85,4.4,'Leg er een op een bord.'),(4.65,8.4,'Wikkel het andere in een dikke wollen sok,\nen leg het ernaast.'),(8.6,10.4,'Welk blokje smelt het eerst?'),(10.6,12.5,'Raad het voordat je kijkt!')])
else:
    cuts('Wubbo_3eeb11ab',GREEN,start['green'],[(0,2.6,'Sunlight warms the ground of Venus.'),(2.95,7.0,'The ground gives off that warmth again,\nbut it can hardly get away.'),(7.3,12.4,'The air is nearly all carbon dioxide,\nand that gas holds on to warmth.'),(12.7,14.8,'This is called the greenhouse effect.'),(15.1,17.7,'But Venus has far too much of it.')])
    cuts('Wubbo_db6398a6',SOCK,start['sock'],[(0,2.4,'Take two ice cubes of the same size.'),(2.65,4.1,'Put one on a plate.'),(4.25,8.5,'Wrap the other one in a thick woolly sock,\nand put it next to the first.'),(8.7,10.7,'Which one melts first?'),(11.0,12.9,'Take a guess before you look!')])
for s in('s3','s4','s5'):    # The sound of the place itself, recorded in Unity. It is soft there
    x=load(f'{S}stage/{L}/{s}.f32',2,True); lay('air',fade(x[:frames(s)*R//FPS],.25,.3),start[s],2.6)
fx=lambda name,t,g=1.,pan=0.: lay('fx',load(A+name+'.wav'),t,g,pan)
ps,es='Props/Sounds/','Sound/Effects/'; T=start['title']
for k in range(8): fx(ps+'Card',T+.2+k*.2,1.0 if k<7 else 1.4,(-.5,.5,-.35,.35,-.2,.2,.1,0)[k])
for t in(T+SLAM+.1,start['s9']+ST+.1): fx(ps+'Stamp',t,1.5); fx(ps+'Wood',t,1.3)
fx(es+'Wubbo_Appear',T+SLAM+.15,.6); fx(ps+'Bell',start['s2']+.02,.32); fx(es+'Trip_Leave',start['s3']+said('s3','Visit')['t']+said('s3','Visit')['d']+.1,.8); fx(es+'Trip_Land',start['s4']+.1,.8)
a=start['s4']+said('s4','Melted')['t']; fx(ps+'Tag',a+1.6,1.); fx(ps+'Tag',a+4.6,1.); fx(ps+'Unroll',start['green']-.02,.7); fx(ps+'Page',start['sock'],.7); fx(ps+'Roll_Up',start['s8'],.7)
g=start['green']
for t in(GREEN['sun']+.35,GREEN['back']+.6,GREEN['co2']+.2,GREEN['name'],GREEN['much']+1): fx(ps+'Tag',g+t,.8)
g=start['sock']
for t in(SOCK['two']+.2,SOCK['two']+.45,SOCK['on']+.38): fx(ps+'Land',g+t,1.1)
for t in(SOCK['ask'],SOCK['ask']+.35,SOCK['guess']): fx(ps+'Tag',g+t,.8)
for k in range(int(COUNT)): fx(ps+'Rocker',g+SOCK['end']+.05+k,.9)
fx(ps+'Bell',g+SOCK['end']+.05+COUNT,.35); fx(ps+'Page',start['end'],.7)
def music(name,a,b,gain,at=0.,i=.6,o=.8):
    x=load(A+f'Sound/Music/{name}.ogg',2)[int(at*R):]; n=int((b-a)*R)
    while len(x)<n: x=np.concatenate([x,x])
    lay('music',fade(x[:n],i,o),a,gain)
music('Kiosk',0,start['s3']+.5,.8,0,.1,.9); music('Space',start['s3']-.2,start['s4']+.4,.95,0,.6,.7); music('Venus',start['s4'],start['green']+.3,.85,0,1.2,.8)
music('Kiosk',start['green'],total,.72,20,.6,2.2)
v=np.abs(bus['voice']).max(1); k=R//100; e_=v[:len(v)//k*k].reshape(-1,k).max(1); on=(e_>.02).astype(float)
near=np.convolve(on,np.ones(45),'same')>0        # Music steps back a moment before he speaks, and waits a moment after
soft=np.convolve(np.pad(near.astype(float),40,'edge'),np.hanning(41)/np.hanning(41).sum(),'same')[40:-40]
duck=np.interp(np.arange(N)/k,np.arange(len(soft))+.5,1-.62*soft)[:,None]
out=bus['voice']+bus['fx']*.55+bus['music']*duck*.62+bus['air']*(1-.35*(1-duck)/.62)
for s in('voice','music'): print(s,'rms dB',round(20*np.log10(np.sqrt((bus[s]*(duck*.62 if s=='music' else 1))[np.interp(np.arange(N)/k,np.arange(len(on)),on)>.5].__pow__(2).mean())),1),end='  ')
wav=f'{S}edit/out/{L}_mix.f32'; out.astype(np.float32).tofile(wav); src=['-f','f32le','-ar','48000','-ac','2','-i',wav]
m=subprocess.run(['ffmpeg','-hide_banner',*src,'-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; m=json.loads(m[m.rindex('{'):m.rindex('}')+1])
gain=-14-float(m['input_i']); print('loudness',m['input_i'],'peak',m['input_tp'],'gain',round(gain,1))
subprocess.check_call(['ffmpeg','-y','-loglevel','error',*src,'-af',f'volume={gain}dB,alimiter=limit=0.82:attack=3:release=60:level=false','-ar','48000','-c:a','pcm_s16le',f'{S}edit/out/{L}.wav'])
stampit=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t//60%60,t%60,round(t%1*1000)%1000)
subs.sort(); open(f'{S}edit/out/{L}.srt','w').write('\n'.join(f'{i+1}\n{stampit(a)} --> {stampit(min(b,subs[i+1][0]-.02) if i+1<len(subs) else b)}\n{w}\n' for i,(a,b,w) in enumerate(subs)))
json.dump(dict(start=start,total=total),open(f'{S}edit/out/{L}_times.json','w')); print({k:round(v,2) for k,v in start.items()},'total',round(total,2))
if os.path.exists(f'{S}edit/out/{L}_end.mp4'):
    open(f'{S}edit/out/{L}.txt','w').write(''.join(f"file '{L}_{s}.mp4'\n" for s in ORDER))
    subprocess.check_call(['ffmpeg','-y','-loglevel','error','-f','concat','-i',f'{S}edit/out/{L}.txt','-i',f'{S}edit/out/{L}.wav','-c:v','copy','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',f'{S}edit/out/{L}.mp4'])
