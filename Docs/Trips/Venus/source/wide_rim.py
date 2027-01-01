"""Closes the gap along the edge of the volcano that opened when the player leaned 30 cm: a wider rim, and a sheet that stays under the edge.

    python3 wide_rim.py WORK     needs WORK/Volcano_distance.npz (build_places.py makes it) and WORK/Volcano_shapes.npz: the points and triangles of the
                                 mesh GroundLow in Volcano.fbx, as GroundLow_v and GroundLow_t (x right, y ahead, z up, metres from the eyes)

What went wrong: the edge is 7 to 14 m away and behind it lies only the valley, painted on the sky. The rim of relief.py is 1 degree wide, but a head that
leans 30 cm uncovers up to 3 degrees there. And the simple sheet behind the net stuck out above the painted edge, with the colour of the valley on it.
Now 1 / distance of the rim falls evenly, from the edge to nothing. So its inner side goes along with the edge, its outer side stays with the sky, and the
valley in between stretches a little. Writes WORK/rim.bin (number of points and triangles, points, triangles; the axes of Unity) and WORK/away.txt, the
middles of the triangles that have to leave the sheet. An editor script made Venus_Volcano_Rim.asset and Venus_Volcano_Ground.asset from them."""
import sys
import numpy as np
REACH = .56     # Metres. So far a head can lean before the rim folds over
HORIZON = 700.  # Metres. What is further away is painted on the sky
CELL = 4        # Pixels of the distances for one square of the rim
def make(near,cell=CELL):
    H,W=near.shape; near=np.where(near<1/HORIZON,0,near).astype(np.float32); slope=2*np.pi/W/REACH
        # A strip right beside the edge goes along just as it is, with the soft edge of the paint in it
    strip=near.copy()
    for _ in range(3):
        for axis in (1,0): strip=np.maximum(strip,np.maximum(np.roll(strip,1,axis),np.roll(strip,-1,axis)))
    strip[:8]=0  # Rolling brought the ground under the feet to the top
    grown=np.where(near>0,near,strip); keep=(near>0)|(strip>0)
    # Every pixel of sky: the largest (edge - way * slope). Sideways a pixel is narrower higher up; here the edges lie within 40 degrees, and cos counts
    side=np.cos((.5-(np.arange(H)+.5)/H)*np.pi)[:,None]
    for _ in range(90):
        before=grown
        a=np.maximum(np.roll(grown,1,1),np.roll(grown,-1,1))-slope*side
        up=np.vstack([grown[1:],grown[-1:]]); dn=np.vstack([grown[:1],grown[:-1]]); b=np.maximum(up,dn)-slope
        d=np.maximum(np.maximum(np.roll(up,1,1),np.roll(up,-1,1)),np.maximum(np.roll(dn,1,1),np.roll(dn,-1,1)))-slope*np.sqrt(1+side**2)
        g=np.maximum(np.maximum(a,b),d); grown=np.where(keep,grown,np.maximum(grown,g))
        if np.array_equal(grown,before): break
    grown=np.maximum(grown,0)
    r=np.arange(0,H-cell,cell); c=np.arange(0,W,cell); sky=near<=0
    # A square belongs to it when it has any sky, and anything near it
    s=np.add.reduceat(np.add.reduceat(np.pad(sky,((0,1),(0,1)),mode='wrap')[:H],np.arange(0,H,cell),0),np.arange(0,W,cell),1)[:len(r)]>0
    corner=lambda dr,dc: grown[np.minimum(r+dr*cell,H-1)][:,(c+dc*cell)%W]
    q=np.stack([corner(0,0),corner(0,1),corner(1,1),corner(1,0)],-1); use=s&(q.max(-1)>1/HORIZON)
    # Where the edge stands before other ground, the net is cut open too: there the paint of both hangs in between
    torn=~s&(q.max(-1)>.03)&(q.max(-1)-q.min(-1)>.02)&(q.min(-1)<.05)&(q.max(-1)>2.2*q.min(-1))
    beside=use.copy()
    for _ in range(14): beside|=np.roll(beside,1,0)|np.roll(beside,-1,0)|np.roll(beside,1,1)|np.roll(beside,-1,1)
    torn&=beside
    R,C=np.nonzero(use); R2,C2=np.nonzero(torn); R,C=np.r_[R,R2],np.r_[C,C2]; ids=np.stack([R*10000+C,R*10000+C+1,(R+1)*10000+C+1,(R+1)*10000+C],1); ids[use.sum():]+=100_000_000
    u,inv=np.unique(ids.ravel(),return_inverse=True); inv=inv.reshape(-1,4); first=u<100_000_000; u=u%100_000_000; rr,cc=u//10000*cell,u%10000*cell
    around=(cc+.5)/W*2*np.pi-np.pi; pit=np.pi/2-(np.minimum(rr,H-1)+.5)/H*np.pi
    most=grown.copy()  # The rim goes along with the nearest thing beside it, or a small stone on the edge would pull threads out of it
    for _ in range(5):
        for axis in (1,0): a=np.maximum(np.roll(most,1,axis),np.roll(most,-1,axis))-slope*.7; a[:8]*=axis; most=np.maximum(most,a)
    # But where the edge is the slope further away, the rim stays with that, or the paint of the slope would hang in the air as a thread
    slope6=6*slope; low=np.where((near>0)&(near<.04),near,9.)
    for _ in range(90):
        for axis,by in ((1,1),(1,-1),(0,1),(0,-1)): a=np.roll(low,by,axis)+slope6; a[:8]=9; low=np.minimum(low,a)
    most=np.minimum(most,low)
    rr0=np.minimum(rr,H-1); far=np.maximum(np.where(first,most[rr0,cc%W],grown[rr0,cc%W]),1/1500.)
    v=np.stack([np.sin(around)*np.cos(pit),np.cos(around)*np.cos(pit),np.sin(pit)],-1)/far[:,None]
    t=np.vstack([inv[:,[0,1,2]],inv[:,[0,2,3]]]); return v.astype(np.float32),t.astype(np.int32),grown
