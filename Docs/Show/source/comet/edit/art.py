import sys, math, numpy as np
from wide_kit import *
from venus_parts import puffs, ground, cube
A='art/'
def rays(name, lo, hi, seed, cx=889, cy=620, n=22, vig=True):
    p=Print(seed); p.ink(None, hi, lo, np.clip(.15+np.hypot(X-cx,(Y-cy)*1.2)/1500,0,1))
    m=Mask()
    for k in range(n):
        a=2*math.pi*k/n; b=a+math.pi/n; m.shape([(cx,cy),(cx+2400*math.cos(a),cy+2400*math.sin(a)),(cx+2400*math.cos(b),cy+2400*math.sin(b))])
    p.ink(m, hi, lo, np.clip(.62+np.hypot(X-cx,(Y-cy)*1.2)/2400,0,1), cover=.55)
    p.save(A+name+'.png')
def teal():
    rays('rays_teal','0d3539','2b6a6e',61)
def orange():
    rays('rays_orange','d2602c','f6a24a',62,cx=520,cy=560)
def green_bg():
    p=Print(43); top,floor=250,800
    p.ink(None,"2b6a6e","0f3338",down(0,330))
    p.ink(Mask().circle(190,30,190),"f6c679","ec9a45",.3,cover=.75); p.ink(Mask().circle(190,30,140),"fff3d2","f8c873",.2)
    p.ink(Mask().shape([(-20,top),(1800,top),(1800,900),(-20,900)]),"f8cf7c","d2602c",np.clip((Y-top)/640+.06*np.sin(Y/24),0,1))
    puffs(p,top+8,5,("fff0cc","eab66a"),74); puffs(p,top+62,9,("fbdc9c","e59f52"),62,cover=.85)
    ground(p,floor,6,count=30); p.save(A+'green_bg.png')
def hot():
    p=Print(44); top=250
    p.ink(None,"2b6a6e","0f3338",down(0,330))
    p.ink(Mask().circle(190,30,190),"f6c679","ec9a45",.3,cover=.75); p.ink(Mask().circle(190,30,140),"fff3d2","f8c873",.2)
    p.ink(Mask().shape([(-20,top),(1800,top),(1800,900),(-20,900)]),"f3a04c","b03a1c",np.clip((Y-top)/520+.06*np.sin(Y/24),0,1))
    puffs(p,top+8,5,("fbd9a0","df9448"),74); puffs(p,top+62,9,("f4bc72","d07a38"),62,cover=.85)
    ground(p,800,6,inks=("c04a24","5a160c"),count=30); p.save(A+'green_hot.png')
def kitchen():
    p=Print(53)
    p.ink(None,"e9a660","c9743c",np.clip(.1+Y/1500,0,1))
    ox=389
    p.ink(Mask().shape([(205+ox,30),(795+ox,30),(795+ox,510),(205+ox,510)]),"f8ecd0","c79a68",.35)
    glass=Mask().shape([(235+ox,60),(765+ox,60),(765+ox,480),(235+ox,480)])
    p.ink(glass,"f3a45c","12454a",np.clip(1.05-(Y-60)/400,0,1))
    p.ink(Mask().shape(curve([(200+ox,440),(340+ox,400),(480+ox,430),(640+ox,385),(800+ox,425)])+[(800+ox,520),(200+ox,520)]).within(glass),"2b5a50","0d2622",.6)
    vx,vy=620+ox,215
    p.ink(Mask().circle(vx,vy,60).within(glass),"f6c679","f6c679",0,cover=np.clip(1-np.hypot(X-vx,Y-vy)/60,0,1)[...,None]*.7)
    p.flat(Mask().circle(vx,vy,13).line([(vx-34,vy),(vx+34,vy)],4).line([(vx,vy-34),(vx,vy+34)],4),"fffaf0")
    p.ink(Mask().line([(500+ox,60),(500+ox,480)],14).line([(235+ox,290),(765+ox,290)],14),"f8ecd0","c79a68",.35)
    p.ink(Mask().shape([(-20,640),(1800,640),(1800,1020),(-20,1020)]),"9c5a34","4a2416",down(600,1000)+.1*np.sin(Y/9+np.sin(X/90)*1.5))
    p.save(A+'kitchen.png')
def sprites():
    p=Print(71,True); cube(p,500,600,110); p.save(A+'cube.png')
    p=Print(72,True); p.ink(Mask().circle(600,560,330,96),"4a2416","2c140c",.6,cover=.6); p.ink(Mask().circle(600,530,322,96),"fbf3e0","c9b48e",np.clip(.2+(X-300)/900,0,1)); p.ink(Mask().circle(600,526,230,62),"efe2c4","c9b48e",.4); p.save(A+'plate.png')
def sock():
    # A sock lying down, open end left. Two parts: the dark inside, and the front with the cuff, so that the cube can slide in between
    s=1.35; ox,oy=-150,-250
    q=lambda pts:[(a*s+ox,b*s+oy) for a,b in pts]
    box=(int(1.08*(515*s+ox)),int(1.08*(600*s+oy)),int(1.08*(990*s+ox)),int(1.08*(925*s+oy)))
    p=Print(73,True); p.ink(Mask().circle(740*s+ox,880*s+oy,240*s,40*s),"2c140c","2c140c",.6,cover=.5); p.ink(Mask().circle(560*s+ox,794*s+oy,34*s,86*s),"4a1610","2c0f0a",.6); p.save(A+'sock_back.png',box)
    p=Print(73,True)
    body=Mask().shape(curve(q([(560,716),(700,700),(800,706),(868,660),(920,640),(968,672),(972,760),(930,850),(850,888),(700,884),(560,872)]))+q([(560,872)]))
    body.cut(Mask().circle(560*s+ox,794*s+oy,30*s,80*s))
    p.ink(body,"d9573a","7a2418",np.clip((Y-(660*s+oy))/(260*s)+.13*np.sin(X/6.5),0,1))
    for a,b in((628,662),(690,724)): p.ink(Mask().shape(q([(a,600),(b,600),(b,900),(a,900)])).within(body),"fbe0a6","d8a860",.4)
    p.ink(Mask().circle(958*s+ox,670*s+oy,60*s).within(body),"f6c679","c8702f",.4)
    p.ink(Mask().shape(curve(q([(560,706),(600,702),(612,794),(600,884),(560,880),(588,794)]),True)),"f0835c","a13c22",.5+.4*np.sin(Y/6))
    p.save(A+'sock_front.png',box)
globals()[sys.argv[1]]()
