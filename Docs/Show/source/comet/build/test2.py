import sys, os, json; import numpy as np
from kit import *; from rig import *; from world import *; import actors as A, odette as OD
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); write(root+"/mesh/odette.bin",OD.build())
st=Stage(8/25); n=st.n; o=np.ones(n); z=np.zeros(n); P=lambda *v: np.tile(np.array(v,float),(n,1))
pos=P(0,0,0); yaw=np.array([0,28,75,0,0,-20,0,12.]); q=euler(yaw,z,z); G=lambda *v: pos+turn(q,np.array(v,float))
mouth=np.array([[.030,.0,.0,.22],[.034,.0,0,.45],[.030,0,0,.2],[.030,.026,.6,.1],[.017,.020,1,0],[.036,.030,.5,.55],[.028,.0,0,-.35],[.030,.012,.3,.3]])
A.odette(st,pos,yaw,z,z,z,P(0,3,0),P(0,0),np.array([1,1,1,1.3,.45,1,0,1.]),np.array([.1,.4,.1,0,.2,.8,.2,.3]),np.array([[0,0,0],[.3,.3,.1],[0,0,0],[1,1,.4],[-.2,.8,0],[.5,.5,.2],[.1,.1,.5],[0,0,0.]]),mouth,P(0,0,0),G(.27,.52,-.16),G(-.20,.62,-.26),P(.6,.2,.6),P(-.3,-.1,1),o*.25,o*.55,P(0,0),P(0,0))
wp=P(.85,.30,0); wq=euler(o*18,z,z); A.wubbo(st,wp,o*18,z,z,P(4,2,-4),wp+turn(wq,np.array([.36,.50,-.12])),wp+turn(wq,np.array([-.24,.25,-.18])),P(.3,.2,1),P(-.9,.1,.2),o*.05,o*.3,np.tile(A.eyes("glad"),(n,1)),z,o,P(0,0),P(0,0),z); st.node("floor"); st.node("wall"); st.node("ball",(-.9,.12,.5)); st.node("rb",(.45,.15,.7),Q((0,1,0),25))
cam=[((.0,1.08,-1.55),(0,1.09,0),24),((.0,1.08,-1.55),(0,1.09,0),24),((.0,1.08,-1.55),(0,1.09,0),24),((.0,1.08,-1.55),(0,1.09,0),24),((.0,1.08,-1.55),(0,1.09,0),24),((.0,1.08,-1.55),(0,1.09,0),24),((.0,1.08,-1.55),(0,1.09,0),24),((.25,.95,-3.3),(.38,.66,0),31)]
cp=np.array([c[0] for c in cam]); tg=np.array([c[1] for c in cam]); y,p=aim(tg-cp); st.vec("cam:pos",cp); st.vec("cam:rot",euler(y+180,-p,z)); st.vec("cam:lens",np.array([c[2] for c in cam],float),np.linalg.norm(cp-tg,axis=1)-.12,.012); st.vec("cam:scene",0,0,0,1); st.write(root+"/t2.anim")
d=json.load(open(root+"/t1.json")); m,ob=A.odette_parts(); m2,o2=A.wubbo_parts(); m+=m2; ob+=o2; w=[x for x in d["mats"] if x["name"] in("floor","wall","ball","rb")]
sc=d["scenes"]; sc[0]["groups"]=["shop","O","W"]; sc[0]["lights"][2]=dict(type="dome",c=[.62,.62,.66],c2=[.78,.70,.64],c3=[.22,.22,.27],n=22,spec=0); sc[0]["bounceColor"]=[.13,.105,.09]
write_world(root+"/t2.json",["mesh/odette.bin","mesh/wubbo.bin","mesh/t1.bin"],m,ob+[(x,x,"shop/"+x) for x in("floor","wall","ball","rb")],sc); e=json.load(open(root+"/t2.json")); e["mats"]+=w; json.dump(e,open(root+"/t2.json","w"))