def split(v,t):
    lo=t.min(1); hi=np.maximum.accumulate(t.max(1)); rev=np.minimum.accumulate(lo[::-1])[::-1]
    c=np.nonzero(rev[1:]>hi[:-1])[0]+1; return c
def bad(v,t,start,near):
    H,W=near.shape; near=np.where(near<1/HORIZON,0,near); s=t[start:]; g=[]
    for a in np.linspace(0,1,9):
        for b in np.linspace(0,1-a,max(1,round((1-a)*8)+1)): g.append((1-a-b,a,b))
    p=np.einsum('kj,njc->nkc',np.array(g),v[s]); l=np.linalg.norm(p,axis=2); yaw=np.arctan2(p[...,0],p[...,1]); pit=np.arcsin(p[...,2]/l)
    c=((yaw/(2*np.pi)+.5)*W).astype(int)%W; r=((.5-pit/np.pi)*H).astype(int).clip(0,H-1); n=near[r,c]
    sky=near<=0; by=sky.copy()
    for _ in range(40): by[1:]|=by[:-1].copy(); by[:-1]|=by[1:].copy(); by|=np.roll(by,1,1)|np.roll(by,-1,1)
    y=np.degrees(yaw); e=np.degrees(pit); here=(l<300)&(((y>99)&(y<120)&(e<-15.5))|((y>-125)&(y<-100)&(e<-17)))
    out=((n<=0)&here).mean(1); hid=((n>1.7/l)&by[r,c]&here).mean(1)
    return start+np.nonzero((out>.0)|(hid>.04))[0],out,hid
if __name__=='__main__':
    work=sys.argv[1]+'/'; near=np.load(work+'Volcano_distance.npz')['near'].astype(np.float32); shape=np.load(work+'Volcano_shapes.npz'); v,t=shape['GroundLow_v'],shape['GroundLow_t']
    p,k,_=make(near); np.array([len(p),len(k)],np.int32).tofile(work+'rim.bin')
    with open(work+'rim.bin','ab') as f: p[:,[0,2,1]].tofile(f); k.tofile(f)
    away=bad(v,t,int(split(v,t)[-1]),near)[0]; np.savetxt(work+'away.txt',v[t[away]].mean(1)[:,[0,2,1]],fmt='%.4f'); print(len(k),'triangles in the rim,',len(away),'out of the sheet')
