import numpy as np, subprocess, sys
from scipy.signal import butter,sosfilt,fftconvolve
S='/tmp/claude-0/s/523143759794/scratchpad'; M='/home/user/HeartEcho_complete/public/music/'; R=48000; N=R*60; rng=np.random.default_rng(7)
mus=np.zeros((N,2)); fx=np.zeros((N+R*8,2)); wet=np.zeros((N+R*8,2))
def flt(x,k,f): return sosfilt(butter(2,f,k,fs=R,output='sos'),x,axis=0)
def put(x,t,g=1,pan=0,rev=.3):
    x=np.asarray(x); x=np.stack([x*min(1,1-pan),x*min(1,1+pan)],1) if x.ndim==1 else x; i=int(t*R); n=min(len(x),len(fx)-i); fx[i:i+n]+=x[:n]*g; wet[i:i+n]+=x[:n]*g*rev
T=lambda d: np.arange(int(d*R))/R
def env(n,a,r): t=np.arange(n)/R; d=n/R; return np.clip(t/a,0,1)*np.clip((d-t)/r,0,1)
# --- the project's own tracks, unedited, crossfaded the way the app does it
for nm,src,a,b,fi,fo,g in (('ground',2,0,17,2.0,3.5,.80),('anchor',18,14.6,34,2.5,5,.95),('flow',10,29.5,49,3.5,5,1.05),('float',2,46,60,3,2.2,1.2)):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(src),'-t',str(b-a),'-i',M+nm+'.mp3','-f','f32le','-ac','2','-ar',str(R),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float); x=x/np.sqrt((x**2).mean())*.085
    n=len(x); t=np.arange(n)/R; e=np.sin(np.clip(t/fi,0,1)*np.pi/2)*np.sin(np.clip((n/R-t)/fo,0,1)*np.pi/2); i=int(a*R); n=min(n,N-i); mus[i:i+n]+=(x*e[:,None]*g)[:n]
# --- sound effects
def beat(g=1.):
    o=np.zeros(int(.6*R))
    for t0,f,a in ((0,58,1),(.17,72,.62)):
        t=T(.32); y=np.sin(2*np.pi*(f*t+26*(1-np.exp(-t*32))/32))*np.exp(-t*15)*np.clip(t/.004,0,1)*a; i=int(t0*R); o[i:i+len(y)]+=y
    return o*g
def boom(d=2.6,f=36): t=T(d); return np.sin(2*np.pi*(f*t+70*(1-np.exp(-t*9))/9))*np.exp(-t*2.0)+.22*flt(rng.standard_normal(len(t)),'low',500)*np.exp(-t*11)
def whoosh(d,up=True):
    n=int(d*R); x=rng.standard_normal((n,2)); k=np.linspace(0,1,n); k=k if up else 1-k; o=np.zeros((n,2))
    for lo,hi,c in ((150,500,.2),(500,1400,.5),(1400,3800,.75),(3800,9000,.95)): o+=flt(x,'band',(lo,hi))*np.exp(-((k-c)/.22)**2)[:,None]
    return o*np.sin(np.pi*np.linspace(0,1,n)**(1.8 if up else .5))[:,None]*.5
