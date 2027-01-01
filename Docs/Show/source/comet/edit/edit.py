"""edit.py nl|en SECTION   draws one section to out/LANG_SECTION.mp4 (no sound)
   edit.py nl|en still SECTION T FILE   one frame, to look at
Times are in seconds. Drawn things are in units: the picture is 1777.8 wide and 1000 high."""
import sys, math, json, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter
S='/private/tmp/claude-502/s/858970565733/scratchpad/'; P='/Users/merijn.kersten/SolAR-2/'
L=sys.argv[1]; NL=L=='nl'; W,H,FPS=1920,1080,30; U=H/1000
def tr(a,b): return a if NL else b
INK,CREAM,RED,YEL,TEAL,CORAL='#14282a','#f8ecd0','#9c2418','#f6c679','#12454a','#f08a5d'
clip=lambda x,a=0.,b=1.: max(a,min(b,x))
def ease(t,a,d): x=clip((t-a)/d); return x*x*(3-2*x)
def pop(t,a,d=.35):
    x=clip((t-a)/d); return 0 if x<=0 else 1+2.2*(x-1)**3+1.2*(x-1)**2
twos=lambda t: math.floor(t*15+1e-6)/15          # Drawn things move 15 times a second, like hand-made animation
@functools.lru_cache(None)
def font(size,name='R'):
    return ImageFont.truetype(P+'Assets/Art/Fonts/'+{'R':'Righteous/Righteous-Regular','B':'Poppins/Poppins-Bold','M':'Poppins/Poppins-Medium'}[name]+'.ttf',round(size*U))
@functools.lru_cache(None)
def art(path,h=None,w=None):
    im=Image.open(path if path[0]=='/' else S+'edit/art/'+path+'.png')
    if h: im=im.resize((round(im.width*h*U/im.height),round(h*U)),Image.LANCZOS)
    if w: im=im.resize((round(w*U),round(im.height*w*U/im.width)),Image.LANCZOS)
    return im
