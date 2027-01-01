import os
import numpy as np
from PIL import Image
p=os.path.expanduser('~/SolARShow/stage/wall.png'); im=np.asarray(Image.open(p)).copy(); H,W,_=im.shape; k=round(H*.088)
rng=np.random.default_rng(3); n=60; col=np.arange(W)*n//W; tone=rng.uniform(.0,.55,n)[col][None]+(rng.random((k,W))-.5)*.16
vein=np.asarray(Image.fromarray((rng.random((3,W//3))*255).astype('uint8')).resize((W,k),Image.BICUBIC),float)/255-.5
t=np.clip(tone+.25*vein+.12,0,1)[...,None]; c=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],float)
w=c('1f6266')*(1-t)+c('123f44')*t; seam=(np.arange(W)*n%W)<n*3; w[:,seam]*=.5
w[:22]=c('a8733f')*(1-t[:22]*.6); w[20:24]*=.5; w[-34:]=c('8a5a32')*(1-t[-34:]*.6)
im[-k:]=np.clip(w,0,255); Image.fromarray(im).save(p)
