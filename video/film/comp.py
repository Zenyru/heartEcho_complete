"""comp.py <plates dir> <out.mp4|still.png> <f0> <f1> [height]   titles, labels, bloom, grade, grain, transitions"""
import sys,os,json,math,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter
from functools import lru_cache
S='/tmp/claude-0/s/523143759794/scratchpad/'; W,H=1920,1080
SH=[('night_wide',0,4.6),('desk_macro',4.6,8.2),('wake',8.2,15),('explode',15,30),('orb_wide',30,37),('orb_close',36.4,44),('score',43.4,51.4),('hero',51.4,60)]
TR={k:{int(a):b for a,b in json.load(open(S+f'track_{k}.json')).items()} for k in ('explode','orb_close','hero')}
ss=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
@lru_cache(None)
def F(w,s,n='outfit'): return ImageFont.truetype(S+f'assets/font/{n}{w}.ttf',s)
def win(t,a,b,i=.45,o=.45): return ss((t-a)/i)*(1-ss((t-b+o)/o))
@lru_cache(6)
def plate(d,shot,f):
    for g in range(f,f-13,-1):
        p=f'{S}{d}/{shot}/{g:05d}.png'
        if os.path.exists(p): return np.asarray(Image.open(p).convert('RGB').resize((W,H),Image.LANCZOS),np.float32)/255
    raise SystemExit(f'missing plate {shot} {f}')
class L:                                                   # additive text layer with soft glow
    def __init__(s): s.im=Image.new('RGBA',(W,H),(0,0,0,0)); s.used=False
    def text(s,xy,tx,w,size,a=1,col=(255,255,255),track=0,anchor='l',dy=0):
        if a<=.003: return
        s.used=True; f=F(w,size); wd=sum(f.getlength(c)+track for c in tx)-track; x=xy[0]-(wd/2 if anchor=='m' else wd if anchor=='r' else 0); y=xy[1]+dy; t=Image.new('RGBA',(W,H),(*col,0)); d=ImageDraw.Draw(t); 
        if track==0: d.text((x,y),tx,font=f,fill=(*col,int(255*a)))
        else:
            for c in tx: d.text((x,y),c,font=f,fill=(*col,int(255*a))); x+=f.getlength(c)+track
        s.im=Image.alpha_composite(s.im,t)
    def line(s,pts,col,a,w=3):
        if a<=.003: return
        s.used=True; t=Image.new('RGBA',(W*2,H*2),(*col,0)); ImageDraw.Draw(t).line([(x*2,y*2) for x,y in pts],fill=(*col,int(255*a)),width=w*2,joint='curve'); s.im=Image.alpha_composite(s.im,t.resize((W,H),Image.LANCZOS))
    def dot(s,c,r,col,a,ring=0):
        if a<=.003: return
        s.used=True; t=Image.new('RGBA',(W,H),(*col,0)); d=ImageDraw.Draw(t); d.ellipse((c[0]-r,c[1]-r,c[0]+r,c[1]+r),fill=None if ring else (*col,int(255*a)),outline=(*col,int(255*a)),width=ring or 1); s.im=Image.alpha_composite(s.im,t)
LAB=[('pulse',19.3,21.8,'Heart rate','Optical pulse sensor',(255,92,100)),('sweat',22.0,24.5,'Sweat response','Two metal skin pads',(176,130,255)),('room',24.7,27.1,'Room temperature','Climate sensor',(90,205,255)),('brain',27.3,29.8,'Live to your phone','XIAO ESP32-C3 board',(255,176,84))]
def ecg(x): x%=1; return -math.exp(-((x-.3)/.02)**2)+.35*math.exp(-((x-.35)/.022)**2)-.18*math.exp(-((x-.58)/.05)**2)
def overlay(t):
    o=L(); up=lambda a:(1-ss((t-a)/.6))*26
    for a,b,w in ((.7,1.95,'Exams.'),(1.95,3.2,'Deadlines.'),(3.2,4.6,'Pressure.')): o.text((130,820),w,300,120,win(t,a,b,.18,.12),dy=up(a)*.6)
    o.text((130,130),'Your body feels it first.',300,76,win(t,5.0,8.1),dy=up(5.0))
    a=win(t,10.4,14.4); o.text((130,820),'HeartEcho hears it.',300,96,a,dy=up(10.4)); o.text((134,945),'A wristband that reads your heart rate and sweat',300,36,win(t,10.9,14.4),(210,214,228),dy=up(10.9))
    a=win(t,16.9,19.0); o.text((130,470),'Look inside.',300,110,a,dy=up(16.9))
    for k,a0,b0,ti,su,c in LAB:
        a=win(t,a0,b0,.3,.3)
        if a>0:
            f=min(max(int(t*30),450),899); x,y=TR['explode'][f][k]; x*=W; y*=H; ex,ey=1290,(215 if k in ('brain','room') else 420); k1=ss((t-a0)/.45); bx=x+(ex-40-x)*k1; by=y+(ey+62-y)*k1
            o.dot((x,y),9,c,a); o.dot((x,y),20+10*((t*1.4)%1),c,a*(1-(t*1.4)%1),3); o.line([(x,y),(bx,by)],c,a*.9); tt=win(t,a0+.25,b0,.35,.3); o.text((ex,ey),ti,400,68,tt,dy=up(a0+.25)*.6); o.text((ex+2,ey+88),su,300,36,tt,c,dy=up(a0+.25)*.6)
    if 30<=t<43.9:
        x=(t-30)%7; inh=x<3; a=min(win(x,.15,3) if inh else win(x,3,6.9),ss((44-t)/.5)); o.text((W/2,905),'Breathe in' if inh else 'Breathe out',300,78,a,track=5,anchor='m')
        a=win(t,37.6,44.0,.8,.5)
        if a>0:
            f=min(max(int(t*30),1092),1319); x,y=TR['orb_close'][f]; b=round(112-14*ss((t-31)/12)); o.text((x*W,y*H-62),str(b),200,104,a,anchor='m'); o.text((x*W+3,y*H+46),'BPM',400,24,a*.85,track=8,anchor='m')
        o.text((W/2,1005),'Music and breathing follow your heart rate',400,30,win(t,38.2,43.8,.7),(214,220,236),anchor='m'); o.text((110,92),'Demo session',500,30,win(t,37.6,44.0,.7),(214,220,236))
    o.text((130,215),'From pressure',300,92,win(t,47.4,51.2,.6),dy=up(47.4)); o.text((130,322),'to calm.',300,92,win(t,47.9,51.2,.6),(140,226,255),dy=up(47.9))
    if t>53:
        a=ss((t-53.7)/.9)*(1-ss((t-59.3)/.6)); tr=14+20*(1-ss((t-53.7)/1.8)); f=F(500,112); 
        o.text((130,360),'HEART',500,112,a,track=tr); wd=sum(f.getlength(c)+tr for c in 'HEART'); o.text((130+wd,360),'ECHO',200,112,a,track=tr)
        q=1-ss((t-59.3)/.6); o.text((134,520),'Hear your heart. Find your calm.',300,46,ss((t-54.8)/.8)*q,(196,226,245),dy=up(54.8)*.5)
        o.text((134,716),'Seniru   Kavinash   Nethsara   Ayami   Senuthi',400,30,ss((t-55.9)/.8)*q,(226,230,240)); o.text((134,968),'3D concept of our prototype. Not a medical device.',300,25,ss((t-56.4)/.8)*q,(170,178,194))
    if 12.9<t<15.0 or 49.9<t<51.4:                          # heartbeat line races across just before the big cuts
        a0,b0,c=(12.9,15.0,(255,104,84)) if t<20 else (49.9,51.4,(110,222,255)); k=((t-a0)/(b0-a0))**1.5; hd=k*(W+300); pts=[(x,H/2+ecg(x/640)*230) for x in range(int(max(0,hd-1500)),int(min(W,hd)),4)]
        if len(pts)>2: o.line(pts,c,.95*min(1,(t-a0)*4),5)
        if hd<W: o.dot((hd,H/2+ecg(hd/640)*230),10,(255,255,255),1)
    return o