@functools.lru_cache(None)
def crumbs(seed=5):
    """Ink that did not take everywhere: 255 is ink, 0 is paper."""
    r=np.random.default_rng(seed); n=Image.fromarray((r.random((H//2,W//2))*255).astype(np.uint8)).resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.1))
    a=np.asarray(n).astype(float); b=np.asarray(Image.fromarray((r.random((40,70))*255).astype(np.uint8)).resize((W,H),Image.BICUBIC)).astype(float)
    return Image.fromarray(np.clip((a-60+(b-128)*.35)*9,0,255).astype(np.uint8))
def put(fr,im,x,y,s=1.,turn=0.,alpha=1.,shadow=0):
    """The middle of `im` at x, y."""
    if s<=.01 or alpha<=.01: return
    im=im.convert('RGBA')
    if abs(s-1)>.003: im=im.resize((max(1,round(im.width*s)),max(1,round(im.height*s))),Image.BICUBIC)
    if abs(turn)>.05: im=im.rotate(turn,Image.BICUBIC,expand=True)
    a=im.getchannel('A')
    if alpha<1: a=a.point(lambda v:int(v*alpha))
    px,py=round(x*U-im.width/2),round(y*U-im.height/2)
    if shadow:
        d=round(shadow*U); fr.paste((10,20,22),(px+d,py+d),a.point(lambda v:int(v*.38)))
    fr.paste(im,(px,py),a)
@functools.lru_cache(None)
def words(text,size,colour,name='R',align='left',gap=1.08):
    lines=text.split('\n'); f=font(size,name); wide=max(f.getlength(l) for l in lines); step=size*U*gap
    im=Image.new('RGBA',(int(wide)+12,int(step*len(lines)+size*U*.35)),colour+'00'); d=ImageDraw.Draw(im)
    for i,l in enumerate(lines): d.text((6+{'left':0,'mid':(wide-f.getlength(l))/2}[align],i*step),l,font=f,fill=colour)
    return im.crop(im.getbbox())
@functools.lru_cache(None)
def paper(w,h,seed=1,colour='#fbf0d6'):
    """A strip of paper with edges that are not quite straight."""
    r=random.Random(seed); w,h=round(w*U),round(h*U); m=5; im=Image.new('L',(w*2+20,h*2+20)); o=[]
    for a,b in(((0,0),(w,0)),((w,0),(w,h)),((w,h),(0,h)),((0,h),(0,0))):
        n=max(2,round(math.dist(a,b)/60))
        for k in range(n): o.append((10+2*(a[0]+(b[0]-a[0])*k/n)+r.uniform(-m,m),10+2*(a[1]+(b[1]-a[1])*k/n)+r.uniform(-m,m)))
    ImageDraw.Draw(im).polygon(o,fill=255); im=im.resize((w+10,h+10),Image.LANCZOS); c=Image.new('RGB',im.size,colour)
    grain=crumbs(9).crop((0,0,*im.size)) if w+10<=W and h+10<=H else None
    if grain: c.paste(Image.new('RGB',im.size,'#efdcb4'),(0,0),ImageChops.invert(grain).point(lambda v:v//2))
    c=c.convert('RGBA'); c.putalpha(im); return c
@functools.lru_cache(None)
def label(text,size=46,name='B',colour=INK,seed=1,pad=26):
    t=words(text,size,colour,name); p=paper(t.width/U+2*pad,t.height/U+pad*1.25,seed).copy(); p.alpha_composite(t,((p.width-t.width)//2,(p.height-t.height)//2)); return p
@functools.lru_cache(None)
def stamp(big,small,size=150,colour=RED,backing=False):
    a=words(big,size,colour); b=words(small,size*.3,colour,'B') if small else None
    w=max(a.width,b.width if b else 0)+int(90*U); h=a.height+(b.height+int(30*U) if b else 0)+int(84*U)
    im=Image.new('RGBA',(w,h),colour+'00'); d=ImageDraw.Draw(im)
    d.rounded_rectangle((8,8,w-9,h-9),24*U,outline=colour,width=round(12*U)); d.rounded_rectangle((8+20*U,8+20*U,w-9-20*U,h-9-20*U),14*U,outline=colour,width=round(4*U))
    im.alpha_composite(a,((w-a.width)//2,int(42*U)))
    if b: im.alpha_composite(b,((w-b.width)//2,int(42*U)+a.height+int(30*U)))
    im.putalpha(ImageChops.multiply(im.getchannel('A'),crumbs().crop((100,100,100+w,100+h))))
    if backing:
        p=paper((w+24)/U,(h+24)/U,4).copy(); p.alpha_composite(im,((p.width-w)//2,(p.height-h)//2)); return p
    return im
def slam(fr,im,x,y,t,at,turn):
    if t<at: return 0
    k=clip((t-at)/.13); put(fr,im,x,y,2.3-1.3*k**.6,turn,min(1,.35+k)); return math.exp(-(t-at-.12)*9) if t>at+.12 else 0
def shake(fr,a,t):
    if a<.03: return fr
    dx,dy=round(13*a*math.sin(t*95)),round(11*a*math.cos(t*80)); return ImageChops.offset(fr,dx,dy) if False else fr.transform(fr.size,Image.AFFINE,(1-.012*a,0,dx+11*a,0,1-.012*a,dy+6*a),Image.BICUBIC)
def ink(fr,colour,draw,box):
    """Smooth flat ink: draw(d, u) draws at twice the size, inside `box` (units)."""
    x0,y0,x1,y1=[int(v*U) for v in box]; m=Image.new('L',((x1-x0)*2,(y1-y0)*2)); d=ImageDraw.Draw(m)
    q=lambda pts:[((x*U-x0)*2,(y*U-y0)*2) for x,y in pts]; draw(d,q); fr.paste(colour,(x0,y0),m.resize((x1-x0,y1-y0),Image.BOX))
def line(d,q,pts,w):
    p=q(pts); r=w*U; d.line(p,fill=255,width=round(2*r),joint='curve')
    for x,y in(p[0],p[-1]): d.ellipse((x-r,y-r,x+r,y+r),fill=255)
def arrow(d,q,pts,w,head=2.4):
    if len(pts)<2: return
    line(d,q,pts,w); (ax,ay),(bx,by)=pts[-2],pts[-1]; n=math.hypot(bx-ax,by-ay) or 1; ux,uy=(bx-ax)/n,(by-ay)/n; k=w*head
    d.polygon(q([(bx+ux*k*1.3,by+uy*k*1.3),(bx-uy*k-ux*k*.4,by+ux*k-uy*k*.4),(bx+uy*k-ux*k*.4,by-ux*k-uy*k*.4)]),fill=255)
def third(fr,t,at,end,name,what):
    """The name at the bottom left."""
    k=ease(t,at,.35)-ease(t,end,.3)
    if k<=0: return
    a,b=words(name,84,CREAM),words(what,38,INK,'B'); w=max(a.width/U+90,b.width/U+80); x=70-(1-k)*(w+120)
    p=paper(b.width/U+70,72,3); put(fr,p,x+p.width/U/2+24,898,shadow=5); put(fr,b,x+24+p.width/U/2,898)
    s=paper(a.width/U+80,112,2,CORAL); put(fr,s,x+s.width/U/2,812,shadow=5); put(fr,a,x+s.width/U/2,812)

# ---------- times of the drawings, from the words in the recordings ----------
GREEN=dict(cut=[(0,14.34),(20.18,23.11)],sun=.4,ground=.95,back=3.4,stuck=5.5,air=7.2,co2=8.6,hold=10.9,name=13.0,much=15.3) if NL else \
      dict(cut=[(0,2.76),(3.55,6.2),(6.4,8.1),(8.75,14.1),(14.7,16.9),(24.4,27.18)],sun=.0,ground=1.2,back=3.5,stuck=6.2,air=8.0,co2=9.5,hold=11.9,name=14.4,much=17.1)
SOCK=dict(cut=[(0,12.2)],two=.15,same=1.2,plate=2.9,on=3.6,sock=4.7,into=6.2,side=7.4,ask=8.7,guess=10.6,end=12.2) if NL else \
     dict(cut=[(0,12.92)],two=.25,same=1.45,plate=2.8,on=3.4,sock=4.3,into=6.0,side=7.2,ask=8.8,guess=11.1,end=12.92)
length=lambda c: sum(b-a for a,b in c['cut'])
GREEN_LEN=length(GREEN)+1.1; COUNT=5.; SOCK_LEN=length(SOCK)+COUNT+2.6

# ---------- sections ----------
class Film:
    def __init__(s,name): s.path=f'{S}stage/{L}/{name}.mp4'; s.len=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',s.path])); s.pipe=None; s.at=-1; s.last=None
    def frame(s,t):
        i=min(int(t*FPS+.5),int(s.len*FPS)-1)
        if s.pipe is None or i<s.at: s.at=i-1; s.pipe=subprocess.Popen(['ffmpeg','-loglevel','error','-ss',str(max(0,i/FPS-.001)),'-i',s.path,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,bufsize=W*H*3)
        while s.at<i:
            b=s.pipe.stdout.read(W*H*3); s.at+=1
            if len(b)==W*H*3: s.last=Image.frombytes('RGB',(W,H),b)
        return s.last.copy()
film=functools.lru_cache(None)(Film)
said=lambda clip,name: next(x for x in map(json.loads,open(f'{S}stage/{L}/{clip}.jsonl')) if name in x['clip'])
def s1(t): return film('s1').frame(t)
POST=['1-earth','2-mars','3-venus','4-mercury','5-jupiter','6-saturn','7-uranus','8-neptune']
@functools.lru_cache(None)
def poster(i,w=250): return art(f'{P}Docs/Shop/posters/{L}/{POST[i]}.jpg',w=w)
SLAM=2.75
def title(t):
    fr=art('rays_teal').convert('RGB').copy()
    for k,i in enumerate((0,7,1,6,3,4,5,2)):     # Venus is last, on top, in the middle
        at=.12+k*.2; e=pop(t,at,.3)
        if t<at: continue
        slot=(0,1,2,4.5,3.35,5.65,6.7,7.7); x=(150,1628,365,1412,570,1208,1000,785)[k]; y=(330,325,285,290,322,318,290,300)[k]; turn=(-7,6,4,-5,-3,4,-4,3)[k]
        put(fr,poster(i,270 if i!=2 else 300),x,y+(1-clip((t-at)/.18))*-420,1.25-.25*clip((t-at)/.18),turn,shadow=9)
    a=words(tr('DE POSTER HEEFT HET','THE POSTER IS'),118,CREAM); k=ease(t,1.75,.35); put(fr,a,tr(730,760),640+(1-k)*60,1,0,k)
    a2=0
    b=stamp(tr('MIS!','WRONG!'),None,tr(215,175),RED,True); a2=slam(fr,b,tr(760,800),845,t,SLAM,-5)
    w=art(P+'Docs/Shop/pictures/wubbo-oops.png',560); k=pop(t,SLAM+.12,.35); put(fr,w,1535,1340-k*545,1,0)
    if t>3.5: put(fr,label(tr('Een reis met Wubbo','A trip with Wubbo'),40,'B',seed=7),tr(255,215),tr(900,910),pop(t,3.5),3,shadow=5)
    return shake(fr,a2,t)
def s2(t): return film('s2').frame(t)
CLOUD=(240,205,130)
def s3(t):
    f=film('s3'); fr=f.frame(t); k=ease(t,f.len-.4,.36); return Image.blend(fr,Image.new('RGB',(W,H),CLOUD),k) if k else fr
def thermo(fr,x,y0,y1,value,marks,k=1.,top=500):
    """A thermometer. marks: (value, words, from when 0-1, red)."""
    if k<=0: return
    x+=(1-k)*500; at=lambda v:y1-(y1-y0)*v/top; box=(x-70,y0-60,x+70,y1+130)
    p=paper(150,y1-y0+230,6); put(fr,p,x,(y0+y1)/2+38,shadow=7)
    ink(fr,INK,lambda d,q:(line(d,q,[(x,y0),(x,y1+40)],50),d.ellipse(sum(map(list,q([(x-52,y1+8),(x+52,y1+112)])),[]),fill=255)),box)
    ink(fr,CREAM,lambda d,q:line(d,q,[(x,y0),(x,y1+40)],36),box)
    ink(fr,'#c8361f',lambda d,q:(line(d,q,[(x,at(value)),(x,y1+40)],36),d.ellipse(sum(map(list,q([(x-42,y1+18),(x+42,y1+102)])),[]),fill=255)),box)
    for v,w,a,red in marks:
        if a<=0: continue
        lab=label(w,44,'B',RED if red else INK,seed=int(v)%7+1); wide=lab.width/U
        ink(fr,INK,lambda d,q:line(d,q,[(x-92,at(v)),(x-24,at(v))],8),(x-110,at(v)-12,x,at(v)+12)); put(fr,lab,x-88-wide/2,at(v),a,0,shadow=4)
MELT=dict(lead=(.0,1.9),hot=(3.5,4.9)) if NL else dict(lead=(.0,1.8),hot=(3.5,4.8))
def s4(t):
    fr=film('s4').frame(t); k=1-ease(t,0,.6)
    if not NL and 3.6<t<7.3:     # The tip of Venera's arm came into the picture: plain sky from just beside it goes over it
        m=Image.new('L',(40,120)); ImageDraw.Draw(m).rectangle((8,10,40,110),fill=255); fr.paste(fr.crop((1824,118,1864,238)),(1880,118),m.filter(ImageFilter.GaussianBlur(4)))
    if k: fr=Image.blend(fr,Image.new('RGB',(W,H),CLOUD),k)
    third(fr,t,.55,4.6,'VENUS',tr('De tweede planeet van de zon','The second planet from the Sun'))
    a=said('s4','Melted')['t']; e=film('s4').len
    if t>a-.4:
        q=t-a; v=15+312*ease(q,.3,1.6)+137*ease(q,3.6,1.2)
        thermo(fr,1610,150,760,v,[(327,tr('Lood smelt: 327 °C','Lead melts: 327 °C'),pop(q,MELT['lead'][1]-.35),0),(464,tr('Venus: 464 °C','Venus: 464 °C'),pop(q,MELT['hot'][1]-.35),1)],ease(t,a-.4,.45))
    return fr
def s5(t):
    fr=film('s5').frame(t); a=said('s5','Privet')['t']; third(fr,t,a+.5,a+7.0,'VENERA 13',tr('Landde hier op 1 maart 1982','Landed here on 1 March 1982')); return fr
CO2=[(560,395),(790,470),(1010,370),(590,640),(745,700),(1180,560),(1230,400),(470,520),(1090,690)]
def molecule(fr,x,y,s,turn):
    c,n=math.cos(turn),math.sin(turn); at=lambda a:(x+a*c*s,y+a*n*s); b=(x-90,y-90,x+90,y+90)
    ball=lambda r,*pts:lambda d,q:[d.ellipse(sum(map(list,q([(px-r*s,py-r*s),(px+r*s,py+r*s)])),[]),fill=255) for px,py in pts]
    ink(fr,INK,lambda d,q:line(d,q,[at(-44),at(44)],9*s),b); ink(fr,INK,ball(29,at(-46),at(46)),b); ink(fr,'#e9593a',ball(24,at(-46),at(46)),b); ink(fr,INK,ball(25,(x,y)),b); ink(fr,'#38474a',ball(20,(x,y)),b)
def green(t):
    t=twos(t); g=GREEN; hot=ease(t,g['hold']-.3,2.)*.55+.45*ease(t,g['much'],1.2); fr=art('green_bg').convert('RGB')
    fr=Image.blend(fr,art('green_hot').convert('RGB'),hot) if hot else fr.copy()
    floor=774
    def light(d,q):
        for i,(x,y) in enumerate(((150,205),(262,185),(372,150))):
            k=ease(t,g['sun']+i*.12,.8)
            if k>.02:
                yy=y+(floor-y)*k; arrow(d,q,[(x,y),(x+(yy-y)*.3,yy)],15)
    ink(fr,'#fff6da',light,(100,120,640,820))
    for i,(x,y) in enumerate(CO2):
        k=pop(t,g['co2']+i*.1); w=1 if t<g['hold'] else 1.6
        if k>0: molecule(fr,x+7*w*math.sin(t*2.3+i*2),y+9*w*math.cos(t*1.9+i),.92*k,.5*math.sin(i*2.4)+.12*w*math.sin(t*3+i))
    def warm(d,q):
        for i,(x,high,turn) in enumerate(((640,430,42),(860,384,42),(1080,424,42))):
            k=ease(t,g['back']+i*.18,1.5)*.62+.38*ease(t,g['stuck']+i*.12,1.1)
            way=[(x+15*math.sin(u*24-t*5)*min(1,u*6)*min(1,(1-u)*5),floor-4-(floor-4-high)*u) for u in np.linspace(0,1,60)]
            over=[(x+turn-turn*math.cos(a),high-turn*.75*math.sin(a)) for a in np.linspace(.35,math.pi*.98,22)]
            back=[(x+2*turn+2+8*math.sin(j*.5-t*5)*min(1,j/5),high+j*9) for j in range(1,int(12+16*ease(t,g['hold'],1.2)))]
            pts=way+over+back; n=int(len(way)*k/.62) if k<.62 else len(way)+int((len(over)+len(back))*(k-.62)/.38)
            if n>2: arrow(d,q,pts[:n],15)
    ink(fr,RED,warm,(590,300,1260,810))
    put(fr,label(tr('Zonlicht','Sunlight'),50),250,500,pop(t,g['sun']+.35),shadow=4)
    put(fr,label(tr('Warmte','Warmth'),50,seed=3),866,700,pop(t,g['back']+.6),shadow=4)
    put(fr,label(tr('Koolstofdioxide (CO₂)','Carbon dioxide (CO₂)').replace('₂','2'),42,seed=4),790,262,pop(t,g['co2']+.2),shadow=4)
    k=pop(t,g['name']); a=words(tr('HET BROEIKASEFFECT','THE GREENHOUSE EFFECT'),tr(92,80),CREAM); put(fr,a,tr(905,935),120,k)
    v=15+185*ease(t,g['hold']-.3,2.2)+264*ease(t,g['much'],1.3)
    thermo(fr,1590,215,745,v,[(15,tr('Aarde: 15 °C','Earth: 15 °C'),pop(t,1.),0),(464,'Venus: 464 °C',pop(t,g['much']+1.),1)])
    return fr
def sock(t):
    real=t; t=twos(t); c=SOCK; fr=art('kitchen').convert('RGB').copy(); table=835
    cube=art('cube'); plate=art('plate')
    fall=lambda at:(1-clip((t-at)/.22)**2)*-900 if t<at+.22 else -26*abs(math.sin((t-at-.22)*13))*math.exp(-(t-at-.22)*8)
    px=395-(1-ease(t,c['plate'],.5))*900
    if t>c['plate']: put(fr,plate,px,table+30)
    up=ease(t,c['on'],.4); hop=-110*math.sin(math.pi*clip((t-c['on'])/.4)); x1=620-225*up; y1=table-60-up*4+hop
    if t>=c['two']: put(fr,cube,x1,y1+fall(c['two']))
    sx=ease(t,c['sock'],.55); inn=ease(t,c['into'],.6); near=70*ease(t,c['side'],.4)
    sk=1195-near+(1-sx)*1100-inn*0; wob=6*math.sin(t*22)*(1 if c['into']<t<c['into']+.6 else 0)
    back,front=art('sock_back'),art('sock_front'); cx=1010-near*0+0
    tx=sk-back.width/U/2+48; x2=1000*(1-inn)+tx*inn-(0); y2=table-60+(8*inn)
    if t>c['sock']: put(fr,back,sk+wob,table-25)
    if t>=c['two']+.25: put(fr,cube,x2-(250 if False else 0),y2+fall(c['two']+.25))
    if t>c['sock']: put(fr,front,sk+wob,table-25)
    if c['same']-.05<t<c['plate']: put(fr,words('=',190,INK),810,table-70,pop(t,c['same']))
    for i,x in enumerate((395,1125)):
        k=pop(t,c['ask']+i*.35)
        if k: put(fr,label('?',120,'R',RED,seed=i+2,pad=34),x,590+10*math.sin(t*5+i*2),k,7*math.sin(t*4+i),shadow=6)
    g=c['end']-.15
    if t>c['guess']: put(fr,words(tr('RAAD!','GUESS!'),130,TEAL),tr(275,275),120,pop(t,c['guess']))
    if t>g:
        k=pop(t,g); left=COUNT-(real-g-.2); x,y=1560,250
        if left>0:
            p=paper(260,260,8); put(fr,p,x,y,k,shadow=6)
            if k>.9:
                f=clip(left/COUNT); r=100; ink(fr,CORAL,lambda d,q:d.pieslice(sum(map(list,q([(x-r,y-r),(x+r,y+r)])),[]),-90,-90+360*f,fill=255),(x-120,y-120,x+120,y+120)); put(fr,words(str(min(5,math.ceil(left))),150,INK),x,y,1+.18*(left%1)**4)
            put(fr,label(tr('Zet de film stil en overleg','Pause the film and talk about it'),38,seed=5),tr(1430,1390),430,k,shadow=4)
        else: put(fr,label(tr('Het antwoord?\nProbeer het thuis!'.replace('\n',' '),'The answer? Try it at home!'),44,seed=5),1370,440,pop(t,g+.2+COUNT),0,shadow=5)
    return fr
def s8(t): return film('s8').frame(t)
ST=1.15
def s9(t):
    fr=film('s9').frame(t); a=slam(fr,stamp(tr('NIET WAAR!','NOT TRUE!'),tr('464 °C, en geen jungle','464 °C, and no jungle'),128,RED,True),800,440,t,ST,11); return shake(fr,a,t)
def end(t):
    fr=art('rays_orange').convert('RGB').copy(); k=clip(t/.2); put(fr,poster(3,560),470,500-(1-k)*500,1.12-.12*k,-3,shadow=12)
    put(fr,words(tr('VOLGENDE KEER','NEXT TIME'),62,INK),1240,150,pop(t,.35)); put(fr,words(tr('MERCURIUS','MERCURY'),130,CREAM),1240,262,pop(t,.55))
    put(fr,label(tr('Zon, zon en nog meer zon. Klopt dat?','Sun, sun and even more sun. Is that right?'),tr(38,34),'B',seed=4),1240,385,pop(t,1.1),shadow=5)
    w=art(P+'Docs/Shop/pictures/wubbo-think.png',470); put(fr,w,1530,1240-ease(t,1.3,.4)*465)
    put(fr,words(tr('Testaflevering, gefilmd in Unity','Test episode, filmed in Unity'),28,CREAM,'M'),1130,950,1,0,ease(t,1.6,.4)); return fr
def roll(a,b,k,down):
    """The drawing hangs in front of the scene like Wubbo's rolled-up screen. k 0-1 is how far it is out."""
    if k<=0: return a
    h=round((H+30)*k); fr=a.copy()
    if h>0: fr.paste(b.crop((0,0,W,min(h,H))),(0,0))
    y=h/U
    if y<1030:
        fr.paste((10,20,22),(0,round(h)),Image.new('L',(W,round(40*U)),60)) ; ink(fr,'#6b3a20',lambda d,q:d.rectangle(sum(map(list,q([(-10,y-22),(1800,y+22)])),[]),fill=255),(0,max(0,y-24),1778,min(1000,y+24))) if 24<y<975 else None
        if 24<y<975: ink(fr,'#b06f3f',lambda d,q:d.rectangle(sum(map(list,q([(-10,y-16),(1800,y-2)])),[]),fill=255),(0,y-24,1778,y+24))
    return fr
def green_in(t):
    f=green(t)
    if t<.55: f=roll(film('s5').frame(film('s5').len-.05),f,ease(t,0,.5),1)
    return f
def sock_in(t):
    f=sock(t)
    if t<.4:
        k=ease(t,0,.35); o=green(GREEN_LEN); n=Image.new('RGB',(W,H)); d=round(W*k); n.paste(o,(-d,0)); n.paste(f,(W-d,0)); f=n
    return f
def s8_in(t):
    f=s8(t)
    if t<.45: f=roll(f,sock(SOCK_LEN),1-ease(t,0,.4),0)
    return f
LEN={'s1':lambda:film('s1').len,'title':lambda:5.2,'s2':lambda:film('s2').len,'s3':lambda:film('s3').len,'s4':lambda:film('s4').len,'s5':lambda:film('s5').len,'green':lambda:GREEN_LEN,'sock':lambda:SOCK_LEN,'s8':lambda:film('s8').len,'s9':lambda:film('s9').len,'end':lambda:9.}
DRAW={'s1':s1,'title':title,'s2':s2,'s3':s3,'s4':s4,'s5':s5,'green':green_in,'sock':sock_in,'s8':s8_in,'s9':s9,'end':end}
ORDER=list(LEN); frames=lambda n: round(LEN[n]()*FPS)
if __name__=='__main__':
    if sys.argv[2]=='still':
        for a in sys.argv[3:]: n,t=a.split('@'); DRAW[n](float(t)).resize((960,540)).save(f'{S}edit/out/still_{L}_{n}_{float(t):05.2f}.png')
    else:
        n=sys.argv[2]; p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','15','-preset','veryfast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',f'{S}edit/out/{L}_{n}.mp4'],stdin=subprocess.PIPE)
        for i in range(frames(n)): p.stdin.write(DRAW[n](i/FPS).tobytes())
        p.stdin.close(); p.wait(); print(n,frames(n),'frames')
