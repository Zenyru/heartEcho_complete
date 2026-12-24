import numpy as np, subprocess
from scipy.signal import butter,sosfilt,fftconvolve
exec(open('/tmp/claude-0/s/523143759794/scratchpad/film/audio.py').read().split('# --- the project')[0]); fx[:]=0; wet[:]=0
exec('def beat'+open(S+'/film/audio.py').read().split('def beat')[1].split("n=int(16*R)")[0])
B=.4; dr=np.zeros((N+R*4,2)); syn=np.zeros((N+R*4,2)); sc=np.ones(N+R*4)                          # drums, synths, sidechain
def add(bus,x,t,g=1,pan=0):
    x=np.stack([x*min(1,1-pan),x*min(1,1+pan)],1) if x.ndim==1 else x; i=int(round(t*R)); n=min(len(x),len(bus)-i)
    if n>0 and i>=0: bus[i:i+n]+=x[:n]*g
hz=lambda m:440*2**((m-69)/12)
def kick(): t=T(.34); return np.tanh(1.9*np.sin(2*np.pi*(47*t+150*(1-np.exp(-t*42))/42))*np.exp(-t*9))+.35*rng.standard_normal(len(t))*np.exp(-t*420)
def clap(): t=T(.26); x=flt(rng.standard_normal((len(t),2)),'band',(900,5200)); e=sum(np.exp(-np.clip(t-d,0,9)*95)*(t>=d) for d in (0,.011,.022))*.5+np.exp(-t*21)*.55; return x*e[:,None]
def hat(o=0): t=T(.22 if o else .05); return flt(rng.standard_normal(len(t)),'high',8200)*np.exp(-t*(17 if o else 95))
def saw(f,t,det=(0,)): return sum(((f*2**(c/1200)*t+p)%1)*2-1 for c,p in zip(det,rng.random(len(det))))/len(det)
def lpsweep(x,f0,f1,q=1.0):                                                                     # moving low-pass filter in short overlapping blocks
    o=np.zeros_like(x); h=1024; w=np.hanning(2*h); n=len(x)
    for i in range(-h,n,h):
        a,b=max(0,i),min(n,i+2*h)
        if b-a<16: continue
        c=f0*(f1/f0)**(max(0,i)/n); s0=max(0,a-2048); y=sosfilt(butter(4,min(c,18000),'low',fs=R,output='sos'),x[s0:b]); o[a:b]+=y[a-s0:]*w[a-i:b-i]
    return o