Y,X=np.mgrid[0:H,0:W]; VIG=(1-.40*np.clip(((X/W-.5)**2*1.15+(Y/H-.5)**2*1.25)*2.0,0,1)**1.15)[...,None].astype(np.float32)
def blur(a,s):
    k=8; sm=np.asarray([np.asarray(Image.fromarray(a[...,c]).resize((W//k,H//k),Image.BOX)) for c in range(3)]).transpose(1,2,0); sm=gaussian_filter(sm,(s/k,s/k,0)); return np.stack([np.asarray(Image.fromarray(sm[...,c]).resize((W,H),Image.BILINEAR)) for c in range(3)],2)
def frame(d,f):
    t=f/30; act=[s for s in SH if round(s[1]*30)<=f<round(s[2]*30)] or [SH[-1]]
    im=plate(d,act[0][0],f)
    if len(act)==2: k=ss((t-act[1][1])/(act[0][2]-act[1][1])); im=im*(1-k)+plate(d,act[1][0],f)*k
    # exposure punches on the hits
    for h,g,dc,c in ((15,1.5,3.6,(1,.55,.5)),(30,1.3,2.8,(1,.45,.9)),(51.4,1.6,2.6,(.5,.85,1)),(9.8,.18,5,(1,.6,.5))):
        if 0<=t-h<2: im=im+np.asarray(c,np.float32)*g*math.exp(-(t-h)*dc*2)*(.25+im)
    if t<8.2: im=im*np.asarray((.93,.98,1.08),np.float32)
    elif 31<t<51.4: k=ss((t-31)/13); im=im*(1+np.asarray((.07,.02,-.05),np.float32)*k)
    o=overlay(t)
    hi=np.clip(im-.55,0,None); im=im+blur(hi,14)*.40+blur(hi,60)*.38
    if o.used:
        a=np.asarray(o.im,np.float32)/255; tx=a[...,:3]*a[...,3:]; sh=blur(np.repeat(a[...,3:],3,2),26); im=im*(1-.68*np.clip(sh*1.8,0,1))*(1-a[...,3:])+tx+blur(tx,18)*.30
    s=2.2; q=im.copy(); q[:,2:,0]=im[:,:-2,0]*.5+im[:,2:,0]*.5; q[:,:-2,2]=im[:,2:,2]*.5+im[:,:-2,2]*.5; im=q*VIG
    im=np.where(im>.8,.8+.2*np.tanh((im-.8)/.2),im); lum=im.mean(2,keepdims=True); im=lum+(im-lum)*1.08; im=im+np.asarray((.006,.006,.014),np.float32)*(1-np.clip(lum*3,0,1))
    g=np.random.default_rng(f).normal(0,1,(H,W,1)).astype(np.float32); im=im+g*.013*(1-.5*np.clip(lum,0,1)); im*=ss(t/.9)*(1-ss((t-59.35)/.62)); return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    d,out,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); h=int(sys.argv[5]) if len(sys.argv)>5 else 1080
    if out.endswith('.png'): Image.fromarray(frame(d,a)).save(out); sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf',f'scale=-2:{h}','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
    for f in range(a,b): p.stdin.write(frame(d,f).tobytes())
    p.stdin.close(); sys.exit(p.wait())
