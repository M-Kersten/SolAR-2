import sys, os, json; import numpy as np
from kit import *; from rig import *; from world import *; import actors as A, odette as OD, shop as SH, wubbo as WB
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); X,M,O=SH.build("nl"); write(root+"/mesh/shop.bin",X); write(root+"/mesh/odette.bin",OD.build())
d=env(); e=np.ones(d.shape)*lin("#6f8f92")*.62; e=e+patch(d,(-.6,.75,-1),(.40,.30),.03)[...,None]*np.array([7.5,6.9,5.9]); e=e+patch(d,(1.2,.35,-.4),(.12,.8),.03)[...,None]*np.array([2.6,2.9,3.3]); e=e+patch(d,(.1,1,.6),(.5,.2),.05,(0,0,1))[...,None]*np.array([2.6,2.3,1.9]); e=e*np.where(d[...,1:2]<-.05,.62,1); write_hdr(root+"/tex/shop.hdr.bin",e)
st=Stage(6/25); n=st.n; o=np.ones(n); z=np.zeros(n); P=lambda *v: np.tile(np.array(v,float),(n,1))
pos=P(-.62,0,-.05); yaw=o*-32; q=euler(yaw,z,z); G=lambda *v: pos+turn(q,np.array(v,float))
A.odette(st,pos,yaw,z,z,z,P(-8,2,0),P(-4,0),o,o*.4,P(.3,.3,.1),P(.034,.012,.2,.45),P(0,0,0),G(.24,.60,-.26),G(-.24,.42,-.10),P(.3,1,.2),P(-.9,.1,.3),o*.12,o*.4,P(0,0),P(0,0))
wp=P(1.28,.34,.02); wy=o*26; wq=euler(wy,z,z); A.wubbo(st,wp,wy,z,z,P(6,2,-4),wp+turn(wq,np.array([.34,.46,-.16])),wp+turn(wq,np.array([-.24,.22,-.16])),P(.3,.2,1),P(-.9,.1,.2),o*.05,o*.3,np.tile(A.eyes("glad"),(n,1)),z,o,P(0,0),P(0,0),z)
def still(name,p=(0,0,0),r=(0,0,0),s=1,show=True): st.node(name,p,euler(o*r[0],o*r[1],o*r[2]),s,None if show else o<0)
still("door",(-2.195,0,1.60)); [still(f"crowd{i}",(-2.195,0,1.60),show=i==0) for i in range(5)]; still("dbell",(-1.32,2.185,1.36)); still("clock1",(-.62,2.20,1.545),(0,0,-60)); still("clock2",(-.62,2.20,1.538),(0,0,70))
for k,(x,y,zz,r) in SH.PLACES.items(): still("w_"+k,(x,y,zz),(20,0,14),r)
gx,gy,gz,gr=SH.PLACES["giant"]; still("w_giantring",(gx,gy,gz),(0,12,16),gr*.80); still("cknob",(.80,.645,.15))
c=(.36,.645,.27); still("caseA",(c[0],c[1]+.085,c[2]),(8,0,0)); still("caseinA",(c[0],c[1]+.085,c[2]),(8,0,0)); still("caseB",(c[0],c[1]+.085,c[2]),(8,0,0)); 
# lower half = caseB upside down shell; lid = caseA
qo=euler(o*8,o*0,z); hinge=np.array([0,0,.165]); lid=mul(qo,Q((1,0,0),o*105)); st.node("caseA",np.array(c)+[0,.085,0]+turn(qo,hinge)-turn(lid,hinge),lid); still("caseH",(c[0],c[1]+.078,c[2]),(8,0,0))
still("mallow",(-.02,.671,.18)); still("flask",(.80,.645,.38)); still("stopper",(.80,.645,.38)); still("flaskin",(.80,.645,.38)); still("flasklabel",(.80,.645,.38)); still("lump",(.36,.80,.10),(20,0,0),show=False); still("label",(.05,.70,.02),(10,8,0),show=False); still("brochure",(1.0,.95,-.2),(20,0,0),show=False); still("lamp",(2.6,.5,-.3),(30,0,0)); 
still("tv",(2.16,.98,.66),(26,0,0)); 
for s in "LR": still("O.mitt"+s,show=False)
for i,(p,a,tilt,k) in enumerate(SH.LEAVES): st.node(f"leaf{i}",p,mul(Q((0,1,0),o*-a),Q((1,0,0),o*-tilt*.75)),k*1.15)
b,h=SH.STEM[0]; st.vec("stem:_P0",*b,1); st.vec("stem:_P1",*(b+[0,.25,0])); st.vec("stem:_P2",*(b+[.01,.45,0])); st.vec("stem:_P3",*(b+[0,h-.25,0]))
st.vec("tvscreen:_Extra",1,.5,0,0)
cam=[((.35,1.02,-3.55),(.38,.80,.2),33),((.1,1.25,-5.4),(-.05,1.25,.6),38),((-1.0,1.15,-1.6),(-1.5,1.25,1.5),36),((.95,1.25,-.75),(1.15,1.20,1.4),34),((.30,1.35,-1.0),(.36,.70,.27),30),((1.5,1.05,-1.7),(1.95,.95,.6),30)]
cp=np.array([k[0] for k in cam]); tg=np.array([k[1] for k in cam]); y,p=aim(tg-cp); st.vec("cam:pos",cp); st.vec("cam:rot",euler(y+180,-p,z)); st.vec("cam:lens",np.array([k[2] for k in cam],float),np.linalg.norm(cp-tg,axis=1),.014); st.vec("cam:scene",0,0,0,1); st.write(root+"/t3.anim")
a,b=A.odette_parts(); a2,b2=A.wubbo_parts(); [m for m in a2 if m["name"]=="W.icon"][0]["props"].update(_MapOn=1,_Map="icon.clamp.png")
b2.append(("W.icon","W.icon","W/W.icon"))
LIGHT=[dict(type="sun",d=[-.62,1.0,-1.0],c=[1.62,1.42,1.18],n=14,spread=.15,spec=1),dict(type="sun",d=[.95,.62,.80],c=[.95,.92,.98],n=6,spread=.14,spec=1),dict(type="dome",c=[.52,.52,.55],c2=[.66,.59,.53],c3=[.30,.28,.30],n=24,spec=0)]
sc=[dict(name="shop",groups=["shop","W","O","props","case"],bounds=[0,.9,.2,3.6],env="shop.hdr.bin",envPower=1,bounceColor=[.13,.105,.088],lights=LIGHT)]
write_world(root+"/t3.json",["mesh/odette.bin","mesh/wubbo.bin","mesh/shop.bin"],M+a+a2,O+b+b2,sc)
