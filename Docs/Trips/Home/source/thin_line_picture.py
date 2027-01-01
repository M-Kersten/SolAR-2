"""The picture in the-thin-line.md: the view from the deck in orbit, 40 degrees wide, with a finger to scale.
The finger is 1.2 cm thick and 6 cm long, 45 cm from the eye. Run it in the main folder of the project:
   python3 Docs/Trips/Home/source/thin_line_picture.py
"""
import numpy as np, math
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
src=np.asarray(Image.open('Assets/Art/Places/Textures/Earth.jpg').convert('RGB')).astype(np.float32); H0,W0=src.shape[:2]
W,H=1400,800; fov=40; f=W/2/math.tan(math.radians(fov/2)); yaw0,pitch=math.radians(8),math.radians(-17)
x,y=np.meshgrid(np.arange(W)-W/2+.5,H/2-np.arange(H)-.5); z=np.full_like(x,f)
y2=y*math.cos(pitch)+z*math.sin(pitch); z2=-y*math.sin(pitch)+z*math.cos(pitch)
lon=np.arctan2(x,z2)+yaw0; lat=np.arctan2(y2,np.hypot(x,z2))
u=(lon/(2*math.pi)+.5)*W0-.5; v=(.5-lat/math.pi)*H0-.5
u0=np.floor(u).astype(int); v0=np.floor(v).astype(int); a=(u-u0)[...,None]; b=(v-v0)[...,None]
g=lambda i,j: src[np.clip(j,0,H0-1),i%W0]
img=(g(u0,v0)*(1-a)+g(u0+1,v0)*a)*(1-b)+(g(u0,v0+1)*(1-a)+g(u0+1,v0+1)*a)*b
im=Image.fromarray(img.clip(0,255).astype(np.uint8)); im=im.resize((W*2,H*2),Image.LANCZOS)
def at(lo,la):
    lo=math.radians(lo)-yaw0; la=math.radians(la); X=math.cos(la)*math.sin(lo); Y=math.sin(la); Z=math.cos(la)*math.cos(lo)
    y1=Y*math.cos(pitch)-Z*math.sin(pitch); z1=Y*math.sin(pitch)+Z*math.cos(pitch); return (2*(W/2+f*X/z1),2*(H/2-f*y1/z1))
d=ImageDraw.Draw(im); thick=math.degrees(math.atan(.012/.45)); L=math.degrees(math.atan(.06/.45)); mid=-19.25
print('finger',round(thick,2),'x',round(L,2),'degrees; line on picture px', (at(8,-18.4)[1]-at(8,-20)[1])/2)
pts=[]; r=thick/2; x0=6
for k in range(0,41): lo=x0+(L-r)*k/40; pts.append(at(lo,mid+r))
for k in range(0,21): t=math.pi/2-math.pi*k/20; pts.append(at(x0+L-r+r*math.cos(t),mid+r*math.sin(t)))
for k in range(40,-1,-1): lo=x0+(L-r)*k/40; pts.append(at(lo,mid-r))
d.polygon(pts,fill=(58,50,48)); d.line(pts+[pts[0]],fill=(247,232,205),width=6,joint='curve')
im.resize((W,H),Image.LANCZOS).save('Docs/Trips/Home/images/thin-line.jpg',quality=88)
