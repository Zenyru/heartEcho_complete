# every screen, sheet of paper and label seen inside the 3D world
import math,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S='/tmp/claude-0/s/523143759794/scratchpad'; D=S+'/assets/font/'; T=S+'/tex/'
def F(n,s): return ImageFont.truetype(D+n+'.ttf',s)
def glow(im,r=14,k=.7):
    from PIL import ImageChops
    return ImageChops.add(im,Image.eval(im.filter(ImageFilter.GaussianBlur(r)),lambda v:int(v*k)))
def paper(p,title,lines,seed,ink=(28,42,120)):
    random.seed(seed); w,h=1000,1414; im=Image.new('RGB',(w,h),(240,236,226)); d=ImageDraw.Draw(im)
    for y in range(190,h,52): d.line((0,y,w,y),fill=(178,196,220),width=2)
    d.line((120,0,120,h),fill=(226,140,140),width=3); d.text((150,70),title,font=F('caveat600',100),fill=(150,30,30))
    y=190
    for i in range(23):
        t=lines[i%len(lines)]; d.text((150+random.randint(-6,24),y-6+random.randint(-3,3)),t,font=F('caveat400',56),fill=ink)
        if random.random()<.2: L=d.textlength(t,font=F('caveat400',56)); d.line((150,y+30,150+L,y+26),fill=(200,30,30),width=6)
        y+=52
    d.ellipse((560,600,930,790),outline=(210,30,30),width=8); im.save(T+p)
def note(p,l1,l2):
    paper('tmp.png','Stats',['P(A|B) = P(B|A)P(A) / P(B)','E[X] = sum x p(x)','var = E[X^2] - E[X]^2','past paper 2024 Q3','matrix rank?? ask sir'],3); im=Image.open(T+'tmp.png'); d=ImageDraw.Draw(im); f=F('caveat600',285 if l2 else 430); d.text((490,480 if l2 else 600),l1,font=f,fill=(206,16,20),anchor='mm',stroke_width=7,stroke_fill=(206,16,20))
    if l2: d.text((480,745),l2,font=f,fill=(206,16,20),anchor='mm',stroke_width=7,stroke_fill=(206,16,20)); d.line((170,930,840,900),fill=(206,16,20),width=16)
    im.save(T+p)
def note_write():
    paper('tmp.png','Stats',['P(A|B) = P(B|A)P(A) / P(B)','E[X] = sum x p(x)','var = E[X^2] - E[X]^2','past paper 2024 Q3','matrix rank?? ask sir'],3); im=Image.open(T+'tmp.png').convert('RGB'); d=ImageDraw.Draw(im); d.rectangle((0,352,1000,923),fill=(240,236,226)); [d.line((0,y,1000,y),fill=(205,216,230),width=2) for y in range(190,1414,52) if 352<y<923]; d.line((120,340,120,915),fill=(226,140,140),width=3)
    f=F('caveat600',250); lay=[]
    for tx,y in (('MORE',500),('NOTES',735)): m=Image.new('L',im.size,0); ImageDraw.Draw(m).text((540,y),tx,font=f,fill=255,anchor='mm',stroke_width=7,stroke_fill=255); lay.append((m,m.getbbox()))
    red=Image.new('RGB',im.size,(206,16,20))
    for i in range(31):
        o=im.copy()
        for j,(m,bb) in enumerate(lay):
            u=min(1,max(0,(i-j*14)/13)); x=int(bb[0]+(bb[2]-bb[0])*u); w=Image.new('L',im.size,0)
            if u>0: w.paste(m.crop((0,0,x,1414)),(0,0)); o.paste(red,(0,0),w)
        if i>=28: ImageDraw.Draw(o).line((230,890,230+620*(i-27)/3,872),fill=(206,16,20),width=15)
        o.save(T+f'nm_{i:02d}.png')
def letter(ch):
    im=Image.new('RGB',(700,990),(252,206,62)); d=ImageDraw.Draw(im); [d.line((0,y,700,y),fill=(226,176,44),width=2) for y in range(60,990,48)]; d.text((350,495),ch,font=F('outfit600',820),fill=(176,8,14),anchor='mm'); im.save(T+f'let_{ch}.png')
