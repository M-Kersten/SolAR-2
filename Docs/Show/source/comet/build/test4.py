import sys, os; import numpy as np
from kit import *; from rig import *; from world import *; import space as SP
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); X,M,O=SP.build(); write(root+"/mesh/space.bin",X)
d=env(); e=np.ones(d.shape)*lin("#1a2238")*.35; e=e+patch(d,(-.8,.5,-.7),(.25,.25),.04)[...,None]*np.array([9,8.2,6.8]); e=e+patch(d,(.9,.1,-.5),(.16,.7),.05)[...,None]*np.array([.8,1.1,1.9]); write_hdr(root+"/tex/space.hdr.bin",e)
st=Stage(6/25); n=st.n; o=np.ones(n); z=np.zeros(n)
def still(name,p=(0,0,0),r=(0,0,0),s=1,show=True): st.node(name,p,euler(o*r[0],o*r[1],o*r[2]),s,None if show else o<0)
B=np.array([0,.52,0]); 
still("R.body",B,(12,0,0)); q=euler(o*12,z,z); at=lambda *v: B+turn(q,np.array(v,float))[0]
for s,x,r in (("L",.135,.098),("R",-.135,.082)): st.node("R.eye"+s,at(x,.085,-.235),mul(q,euler(o*-6,z,z))); st.node("R.hood"+s,at(x,.085,-.235),mul(q,euler(o*-6,o*14,z)))
st.node("R.nose",at(0,-.055,-.235),mul(q,euler(z,o*-6,z))); st.node("R.dish",at(.10,.40,.12),mul(q,euler(o*10,o*24,o*10)))
for s,k in (("L",1),("R",-1)): st.node("R.wing"+s,at(k*.31,.02,.04),mul(q,Q((0,0,1),o*k*6)))
still("nucleus",(20,0,0),(20,10,0)); still("sun",(-40,14,30),s=2)
for g in ("bit","bitcold","iceblock"): pass
cam=[((.05,.75,-2.6),(0,.52,0),36),((-.75,.62,-1.25),(.02,.56,-.1),34),((.4,1.3,-5.6),(0,.9,0),42),((20.2,.5,-4.2),(20,0,0),36),((22.5,1.4,-3.0),(20,0,0),34),((0.6,.55,-1.0),(0,.55,-.2),40)]
cp=np.array([k[0] for k in cam],float); tg=np.array([k[1] for k in cam],float); y,p=aim(tg-cp); st.vec("cam:pos",cp); st.vec("cam:rot",euler(y+180,-p,z)); st.vec("cam:lens",np.array([k[2] for k in cam],float),np.linalg.norm(cp-tg,axis=1),.008)
sc=np.array([0,0,0,1,1,0]); st.vec("cam:scene",sc,np.arange(6),0,1); st.write(root+"/t4.anim")
L=[dict(type="sun",d=[-.75,.62,-.62],c=[2.9,2.55,2.1],n=12,spread=.05,spec=1),dict(type="sun",d=[.85,.35,.75],c=[.30,.42,.75],n=5,spread=.12,spec=1),dict(type="dome",c=[.10,.12,.20],c2=[.12,.13,.18],c3=[.05,.05,.07],n=14,spec=0)]
L2=[dict(type="sun",d=[-.9,.25,-.35],c=[3.1,2.7,2.2],n=10,spread=.03,spec=1),dict(type="dome",c=[.05,.06,.10],c2=[.05,.06,.10],c3=[.03,.03,.05],n=10,spec=0)]
scenes=[dict(name="comet",groups=["comet","R"],bounds=[0,.6,.6,4.2],env="space.hdr.bin",envPower=1,bounceColor=[.03,.03,.04],sky="#070b18",skyTop="#03050d",stars=1,lights=L),dict(name="space",groups=["space"],bounds=[20,0,0,1.6],env="space.hdr.bin",envPower=.7,bounceColor=[.01,.01,.02],sky="#070b18",skyTop="#03050d",stars=1,lights=L2)]
write_world(root+"/t4.json",["mesh/space.bin"],M,O,scenes)
