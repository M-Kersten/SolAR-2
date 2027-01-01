"""Prints the maps of Miranda for "The other half".   python3 print_maps.py PROJECT OUT
PROJECT is the folder of the game: the land that Voyager saw comes from its map of Miranda. OUT gets
  Uranus_BlankMap.png  4096 x 1024: the sheet of paper that stands around the deck. Its left part shows the land that Voyager saw, and the rest is empty.
                             In alpha: how thick the paper is, so how little light comes through
  Uranus_HalfMap.png, Uranus_FullMap.png  1024 x 640: the small map on the easel, two halves of a ball beside each other, before and after the drawing"""
import os, sys
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None; PROJECT,OUT=sys.argv[1:3]; os.makedirs(OUT,exist_ok=True)
moon=np.asarray(Image.open(os.path.join(PROJECT,"Assets/Art/Places/Textures/Uranus_Miranda.jpg")).convert("L")).astype(np.float32)/255; mh,mw=moon.shape
def smooth(n,m,cells,seed):  # soft hills
    r=np.random.default_rng(seed); a=r.random((max(2,int(cells*n/m))+3,cells+3)).astype(np.float32); im=Image.fromarray(a).resize((m,n),Image.BICUBIC); return np.asarray(im)
def soft(a):
    for axis in (0,1): a=(6*a+4*(np.roll(a,1,axis)+np.roll(a,-1,axis))+np.roll(a,2,axis)+np.roll(a,-2,axis))/16
    return a