def bell(f,d=2.4): t=T(d); return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*k) for m,a,k in ((1,1,2),(2.0,.4,3.2),(3.01,.22,5),(5.4,.08,9)))*np.clip(t/.003,0,1)
def click(f=2400): t=T(.05); return (np.sin(2*np.pi*f*t)+.7*rng.standard_normal(len(t)))*np.exp(-t*160)
def swell(d,fs): t=T(d); return sum(np.sin(2*np.pi*f*t+np.sin(2*np.pi*.3*t+i)) for i,f in enumerate(fs))/len(fs)*(t/d)**2.4*np.clip((d-t)/.05,0,1)
n=int(16*R); city=flt(rng.standard_normal((n,2)),'low',420)*.05*env(n,1.5,3)[:,None]; put(city,0,1,rev=0)
for i in range(15): put(click(1900 if i%2 else 2300),.3+i*.52,.10,-.45,.5)                                  # clock
t=.9; k=0
while t<14.6: put(beat(),t,.16+.40*min(1,t/11),rev=.15); t+=60/112; k+=1                                    # 112 BPM heart
for t0 in (5.1,6.1): x=T(.44); put(np.sign(np.sin(2*np.pi*158*x))*.5*env(len(x),.01,.03)*(.6+.4*np.sin(2*np.pi*34*x)),t0,.09,.2,.15)   # phone buzz
for t0,g in ((.0,.5),(4.6,.65),(8.2,.8)): put(boom(),t0,g*.5,rev=.4)
put(whoosh(1.6),6.9,.5); put(bell(1174.7,1.4),9.8,.12,.1,.7); put(bell(1760,1.6),9.93,.12,.1,.7); put(boom(1.8,46),9.8,.35)
put(whoosh(2.2),12.9,1.0); put(swell(2.2,(73.4,110,146.8,220,440)),12.8,.22); put(boom(3.4),15,1.0,rev=.6); put(whoosh(1.4,False),15,.55)
for i in range(4): put(click(1300+i*350),16.6+.12*i,.35,-.4+.27*i,.6)
put(whoosh(1.9),16.5,.55); 
for t0,f in ((19.35,587.3),(22.05,740),(24.75,880),(27.35,1174.7)): put(whoosh(.9),t0-.75,.4); put(bell(f,3),t0,.17,0,.9); put(bell(f*1.5,2.4),t0+.09,.08,.3,.9); put(boom(1.3,55),t0,.28)
t=15.0
while t<29.2: put(beat(),t,.26,rev=.1); t+=60/112
put(swell(2.4,(146.8,220,293.7,440,587.3,880)),27.6,.25); put(whoosh(2.2),27.8,.8); put(boom(3.8,32),30,.9,rev=.8)
for t0 in (30,37):                                                                                       # airy wave that follows the breathing, no voice
    for d,o,up in ((3.0,0,True),(3.9,3.0,False)):
        n=int(d*R); x=flt(flt(rng.standard_normal((n,2)),'band',(260,1500 if up else 900)),'low',2600); k=np.linspace(0,1,n); put(x*(np.sin(np.pi*(k**.8 if up else k**.6))**1.5)[:,None],t0+o,.10,rev=.7); put(sum(np.sin(2*np.pi*f*T(d)) for f in ((293.7,440,587.3) if up else (220,293.7,370)))/3*np.sin(np.pi*k)**2,t0+o,.055,rev=.9)
t=30.5
while t<44: b=112-14*min(1,max(0,(t-31)/12)); put(beat(),t,.34*(1-.55*(t-30)/14),rev=.2); t+=60/b
for i in range(28): x=i/27; put(click(2600+x*1500),44.6+2.4*(1-(1-x)**(1/3)),.10,.2,.4)
for i,f in enumerate((587.3,740,880,1174.7,1480)): put(bell(f,3.2),47.05+i*.085,.13,-.4+.2*i,1)
put(whoosh(1.7),49.75,.75); put(swell(1.8,(73.4,146.8,220,293.7)),49.6,.22); put(boom(4,34),51.4,1.0,rev=.8); put(whoosh(2.4),51.9,.28)
for i,f in enumerate((293.7,440,587.3,740,880,1174.7)): put(bell(f,4),54.0+i*.11,.12,-.5+.2*i,1.1)
put(beat(),57.6,.45,rev=.5)
t=T(3.2); ir=rng.standard_normal((len(t),2))*np.exp(-t*2.1)[:,None]; ir=flt(flt(ir,'low',5200),'high',180); ir/=np.sqrt((ir**2).sum(0)); W=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in (0,1)],1); F=fx[:N]+W*.55
low=np.abs(flt(F.mean(1),'low',140)); e=np.convolve(low,np.ones(R//12)/(R//12),'same'); duck=1/(1+2.0*e)          # music breathes around the hits
o=mus*duck[:,None]*1.0+F*.62; o[-int(1.2*R):]*=np.linspace(1,0,int(1.2*R))[:,None]; o=np.tanh(o*1.15)
(o/np.abs(o).max()*.95).astype(np.float32).tofile(S+'/mix.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(R),'-ac','2','-i',S+'/mix.f32','-af','loudnorm=I=-15:TP=-1.2:LRA=14','-ar',str(R),S+'/mix.wav'],check=True)
r=lambda a,b,x: round(20*np.log10(np.sqrt((x[int(a*R):int(b*R)]**2).mean())+1e-9),1)
print('sec  music  fx'); [print(a,r(a,a+5,mus),r(a,a+5,F*.62)) for a in range(0,60,5)]
