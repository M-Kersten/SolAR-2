"""The studio of the show: a round wall with a starry mural, and a wooden floor. Ink and grain of the travel posters."""
import os
import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT=os.path.expanduser('~/SolARShow/stage/')
rng=np.random.default_rng(4)
c=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],float)/255
def grain(h,w,s,seed):
    n=np.random.default_rng(seed).random((max(2,int(h/s)),max(2,int(w/s))))
    a=np.asarray(Image.fromarray((n*255).astype('uint8')).resize((w,h),Image.BICUBIC),float)/255
    return a-.5
W,H=6000,2150   # 200 degrees at 3.4 m = 11.9 m wide, 4.2 m high
g=.6*grain(H,W,1.6,1)+.4*grain(H,W,4,2)
y=np.linspace(1,0,H)[:,None]; x=np.linspace(-1,1,W)[None]
def ink(art,mask,light,dark,amount,hard=.16):
    d=np.clip((amount+g*.75-.5+hard)/(2*hard),0,1); d=d*d*(3-2*d); d=d[...,None]
    return art*(1-mask[...,None])+(c(light)*(1-d)+c(dark)*d)*mask[...,None]
one=np.ones((H,W))
# a warm glow behind the kiosk, dark at the sides
r=np.hypot(x*1.9,(y-.42)*1.25)
art=ink(np.zeros((H,W,3)),one,'2f7275','0d3539',np.clip(.12+.95*r,0,1))
def mask(draw,blur=0):
    im=Image.new('L',(W,H)); draw(ImageDraw.Draw(im)); 
    return np.asarray(im.filter(ImageFilter.GaussianBlur(blur+.8)),float)/255
XX=np.arange(W)[None]; YY=np.arange(H)[:,None]
def ball(cx,cy,rad,light,dark,bands=None):
    global art
    m=mask(lambda d:d.ellipse([cx-rad,cy-rad,cx+rad,cy+rad],fill=255))
    t=np.clip(.45+((XX-cx)*.6+(YY-cy)*.7)/(1.9*rad),0,1)
    if bands: t=np.clip(t*.7+.22*np.sin((YY-cy+.12*(XX-cx))/rad*bands)+.1,0,1)
    art=ink(art,m,light,dark,t)
def ring(cx,cy,a,b,wide,front):
    global art
    def d(p):
        p.ellipse([cx-a,cy-b,cx+a,cy+b],fill=255); p.ellipse([cx-a+wide,cy-b+wide*b/a,cx+a-wide,cy+b-wide*b/a],fill=0)
        p.rectangle([0,0,W,cy] if front else [0,cy,W,H],fill=0)
    art=ink(art,mask(d),'f0cf94','a8733f',one*.4)
# stars
def stars(d):
    for _ in range(900):
        px,py,s=rng.uniform(0,W),rng.uniform(0,H*.86),rng.choice([1.5,2.2,3.2,4.5],p=[.5,.3,.15,.05]); d.ellipse([px-s,py-s,px+s,py+s],fill=int(rng.uniform(90,230)))
    for _ in range(26):
        px,py,s=rng.uniform(0,W),rng.uniform(0,H*.7),rng.uniform(12,26); d.polygon([(px,py-s),(px+s*.16,py-s*.16),(px+s,py),(px+s*.16,py+s*.16),(px,py+s),(px-s*.16,py+s*.16),(px-s,py),(px-s*.16,py-s*.16)],fill=235)
art=ink(art,mask(stars),'f6ddb0','f0cf94',one*.2)
# dotted route of the trip
way=[(300+i*(W-600)/600, 560+230*math.sin(i/600*math.pi*2.2+.4)) for i in range(601)]
def route(d):
    for i in range(0,600,9): d.line(way[i:i+5],fill=190,width=9)
art=ink(art,mask(route),'f08a5d','d0603c',one*.3)
ball(1050,820,250,'e59a5c','7a2f1e',9); ring(2050,470,300,70,60,False); ball(2050,470,150,'f0cf94','9c6a3a',7); ring(2050,470,300,70,60,True)
ball(4050,480,130,'8fc7c4','2b6a6e'); ball(4950,830,230,'f2bb62','b0592c',5); ball(5500,420,70,'dcc79c','6b5a45'); ball(420,430,95,'d9713f','8f2f1c')
# wooden skirting
sk=(y<.085)*one; planks=np.clip(.35+.5*grain(H,W,40,8)*1+.3*(y<.012)+.35*((y>.078)&(y<.085)),0,1); art=ink(art,sk,'a86f3e','5a3420',planks*one)
Image.fromarray((np.clip(art,0,1)*255).astype('uint8')).save(OUT+'wall.png')
# floor: planks and a round rug
N=3000; m=7.6; p=int(.16/m*N)
yy,xx=np.mgrid[0:N,0:N]; col=xx//p; tone=rng.uniform(0,.5,col.max()+1)[col]; 
veins=np.asarray(Image.fromarray((rng.random((40,N))*255).astype('uint8')).resize((N,N),Image.BICUBIC),float)/255
off=rng.integers(0,N,col.max()+1)[col]; seam=((yy+off)%int(1.4/m*N)<4)|(xx%p<4)
t=np.clip(.2+tone*.6+.35*(veins-.5),0,1)[...,None]; f=c('b98553')*(1-t)+c('7d4e2c')*t; f[seam]*=.55
d=np.hypot(xx-N/2,yy-N/2*1.0)/N*m   # metres from the middle
gg=.5*(rng.random((N,N))-.5)[...,None]
for r0,r1,k in((0,1.75,'1c5a5e'),(1.55,1.62,'f0cf94'),(1.35,1.40,'f08a5d')):
    a=((d>=r0)&(d<r1))[...,None]; f=np.where(a,c(k)*(1+.35*gg),f)
f*=np.clip(1.08-.16*d,.35,1)[...,None]
Image.fromarray((np.clip(f,0,1)*255).astype('uint8')).save(OUT+'floor.png')