def fibres(h,w,seed):
    r=np.random.default_rng(seed); a=r.normal(size=(h,w)).astype(np.float32); im=Image.fromarray(a); y=np.asarray(im.resize((w//5,h),Image.BOX).resize((w,h),Image.BICUBIC))*.9; return soft(a)*1.4+y*.5
def bend(v,a,b): return np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
PAPER=np.array([.905,.880,.822],np.float32); PENCIL=np.array([.30,.335,.385],np.float32); INK=np.array([.235,.355,.415],np.float32)
def mapOf(lat,lon):
    y=(.5-lat/np.pi)*mh-.5; x=((lon/(2*np.pi))%1)*mw-.5; j,i=np.floor(y).astype(int),np.floor(x).astype(int); b,a=y-j,x-i; at=lambda q,p: moon[np.clip(q,0,mh-1),p%mw]; return (at(j,i)*(1-a)+at(j,i+1)*a)*(1-b)+(at(j+1,i)*(1-a)+at(j+1,i+1)*a)*b

# --- The large sheet. 160 degrees of a circle of 9 metres, and 8.8 metres high
W,H=4096,1024; WIDE,HIGH,LEFT,LOW=25.13,8.8,-62.,-3.4; x=(np.arange(W)+.5)/W*WIDE; y=HIGH-(np.arange(H)+.5)/H*HIGH+LOW; X,Y=np.meshgrid(x,y); wob=.05*(smooth(H,W,60,3)-.5); wob2=.05*(smooth(H,W,60,4)-.5)
paper=PAPER*(1+.020*fibres(H,W,1)+.05*(smooth(H,W,34,5)-.5)+.03*(smooth(H,W,120,6)-.5))[...,None]
def line(v,every,thick): d=np.abs((v/every)-np.round(v/every))*every; return np.exp(-(d/thick)**2)
grid=np.maximum(np.maximum(line(X+wob,WIDE/16,.013),line(Y+wob2,1.4,.013)),1.5*np.exp(-((Y+wob2)/.022)**2)); grid=np.maximum(grid,.45*np.maximum(line(X+wob,WIDE/80,.008)*(np.abs(Y/1.4-np.round(Y/1.4))<.045),line(Y+wob2,.28,.008)*(np.abs(X/(WIDE/16)-np.round(X/(WIDE/16)))<.045))); uneven=.62+.55*(smooth(H,W,300,7)-.2)
c=paper*(1-(grid*.50*uneven)[...,None])+PENCIL*(grid*.50*uneven)[...,None]
# What Voyager saw: printed in one colour, until where it was dark
lat=-.08-(X/7.2)*.55+Y*.05; lat=np.clip(-.95+X*.115,-1.5,-.02); lon=2.2+(Y*.17); seen=mapOf(lat,lon); seen=(seen-np.percentile(seen,2))/(np.percentile(seen,98)-np.percentile(seen,2)); border=5.4+.9*np.sin(Y*.9)+.55*np.sin(Y*2.3+1)+1.6*(smooth(H,W,26,8)-.5); keep=bend(border-X,-.05,1.5); dots=((np.floor(X/.034)+np.floor(Y/.034))%2)*.10
ink=np.clip(1.02-seen*1.0+dots,0,1)*keep*.80; ink=np.where(keep>0,ink,0); c=c*(1-ink[...,None])+INK*ink[...,None]
edge=np.exp(-((X-border)/.022)**2)*(np.mod(Y,.34)<.21); c=c*(1-.75*edge[...,None])+np.array([.80,.33,.20])*(.75*edge[...,None])
# Folds: worn, and a bit darker beside them
folds=np.zeros((H,W),np.float32); worn=np.zeros((H,W),np.float32)
for k in range(1,10): d=np.abs(X-WIDE*k/10); folds=np.maximum(folds,np.exp(-(d/.11)**2)); worn=np.maximum(worn,np.exp(-(d/.016)**2))
for h in (-.5,2.45): d=np.abs(Y-h); folds=np.maximum(folds,.8*np.exp(-(d/.10)**2)); worn=np.maximum(worn,np.exp(-(d/.014)**2))
fray=.35+.65*(smooth(H,W,420,9)>.5); c=c*(1-.085*folds)[...,None]; w=(worn*fray*.55)[...,None]; c=c*(1-w)+np.array([.955,.935,.89])*w
if True:  # The ring that a mug left behind
    d=np.hypot(X-20.3,(Y+.9)); ring=np.exp(-((d-.42)/.030)**2)*(.5+.5*smooth(H,W,40,11)); c=c*(1-ring[...,None]*np.array([.16,.27,.40]))
thick=np.clip(.80+.25*(smooth(H,W,150,12)-.5)+.10*fibres(H,W,13)+.12*worn+ink*.15,0,1); Image.fromarray((np.clip(np.dstack([c,thick]),0,1)*255+.5).astype(np.uint8),"RGBA").save(os.path.join(OUT,"Uranus_BlankMap.png"))

# --- The small one: both halves, seen from above and from below, like all maps of moons
W,H=1024,640; X,Y=np.meshgrid((np.arange(W)+.5)/H,(np.arange(H)+.5)/H); paper=PAPER*(1+.022*fibres(H,W,21)+.05*(smooth(H,W,14,22)-.5))[...,None]; R=.355
def half(cx,full,after):
    dx,dy=(X-cx)/R,(Y-.5)/R; r=np.hypot(dx,dy); a=np.arctan2(dy,dx); inside=bend(1-r,-.004,.004); lat=np.pi/2*(1-np.clip(r,0,1)); out=np.zeros((H,W,4),np.float32)
    lines=np.maximum(np.maximum.reduce([np.exp(-((r-k/3)*R/.0016)**2) for k in (1,2)]),np.exp(-((np.abs(np.mod(a+np.pi/12,np.pi/6)-np.pi/12))*r*R/.0014)**2)*(r>.05)); rim=np.exp(-((r-1)*R/.0024)**2); return r,a,inside,lat,lines,rim
base=paper.copy(); after=paper.copy()
for which,cx in ((0,.42),(1,1.18)):
    r,a,inside,lat,lines,rim=half(cx,0,0); s=mapOf(-lat if which==0 else -lat,a if which==0 else -a+1.1); s=(s-np.percentile(s,2))/(np.percentile(s,98)-np.percentile(s,2)); print_=np.clip(1.0-s*.95,0,1)*.82*inside
    for im in ((base,after) if which==0 else (after,)):
        amount=print_ if which==0 else print_*.72; colour=INK if which==0 else np.array([.36,.45,.52],np.float32); im[:]=im*(1-amount[...,None])+colour*amount[...,None]
    for im in (base,after): l=np.clip(lines*.42*inside+rim*.8,0,1)[...,None]; im[:]=im*(1-l)+PENCIL*l
for im,name in ((base,"HalfMap"),(after,"FullMap")):
    f=np.exp(-((X-.8)/.02)**2)*.07+np.exp(-((Y-.5)/.02)**2)*.05; w=(np.exp(-((X-.8)/.0022)**2)+np.exp(-((Y-.5)/.0022)**2))[...,None]*.35; im[:]=(im*(1-f)[...,None])*(1-w)+.95*w; Image.fromarray((np.clip(im,0,1)*255+.5).astype(np.uint8)).resize((1024,512),Image.LANCZOS).save(os.path.join(OUT,f"Uranus_{name}.png"))
