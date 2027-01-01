import sys, os; import numpy as np
from kit import *; from rig import *; from world import *; import actors as A, wubbo as WB
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
write(root+"/mesh/wubbo.bin",WB.build())
write(root+"/mesh/t1.bin",dict(floor=move(box((6,.1,5),.01),(0,-.05,1)),wall=move(box((6,3,.1),.01),(0,1.5,1.4)),ball=ball(.12),rb=box((.3,.3,.3),.03)))
d=env(); e=np.ones(d.shape)*lin("#5d7f86")*.55; e=e+patch(d,(-.6,.7,-1),(.45,.35),.03)[...,None]*np.array([9,8.2,7]); e=e+patch(d,(1.2,.35,-.4),(.12,.8),.03)[...,None]*np.array([3.2,3.6,4.2]); e=e*np.where(d[...,1:2]<-.05,.55,1); write_hdr(root+"/tex/test.hdr.bin",e)
st=Stage(1); n=st.n; o=np.ones(n); z=np.zeros(n); P=lambda *v: np.tile(np.array(v,float),(n,1))
pos=P(0,.12,0); yaw=o*18
q=euler(yaw,z,z); hl=pos+turn(q,np.array([.36,.62,-.12])); hr=pos+turn(q,np.array([-.20,.30,-.22]))
A.wubbo(st,pos,yaw,z,z,P(-6,4,6),hl,hr,P(.3,.2,1),P(-.9,.1,.2),o*.05,o*.7,np.tile(A.eyes("happy"),(n,1)),z,o,P(0,0),P(0,0),z)
st.node("floor"); st.node("wall"); st.node("ball",(-.55,.12,-.2)); st.node("rb",(.62,.15,.1),Q((0,1,0),25))
cp=np.array([.15,.95,-2.6]); tgt=np.array([0,.58,0]); y,p=aim(tgt-cp); st.vec("cam:pos",*cp); st.vec("cam:rot",euler(np.array([y+180.]),np.array([-p]),np.array([0.]))[0]); st.vec("cam:lens",30,2.6,.02); st.vec("cam:scene",0,0,0,1)
st.write(root+"/t1.anim")
m,ob=A.wubbo_parts(); S=lambda name,**k: dict(name=name,shader="Film/Surface",props={a:(v if not isinstance(v,str) or v[0]!="#" else list(lin(v))+[1]) for a,v in k.items()})
m+=[S("floor",_Color="#a8703f",_Color2="#6b3f22",_Kind=10,_Scale=[9,9,9,1],_Bump=.5,_Rough=.42),S("wall",_Color="#1d6a70",_Color2="#155458",_Kind=3,_Scale=[14,14,14,1],_Bump=.35,_Rough=.8),S("ball",_Color="#f08a5d",_Rough=.25),S("rb",_Color="#9c2418",_Color2="#6e1710",_Kind=5,_Scale=[60,60,60,1],_Bump=.6,_Rough=.5)]
ob+=[("floor","floor","shop/floor"),("wall","wall","shop/wall"),("ball","ball","shop/ball"),("rb","rb","shop/rb")]
sc=[dict(name="shop",groups=["shop","W"],bounds=[0,.8,.3,3.2],env="test.hdr.bin",envPower=1,bounceColor=[.10,.085,.075],lights=[dict(type="sun",d=[-.55,1.0,-.95],c=[1.75,1.55,1.30],n=14,spread=.13,spec=1),dict(type="sun",d=[.9,.55,.75],c=[.75,.80,.95],n=5,spread=.12,spec=1),dict(type="dome",c=[.46,.50,.58],c2=[.50,.44,.40],c3=[.16,.17,.22],n=22,spec=0)])]
write_world(root+"/t1.json",["mesh/wubbo.bin","mesh/t1.bin"],m,ob,sc)
