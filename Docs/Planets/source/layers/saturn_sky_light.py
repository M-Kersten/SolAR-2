"""Ice is nearly white, and Saturn and the ice all around light its shadows. PaintedIce.shader does that for the lumps that have a shape, and
this for the ones that stay in the picture of the sky. Keep the numbers the same as in Saturn_IceFar.mat.
    python3 saturn_sky_light.py WORK      after saturn_ice.py WORK back. Writes WORK/Saturn_Back_light.jpg (in the game: Saturn_Back.jpg, 4096 px)"""
import sys

import numpy as np
from PIL import Image
work = sys.argv[1]; W, H = 8192, 4096  # As large as the pictures that equi made for saturn_ice.py
TINT=np.array([1.15,1.12,1.05],np.float32); FILL=np.array([.105,.092,.069],np.float32); DUST=np.array([.44,.405,.34],np.float32); HAZE=.0045
lin=lambda a: np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).astype(np.float32)
srgb=lambda s: np.where(s<=.0031308,s*12.92,1.055*np.maximum(s,1e-9)**(1/2.4)-.055)
def lift(src,out,share=.55):
    im=lin(np.asarray(Image.open(src).convert('RGB').resize((W,H),Image.BOX)).astype(np.float32)/255); q=np.fromfile(f'{work}/lumps_id.i32',np.int32).reshape(H,W); d=np.fromfile(f'{work}/lumps_dist.f32',np.float32).reshape(H,W)
    m=(q>=0).astype(np.float32)[...,None]; m[:H//2]=0; a=np.arange(W)/W*2*np.pi-np.pi; side=(share+.35*np.cos(a))[None,:,None].astype(np.float32)
    c=im*TINT+FILL*side; dust=(1-np.exp(-np.clip(np.nan_to_num(d,posinf=400),0,400)*HAZE))[...,None]*.5; c=c+(DUST*(.55+.45*np.cos(a))[None,:,None]-c)*dust
    r=srgb(im*(1-m)+c*m); Image.fromarray((np.clip(r,0,1)*255+.5).astype(np.uint8)).resize((4096,2048),Image.LANCZOS).save(out,quality=92)
lift(f'{work}/Saturn_Back.jpg', f'{work}/Saturn_Back_light.jpg')