def hello(p):
    im=Image.new('RGB',(720,428)); d=ImageDraw.Draw(im); d.text((360,205),'hello.',font=F('outfit500',210),fill=(205,238,255),anchor='mm'); glow(im,8,.5).save(T+p)
def laptop(p,a='EXAM IN',b='05:13'):
    w,h=1600,1000; im=Image.new('RGB',(w,h),(13,16,26)); d=ImageDraw.Draw(im); random.seed(4)
    d.rectangle((0,0,w,54),fill=(24,28,42)); d.rectangle((0,54,300,h),fill=(18,22,34))
    for i in range(3): d.ellipse((22+i*32,18,40+i*32,36),fill=[(255,95,87),(254,188,46),(40,200,64)][i])
    for i in range(14): d.rounded_rectangle((30,90+i*56,30+random.randint(110,230),108+i*56),6,fill=(66,76,104))
    d.text((350,90),'Data Structures  /  Final revision',font=F('outfit500',46),fill=(235,240,255))
    C=[(255,120,150),(120,190,255),(170,140,255),(130,230,190),(200,206,224)]
    for i in range(18):
        x=360+random.choice((0,40,80))
        for k in range(random.randint(2,5)):
            L=random.randint(50,190); d.rounded_rectangle((x,190+i*38,x+L,206+i*38),7,fill=random.choice(C)); x+=L+16
    d.rounded_rectangle((1090,700,1560,950),24,fill=(66,20,34)); d.text((1125,722),a,font=F('outfit500',52 if a!='EXAM IN' else 36),fill=(255,150,160)); d.text((1120,772),b,font=F('outfit500',140),fill=(255,225,228)); im.save(T+p)
def phone_alert(p):
    w,h=720,1560; im=Image.new('RGB',(w,h)); d=ImageDraw.Draw(im)
    for y in range(h): d.line((0,y,w,y),fill=(int(20+18*y/h),int(14+8*y/h),int(44+40*y/h)))
    f=F('outfit300',190); d.text((w/2,270),'2:47',font=f,fill='white',anchor='mm'); d.text((w/2,410),'Thursday',font=F('outfit400',46),fill=(210,210,230),anchor='mm')
    for i,(a,b) in enumerate((('Exam today','8:00 AM  Main hall'),('Assignment 3','Due in 4 hours'),('Study group','14 unread messages'),('Reminder','Sleep. You need it.'))):
        y=560+i*205; d.rounded_rectangle((36,y,w-36,y+180),40,fill=(58,50,86)); d.rounded_rectangle((66,y+44,158,y+136),24,fill=[(255,80,100),(255,160,60),(90,150,255),(150,110,255)][i])
        d.text((190,y+36),a,font=F('outfit600',46),fill='white'); d.text((190,y+98),b,font=F('outfit400',38),fill=(214,208,232))
    im.save(T+p)
def phone_score(p,score,k):
    """k 0..1 reveals the before/after rows"""
    w,h=720,1560; im=Image.new('RGB',(w,h),(5,5,14)); d=ImageDraw.Draw(im)
    g=Image.new('RGB',(w,h)); gd=ImageDraw.Draw(g); gd.ellipse((110,300,610,800),fill=(24,70,96)); im=Image.blend(im,g.filter(ImageFilter.GaussianBlur(120)),.8); d=ImageDraw.Draw(im)
    d.text((w/2,130),'HEARTECHO',font=F('outfit300',46),fill=(235,235,250),anchor='mm'); d.text((w/2,235),'CALM SCORE',font=F('outfit500',42),fill=(150,200,230),anchor='mm')
    box=(110,310,610,810); d.arc(box,0,360,fill=(34,42,62),width=22)
    n=int(360*score/100)
    for a in range(n):
        f=a/360; c=(int(154*(1-f)+60*f),int(107*(1-f)+215*f),255); d.arc(box,a-90,a-88,fill=c,width=22)
    d.text((w/2,545),str(score),font=F('outfit300',230),fill='white',anchor='mm'); d.text((w/2,700),'/ 100',font=F('outfit400',42),fill=(150,160,185),anchor='mm')
    d.text((w/2,885),'Deeply calm' if score>=80 else 'Calmer than when you started',font=F('outfit400',46),fill=(120,235,190),anchor='mm')
    for i,(n1,a,b) in enumerate((('Heart rate','112','98 BPM'),('Sweat','Start','Lower'))):
        if k*2>i:
            y=980+i*190; d.rounded_rectangle((44,y,w-44,y+165),36,fill=(20,24,40),outline=(52,60,88),width=2)
            d.text((80,y+30),n1,font=F('outfit400',36),fill=(150,160,190)); d.text((80,y+82),a,font=F('outfit500',54),fill=(255,120,140)); d.line((235,y+116,300,y+116),fill=(120,130,160),width=4); d.polygon([(300,y+104),(300,y+128),(320,y+116)],fill=(120,130,160)); d.text((350,y+82),b,font=F('outfit500',54),fill=(100,220,255))
    d.text((w/2,1455),'Demo session',font=F('outfit400',38),fill=(140,146,170),anchor='mm'); glow(im,10,.35).save(T+p)
