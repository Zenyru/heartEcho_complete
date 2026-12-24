"""comp2.py <plates> <out.mp4|png> <f0> <f1> [height]    version 2: kinetic titles, beat punches, glitch, streaks, grade"""
import sys,os,re
sys.argv_=sys.argv
from comp import *
import numpy as np
src=open(S+'film/shots2.py').read(); V2=[(a,int(b),int(c)) for a,b,c in re.findall(r"\('([a-e]\d\d)',.*?,(\d+),(\d+),[\d.]+\)",src)]
TK={int(k):v for k,v in json.load(open(S+'track2.json')).items()}
# text, start frame, end frame, x, y, size, weight, style
CAP=[];SM=[];SUB=[]
def punch(o,tx,k,f,a,b,al):                               # huge word that slams in on the beat
    u=(f-a)/30; s=1+.34*math.exp(-u*17); size=190 if len(tx)<11 else 168; a_=min(1,.35+u*12)*(1 if f<b-1 else .5); fz=F(600,int(size*s)); w=fz.getlength(tx); x=(W-w)/2 if al=='c' else 110; y=(H-size*1.25*s)/2 if al=='c' else 760-(size*(s-1))*.6
    o.text((x,y),tx,600,int(size*s),a_,(255,255,255))
def overlay2(f):
    o=L(); t=f/30
    for i,(tx,a,b,al) in enumerate(CAP):
        if a<=f<b: punch(o,tx,i,f,a,b,al)
    for tx,a,b,al,y,sz,w,c in SM:
        if a<=f<b: u=(f-a)/30; al_=ss(u/.22)*(1-ss((f-b+6)/6)) if b not in (1566,) else ss(u/.3); o.text({'l':(120,y),'m':(W/2,y),'r':(W-120,y)}[al],tx,w,sz,al_,c,anchor=al,dy=34*math.exp(-u*9))
    for tx,a,b,c in SUB:
        if a<=f<b: u=(f-a)/30; al_=ss(u/.25)*(1-ss((f-b+6)/6)); o.text((126,214),tx,400,38,al_,(220,224,234)); o.line([(120,78),(120+230*ss(u/.35),78)],c,al_,3)
    if 44.6<=t<47.7: o.text((90,70),'Demo session',500,28,win(t,44.6,47.7,.5,.3)*.85,(214,220,236))
    if t>=55:
        e=1-ss((t-59.2)/.6); o.text((124,560),'Hear your heart. Find your calm.',300,46,ss((t-55.5)/.6)*e,(196,226,245),dy=16*math.exp(-max(0,t-55.5)*6)); o.text((124,730),'Seniru   Kavinash   Nethsara   Ayami   Sanuthi',400,31,ss((t-56.0)/.6)*e,(226,230,240)); o.text((124,962),'3D concept of our prototype. Not a medical device.',300,27,ss((t-56.4)/.6)*e,(178,186,202))
    if 528<=f<624:                                       # the stop: one lonely heartbeat line
        hd=(f-528)/58*(W+200); pts=[(x,760+ecg(x/760+.12)*120) for x in range(int(max(0,hd-1300)),int(min(W,hd)),4)]
        if len(pts)>2: o.line(pts,(255,84,76),.95*(1-ss((f-617)/6)),5); o.dot((min(hd,W-1),760+ecg(hd/760+.12)*120),9,(255,255,255),1)
    if 528<=f<624:                                       # each letter lights up as the heartbeat passes under it
        q='What if something noticed?'; fz=F(300,92); x=(W-fz.getlength(q))/2; hd=(f-528)/58*(W+200)
        for c in q: w=fz.getlength(c); g=ss((hd-x)/160)*(1-ss((f-617)/6)); o.text((x,520),c,300,92,g,tuple(int(255-(255-v)*math.exp(-max(0,hd-x)/260)) for v in (255,96,84))); x+=w
    return o
def zoom(im,z,dx=0,dy=0):
    if abs(z-1)<.002 and not dx and not dy: return im
    w,h=W/z,H/z; x,y=(W-w)/2+dx,(H-h)/2+dy; x=min(max(0,x),W-w); y=min(max(0,y),H-h); return np.stack([np.asarray(Image.fromarray(im[...,c]).resize((W,H),Image.BICUBIC,box=(x,y,x+w,y+h))) for c in range(3)],2)