def pluck(m,d=.19,c=3200,g=1): t=T(d); return g*lpsweep(saw(hz(m),t,(-7,6))*np.exp(-t*13),c,c*.18)
def bass(m,d,c0=1500,c1=260): t=T(d); x=.6*saw(hz(m),t,(-9,8))+.7*np.sin(2*np.pi*hz(m)*t); return np.tanh(2.1*lpsweep(x,c0,c1))*np.clip(t/.004,0,1)*np.clip((d-t)/.02,0,1)
def chord(ms,d,c0,c1): t=T(d); return np.stack([lpsweep(sum(saw(hz(m),t,(-13,-5,4,12)) for m in ms)/len(ms),c0,c1) for _ in (0,1)],1)*(np.clip(t/.005,0,1)*np.clip((d-t)/.05,0,1))[:,None]
def K(t,g=1): add(dr,kick(),t,.62*g); i=int(t*R); n=int(.30*R); sc[i:i+n]=np.minimum(sc[i:i+n],.22+.78*np.linspace(0,1,n)**1.3)
# ---------- pressure 0-12.8 s: ticking pulse that opens up and doubles
AR=[59,59,71,59,66,59,71,74, 59,59,71,59,69,59,66,62]
for s in range(int(12.8/.1)):
    t=s*.1; k=t/12.8; add(syn,pluck(AR[s%16]-(0 if t<9.6 else 0),.2,700+5200*k**1.4,.30+.15*k),t,1,.35*(-1)**s)
    if t>=9.6 and s%2==0: add(syn,pluck(AR[(s//2)%16]+12,.16,5200,.20),t,1,-.3)
roots=[35,35,31,33]
for b in range(8):
    t0=b*1.6; r_=roots[b%4]
    for q in range(4):
        t=t0+q*B
        if b>=1: K(t,.8+.2*(b>2))
        if b>=2 and q in (1,3): add(dr,clap(),t,.20)
        if b>=1: add(dr,hat(1),t+.2,.12,.2)
    for s in range(16): add(dr,hat(),t0+s*.1,.07+.04*(s%4==2),-.25)
    for s in range(8): add(syn,bass(r_+(12 if s in (3,6) else 0),.185,500+180*b,170),t0+s*.2,.0 if b<1 else .27)
    if b>=3: add(syn,chord([r_+24,r_+31,r_+34 if r_==35 else r_+35],.32,2600+500*b,700),t0,.16); add(syn,chord([r_+24,r_+31,r_+36],.22,2600+500*b,600),t0+1.0,.12)
for i in range(32): add(dr,clap(),11.2+1.6*(i/32),.03+.17*(i/32)**1.5)                             # snare build
t=T(3.4); add(syn,np.stack([np.sin(2*np.pi*np.cumsum(180*(2200/180)**(t/3.4)*(1+.002*c))/R) for c in (-1,1)],1)*((t/3.4)**2.2)[:,None],9.4,.10); put(whoosh(3.2),9.5,.9); put(whoosh(1.2),4.8,.4)
for h in (0,.0,3.2,4.8,6.0,9.2): put(boom(1.5,42),h,.22,rev=.4)
for t0 in (.0,8.4): x=T(.36); put(np.sign(np.sin(2*np.pi*158*x))*.45*env(len(x),.01,.03),t0+.05,.12,.2,.15)
for i in range(20): put(click(1700+rng.random()*900),1.2+i*.041+rng.random()*.012,.11,rng.random()*.6-.3,.15); put(click(1700+rng.random()*900),7.6+i*.04,.09,.1,.15)
for i in range(12): put(whoosh(.35,False),6.05+i*.11,.16)                                          # paper storm
# ---------- the stop 12.8-14.4 s: only a heart
put(boom(3.2,30),12.8,.75,rev=1.0); put(beat(),13.05,1.0,rev=.7); put(beat(),13.62,1.15,rev=.7); put(whoosh(.75),13.68,1.0); put(swell(.8,(61.7,123.5,246.9,370)),13.6,.35)
# ---------- the drop 14.4-35.2 s
put(boom(4,31),14.4,1.1,rev=.6)
PR=[(35,(59,66,69,74)),(31,(59,62,67,74)),(38,(62,66,69,73)),(33,(57,64,69,73))]
for b in range(13):
    t0=14.4+b*1.6; r_,ch=PR[(b//1)%4]; br_=b in (8,)                                           # one lighter bar inside the parts section
    for q,g in ((0,1),(1.5,.8),(2.5,.9)) if not br_ else ((0,1),): K(t0+q*B,g*1.12)
    if b>=5 and not br_: K(t0+3.25*B,.7)
    add(dr,clap(),t0+2*B-.0,.34); 
    for s in range(16):
        if not br_: add(dr,hat(),t0+s*.1,.10 if s%2 else .06,(-.3,.3)[s%2])
    for s in (3,7,11,15): add(dr,hat(1),t0+s*.1,.08)
    if b%4==3: [add(dr,clap(),t0+1.2+i*.05,.05+.02*i) for i in range(8)]
    for a,d,o in ((0,.55,0),(.6,.28,0),(1.0,.18,12),(1.2,.36,0)): add(syn,bass(r_,d,2600,230) if not o else bass(r_+12,d,3200,420),t0+a,.44)
    add(syn,chord(ch,.42,7000,900),t0,.25); add(syn,chord(ch,.2,6000,900),t0+.6,.17); add(syn,chord([c+12 for c in ch[1:]],.3,8000,1200),t0+1.2,.13)
    if b>=1:
        for s,m in enumerate((74,78,81,78,86,81,78,73,74,78,81,85,86,81,78,74)): add(syn,pluck(m,.2,5200,.15),t0+s*.1,1,.55*(-1)**s); add(syn,pluck(m,.2,2600,.07),t0+s*.1+.3,1,-.55*(-1)**s)
for f0 in (480,516,552,600,660,720,780,828,876,924,972,1008): put(whoosh(.42),f0/30-.36,.34); put(click(900),f0/30,.10)
put(whoosh(.8),20,.8); put(boom(1.6,50),20.8,.6); put(click(700),20.8,.5,0,.6); put(click(1500),20.84,.35,0,.6)                       # band snaps on
for i in range(4): put(click(1300+i*330),24.1+i*.04,.40,-.4+.27*i,.5)
for t0,f in ((26,1480),(27.6,1174.7),(29.2,1760),(30.8,1975.5)): put(bell(f,1.6),t0,.12,.1,.8); put(bell(f*1.5,1.2),t0+.1,.06,-.2,.8)
put(whoosh(1.2),33.6,.9); put(boom(2,44),34.8,.8); [put(click(800+i*300),34.8+i*.02,.45,0,.5) for i in range(3)]
# ---------- calm 35.2-60 s: the project's own tracks, unedited
put(boom(4.5,29),35.2,.8,rev=1.1); put(swell(1.4,(146.8,220,293.7,440)),33.8,.16)
for nm,src,a,b,fi,fo,g in (('anchor',18,34.6,47.6,1.0,4,1.25),('flow',10,43,55,3,4,1.3),('float',2,51.4,60,1.6,2.2,1.55)):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(src),'-t',str(b-a),'-i',M+nm+'.mp3','-f','f32le','-ac','2','-ar',str(R),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float); x=x/np.sqrt((x**2).mean())*.085; n=len(x); t=np.arange(n)/R; e=np.sin(np.clip(t/fi,0,1)*np.pi/2)*np.sin(np.clip((n/R-t)/fo,0,1)*np.pi/2); i=int(a*R); n=min(n,N-i); mus[i:i+n]+=(x*e[:,None]*g)[:n]
for t0,i_,o_ in ((36.8,1.8,2.4),(41,2.2,3.0)):
    for d,o,up in ((i_,0,True),(o_,i_,False)):
        n=int(d*R); k=np.linspace(0,1,n); x=flt(flt(rng.standard_normal((n,2)),'band',(260,1500 if up else 900)),'low',2600); put(x*(np.sin(np.pi*(k**.8 if up else k**.6))**1.5)[:,None],t0+o,.11,rev=.7); put(sum(np.sin(2*np.pi*f*T(d)) for f in ((293.7,440,587.3) if up else (220,293.7,370)))[:n]/3*np.sin(np.pi*k)**2,t0+o,.06,rev=.9)
t=35.6
while t<48.2: b=112-14*min(1,max(0,(t-37)/8.6)); put(beat(),t,.42*(1-.6*(t-35)/13.2),rev=.25); t+=60/b
for i in range(22): x=i/21; put(click(2600+x*1500),48.68+1.9*(1-(1-x)**(1/3)),.10,.2,.4)
for i,f in enumerate((587.3,740,880,1174.7,1480)): put(bell(f,3.2),50.6+i*.07,.13,-.4+.2*i,1)
put(whoosh(1.2),51.0,.7); put(swell(1.3,(73.4,146.8,220,293.7)),50.9,.2); put(boom(4,34),52.2,1.0,rev=.8); put(whoosh(2.0,False),52.2,.30)
for i,f in enumerate((293.7,440,587.3,740,880,1174.7)): put(bell(f,4),54.0+i*.1,.12,-.5+.2*i,1.1)
put(beat(),58.2,.5,rev=.5)
t=T(3.0); ir=rng.standard_normal((len(t),2))*np.exp(-t*2.2)[:,None]; ir=flt(flt(ir,'low',5600),'high',200); ir/=np.sqrt((ir**2).sum(0)); conv=lambda x:np.stack([fftconvolve(x[:,c],ir[:,c])[:N] for c in (0,1)],1)
gate=np.ones(N); gate[int(12.8*R):int(14.4*R)]=0; gate[int(35.2*R):]=0; gate=np.convolve(gate,np.ones(240)/240,'same')[:,None]
sy=syn[:N]*sc[:N,None]*gate; sy=sy+.20*conv(sy)*np.where(np.arange(N)<int(37.5*R),1,0)[:,None]; D=dr[:N]*gate; E_=D*.85+sy*.72
F=fx[:N]+conv(wet[:N])*.55; low=np.abs(flt(F.mean(1),'low',140)); e=np.convolve(low,np.ones(R//12)/(R//12),'same'); duck=1/(1+1.6*e)[:,None]
o=(E_*.62+mus*1.15)*duck+F*.58; o[-int(1.2*R):]*=np.linspace(1,0,int(1.2*R))[:,None]; o=np.tanh(o*1.25)
r=lambda a,b,x: round(20*np.log10(np.sqrt((x[int(a*R):int(b*R)]**2).mean())+1e-9),1)
print('sec total electronic calm fx'); [print(a,r(a,b,o),r(a,b,E_*.62),r(a,b,mus),r(a,b,F*.58)) for a,b in ((0,3),(3,6),(6,9),(9,12.8),(12.8,14.4),(14.4,20),(20,26),(26,35),(36,41),(41,46),(46,52),(52,59))]
o.astype(np.float32).tofile(S+'/mix.f32'); subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(R),'-ac','2','-i',S+'/mix.f32','-af','loudnorm=I=-14:TP=-1.2:LRA=14','-ar',str(R),S+'/mix2.wav'],check=True)