def band(p,bpm,on=1.,phase=0.,hot=1.):
    w,h=720,428; im=Image.new('RGB',(w,h),(0,0,0)); d=ImageDraw.Draw(im)
    if on>0:
        d.text((56,20),str(bpm),font=F('outfit500',220),fill=(205,238,255)); tw=d.textlength(str(bpm),font=F('outfit500',220)); d.text((76+tw,170),'BPM',font=F('outfit400',66),fill=(130,170,195)); pts=[]
        for x in range(50,w-50,3):
            t=((x-50)/210-phase)%1; pts.append((x,362-math.exp(-((t-.3)/.022)**2)*70+math.exp(-((t-.36)/.025)**2)*24-math.exp(-((t-.6)/.05)**2)*14))
        c=tuple(int(a*hot+b*(1-hot)) for a,b in zip((255,110,84),(80,215,255))); d.line(pts,fill=c,width=8,joint='curve'); im=glow(im,8,.5); im=Image.eval(im,lambda v:int(v*on))
    im.save(T+p)
def city(p,seed):
    random.seed(seed); w,h=256,512; im=Image.new('RGB',(w,h),(2,3,7)); d=ImageDraw.Draw(im)
    for y in range(6,h-6,13):
        lit=random.random()<.75
        for x in range(6,w-6,14):
            if lit and random.random()<.42: c=random.choice([(255,190,110),(255,214,150),(180,210,255),(255,160,80),(255,230,190)]); k=random.uniform(.35,1); d.rectangle((x,y,x+8,y+6),fill=tuple(int(v*k) for v in c))
    im.save(T+p)
if __name__=='__main__':
    L1=['T(n) = 2T(n/2) + O(n)','O(n log n)  merge sort ??','insert(root, key)','balance factor = hL - hR','if (node == NULL) return','rotate left, then right','proof by induction...','revise ch. 7, 8, 9, 11']; L2=['P(A|B) = P(B|A)P(A) / P(B)','E[X] = sum x p(x)','var = E[X^2] - E[X]^2','f\'(x) = lim h->0 ...','integral e^x dx = e^x + c','matrix rank?? ask sir','past paper 2024 Q3','past paper 2025 Q1']
    paper('p1.png','DS final!!',L1,1); paper('p2.png','Stats - weak areas',L2,2); laptop('laptop.png'); laptop('lap_less.png','LESS TIME'); laptop('lap_cant.png','STOP?',"CAN'T"); note('note_more.png','MORE','NOTES'); note('note_slow.png','SLOW',None); [letter(c) for c in 'PILESU']; hello('hello.png'); note_write(); phone_alert('alert.png'); phone_score('score99.png',99,1); band('band112.png',112); band('band98.png',98,hot=.2)
    for i in range(4): city(f'city{i}.png',i)
    ims=[Image.open(T+f).convert('RGB').resize((int(500*Image.open(T+f).width/Image.open(T+f).height),500)) for f in ('p1.png','p2.png','laptop.png','alert.png','score99.png','band112.png')]
    o=Image.new('RGB',(sum(i.width for i in ims),500)); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width
    o.save(S+'/out/art.png')