BLACK=np.zeros((H,W,3),np.float32)
def frame2(d,f):
    t=f/30; act=[s for s in V2 if s[1]<=f<s[2]]
    if not act: im=BLACK.copy()
    else:
        im=plate(d,act[0][0],f).copy()
        if len(act)==2: k=ss((f-act[1][1]+1)/(act[0][2]-act[1][1]+1)); im=im*(1-k)+plate(d,act[1][0],f)*k
    act1=f<528; drop=624<=f<1200; ph=(f%12)/12; cut=min([f-s[1] for s in act] or [99])
    rng=np.random.default_rng(f)
    if act and act1: im=zoom(im,1.012+.020*math.exp(-ph*6)*min(1,f/300),*(rng.normal(0,1.6*min(1,f/400),2)))
    elif act and drop: b=((f-624)%24)/24; im=zoom(im,1.0+.028*math.exp(-b*7)+.09*math.exp(-cut*.9))
    if act and act1:
        s=min(1,f/480); red=np.asarray((1+.20*s,1-.05*s,1-.10*s),np.float32); im=im*red*(1.06+.16*math.exp(-ph*7)*s)
        if cut<2 or (f>=504 and f%12<2):                  # digital tearing on the cuts
            for _ in range(7): y0=int(rng.integers(0,H-90)); hh=int(rng.integers(12,90)); sh=int(rng.normal(0,70)); im[y0:y0+hh]=np.roll(im[y0:y0+hh],sh,1)
    if drop and act: im=im*(1+.55*math.exp(-cut*.8))+ .05*math.exp(-cut*.8)
    for h,g,dc,c in ((20.8,1.3,4.5,(1,.9,.85)),(26.0,.7,6,(1,.7,.6)),(27.72,.6,6,(.8,.88,1)),(39.2,.8,6,(.85,.9,1)),(40.0,1.1,3,(1,.45,.9)),(53.4,1.3,2.8,(.5,.85,1))):
        if 0<=t-h<1.6: im=im+np.asarray(c,np.float32)*g*math.exp(-(t-h)*dc*2)*(.18+im)
    if t>41: k=ss((t-41)/7)*(1 if t<53.4 else 0); im=im*(1+np.asarray((.07,.02,-.05),np.float32)*k)
    o=overlay2(f); hi=np.clip(im-.58,0,None); im=im+blur(hi,14)*.34+blur(hi,60)*.30
    st=np.clip(im-.92,0,None).max(2)[::8,::8]; st=gaussian_filter(st,(.5,34)); im=im+np.asarray(Image.fromarray(st.astype(np.float32)).resize((W,H),Image.BILINEAR))[...,None]*np.asarray((.35,.5,1.),np.float32)*.55      # anamorphic streaks
    if o.used:
        a=np.asarray(o.im,np.float32)/255; tx=a[...,:3]*a[...,3:]; al=a[...,3:]; sh=blur(np.repeat(al,3,2),30); im=im*(1-.62*np.clip(sh*1.8,0,1))*(1-al)
        if act1: g=int(2+9*math.exp(-ph*8)); tx=np.stack([np.roll(tx[...,0],-g,1),tx[...,1],np.roll(tx[...,2],g,1)],2)
        im=im+tx+blur(tx,18)*.32
    q=int(2+(3*math.exp(-ph*7) if act1 and act else 0)); z=im.copy(); z[:,q:,0]=im[:,:-q,0]; z[:,:-q,2]=im[:,q:,2]; im=(im+z)/2; im=im*VIG
    im=np.where(im>.8,.8+.2*np.tanh((im-.8)/.2),im); lum=im.mean(2,keepdims=True); im=lum+(im-lum)*1.10; im=im+np.asarray((.005,.006,.013),np.float32)*(1-np.clip(lum*3,0,1))
    im=im+rng.normal(0,1,(H,W,1)).astype(np.float32)*(.016 if act1 else .011)*(1-.5*np.clip(lum,0,1)); im*=ss((f+3)/8)*(1-ss((t-59.35)/.62)); return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    d,out,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); h=int(sys.argv[5]) if len(sys.argv)>5 else 1080
    if out.endswith('.png'): Image.fromarray(frame2(d,a)).save(out); sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf',f'scale=-2:{h}','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
    for f in range(a,b): p.stdin.write(frame2(d,f).tobytes())
    p.stdin.close(); sys.exit(p.wait())
