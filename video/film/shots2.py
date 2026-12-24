"""version 2: fast cut. usage: shots2.py <res%> <samples> <outdir> <step> [shot ids...]     150 BPM, 12 frames per beat"""
import os,sys; sys.path.insert(0,'/tmp/claude-0/s/523143759794/scratchpad/film')
from shots import *; from parts import *; import shots as S1, art, json
BT=.4; MB=[]
ez=lambda x:1-(1-min(1,max(0,x)))**3                      # fast start, soft landing
def shake(t,a): return Vector((noise.noise((t*9,1,0)),noise.noise((t*9,7,3)),noise.noise((t*9,3,9))))*a
def lm(R): return R['lmat'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
def typing(t):
    for i,o in enumerate(x for x in bpy.data.objects if x.name.startswith('key')):
        h=math.sin(i*12.9898)*43758.5; ph=(h-math.floor(h))*1.7; u=(t+ph)%1.7; o.location.z=.0078-.0021*max(0,1-abs(u-.06)/.05)
def rims(): area((-1.3,.5,1.1),(0,-.35,.25),.5,16,(.42,.52,1)); area((1.3,.55,1.0),(0,-.35,.25),.4,14,(1,.45,.30))
# ---------- words that live inside the scene
FNT={}
def glowmat(col,st): 
    m=mat('word',(0,0,0,1),.4); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=st; return m
def word(tx,size,col=(1,.12,.10),st=6,w=600,ext=.02,align='CENTER',m=None):
    """solid glowing letters. size = letter size in scene units"""
    c=bpy.data.curves.new('word','FONT'); c.body=tx; c.font=bpy.data.fonts.load(A+f'font/outfit{w}.ttf',check_existing=True); c.size=size; c.extrude=size*ext; c.bevel_depth=size*.008; c.align_x=align; c.align_y='CENTER'; c.materials.append(m or glowmat(col,st)); return link(bpy.data.objects.new('word',c))
def est(o,v): o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=v
def neon(tx,x,z,size,col=(1,.025,.03),st=3.6,y=.925):
    """tube sign hanging on the window, with its own light in the room"""
    o=word(tx,size,col,st,500,.03); o.location=(x,y,z); o.rotation_euler=(math.radians(90),0,0); C.view_layer.update(); W_=o.dimensions.x; bd=box('board',(W_+size*.55,.012,o.dimensions.y+size*.55),(x,y+.022,z),mat('board','#07080B',.35),.006); l=area((x,y-.03,z),(x,0,z-.25),W_,0,col,size); return o,l
def flick(o,l,t,st=3.6,p=3.):                               # stutters on like a real neon tube
    v=0 if t<.03 else (1. if t>.30 else (.15 if int(t*42)%3==0 else .9)); est(o,st*v); l.data.energy=p*v
def pan(x,y=0):
    """slide the whole picture sideways or up, like a shift lens, to leave clean space for the words"""
    c=C.scene.camera.data; c.shift_x=-x/2; c.shift_y=-y*9/32
def facing(o,c,t,lens,nx,ny,depth):
    """place an object at a screen position of a camera, 'depth' times as far as its target"""
    c=Vector(c); d=Vector(t)-c; q=d.to_track_quat('-Z','Y'); D=d.length*depth; o.location=c+q@Vector((nx*18/lens*D,ny*10.125/lens*D,-D)); o.rotation_euler=q.to_euler(); return D
class Arc:
    """a word bent around the orb's ring; it swells with the breath"""
    def __init__(s,O,size,top=True,mid=90):
        s.O,s.size,s.top,s.mid=O,size,top,mid; s.h=link(bpy.data.objects.new('arc',None)); s.h.parent=O.root; s.m=glowmat((.6,.8,1),3); s.sets={}
        for tx in ('Breathe in','Breathe out'):
            L_=[]; 
            for ch in tx: o=word(ch,size,w=600,m=s.m); o.parent=s.h; L_.append(o)
            C.view_layer.update(); ws=[(o.dimensions.x if ch!=' ' else size*.28)+size*.13 for o,ch in zip(L_,tx)]; s.sets[tx]=(L_,ws)
    def up(s,tx,a,rad,col,cam_):
        rad=rad+s.size*.95; tot=sum(s.sets[tx][1]); x=-tot/2; s.h.rotation_euler=(Vector(cam_)-s.O.root.location).to_track_quat('Z','Y').to_euler()
        for k,(L_,ws) in s.sets.items():
            for o in L_: o.hide_render=k!=tx or a<.01
        for o,w in zip(*s.sets[tx]):
            u=(x+w/2)/rad; x+=w; g=math.radians(s.mid)-u if s.top else math.radians(s.mid)+u; o.location=(rad*math.cos(g),rad*math.sin(g),0); o.rotation_euler=(0,0,g-math.pi/2 if s.top else g+math.pi/2)
        b=s.m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(*(.55*v+.45 for v in col),1); b.inputs['Emission Strength'].default_value=4.5*a
def phase(T0):
    a0,i,e=(42.133,2.3,3.1); x=T0-a0; inh=x<i; a=min(ss(x/.3),ss((i-x)/.25)) if inh else min(ss((x-i)/.3),ss((i+e-x)/.35)); return ('Breathe in' if inh else 'Breathe out'),max(0,a)
# ---------- act 1: pressure
def phone_skim():
    desk_room(); fill(); lamp_light(5); p,m,t_=phone('alert.png',2.4); p.location=(.12,-.03,.0085); p.rotation_euler=(0,0,.28); MB.append(p)
    def up(t): p.rotation_euler.z=.28+.012*math.sin(t*190)*(1 if t%.8<.35 else 0); k=t/2.4; cam((mix(.20,.165,k),mix(-.20,-.155,k),mix(.085,.115,k)),(mix(.105,.118,k),mix(.0,.005,k),.01),40,9,(.118,.0,.012))
    return up
def keys():
    R=desk_room(); fill(); lm(R).default_value=3; area((.3,.1,.25),(0,.2,0),.2,1.2,(1,.3,.5)); area((-.25,.42,.25),(0,.22,0),.25,2.0,(.45,.6,1)); K_=[o for o in bpy.data.objects if o.name.startswith('key')]; rows=sorted(K_,key=lambda o:(round(-o.location.y,3),o.location.x)); L_=[]
    for i,ch in enumerate('EXAMS'):
        k=rows[2*14+4+i]; o=word(ch,.0135,(1,.16,.12),0,600,.01); o.parent=k; o.location=(0,0,.0017); l=bpy.data.lights.new('kl','POINT'); l.color=(1,.12,.08); l.shadow_soft_size=.006; lo=link(bpy.data.objects.new('kl',l)); lo.parent=k; lo.location=(0,0,.010); L_.append((k,o,l))
    def up(t):
        typing(t*1.2)
        for i,(k,o,l) in enumerate(L_): u=t-.15-i*.17; on=0 if u<0 else 1+1.6*math.exp(-u*9); est(o,7*on); l.energy=.010*on; k.location.z=.0078-.0024*max(0,1-abs(u-.03)/.05)
        q=t/2.4; cam((mix(-.035,-.012,q),mix(.105,.128,q),mix(.155,.125,q)),(mix(-.012,-.008,q),.288,.012),44,4,(-.010,.300,.018))
    return up
def push():
    desk_room(); fill(); lamp_light(4); rig,pose=student(); rims(); area((0,.31,.14),(0,-.4,.25),.28,3.0,(.55,.68,1)); N_=neon('DEADLINES',.05,.70,.235)
    def up(t): flick(*N_,t); pose(.86,.6*math.sin(t*16)); k=ss(t/2.4); cam((mix(.55,.30,k),mix(-2.25,-1.80,k),mix(.78,.62,k)),(.03,.15,mix(.29,.33,k)),mix(31,35,k),4,(0,-.1,.4))
    return up
def swap(ob,tex):
    for n in ob.active_material.node_tree.nodes:
        if n.type=='TEX_IMAGE': n.image=bpy.data.images.load(T+tex)
def paper_macro():
    """red marker writes the words while we watch"""
    desk_room(); pp=bpy.data.objects['paper1']; swap(pp,'nm_00.png'); pp.location.z=.0125; fill(); lamp_light(3.2); I=[bpy.data.images.load(T+f'nm_{i:02d}.png') for i in range(31)]; nd=[n for n in pp.active_material.node_tree.nodes if n.type=='TEX_IMAGE']
    def up(t):
        for n in nd: n.image=I[min(30,max(0,round((t-.15)*30)))]
        k=ss(t/2.4); cam((mix(-.315,-.290,k),mix(-.235,-.205,k),mix(.290,.262,k)),(mix(-.285,-.280,k),mix(-.045,-.040,k),0),44,8,(-.27,-.03,.004))
    return up
def slow_note(): return paper_macro('note_slow.png')
def cant(): return timer('lap_cant.png')
def timer(tx='lap_less.png'):
    R=desk_room(); swap(R['lscreen'],tx); fill(); lm(R).default_value=2.6
    def up(t): k=t/.8; cam((mix(.03,.075,k),mix(-.02,.10,k),mix(.13,.115,k)),(mix(.07,.098,k),.40,mix(.10,.085,k)),50,2.2,(.10,.40,.08))
    return up
def down(): return side('DOWN',.8)
def side(tx='NO SLEEP',t0=0):
    R=desk_room(); fill(); lamp_light(5); rig,pose=student(); rims(); area((0,.31,.14),(0,-.4,.30),.3,7,(.55,.68,1)); lm(R).default_value=3; N_=neon(tx,.0,.57,.175 if len(tx)>5 else .26)
    def up(t): flick(*N_,t-t0); typing(t*1.6); pose(1,.5*math.sin(t*15)); k=t/2.4; cam((mix(-.80,-.66,k),mix(-1.42,-1.28,k),mix(.34,.42,k)),(.02,.04,.27),38,4,(-.05,.1,.35))
    return up
def storm():
    R=desk_room(); fill(); lamp_light(2.2); rig,pose=student(); area((0,-.2,2.2),(0,0,0),1.0,5.5,(.6,.7,1)); red=area((-1.2,-.6,1.5),(0,0,0),.6,0,(1,.08,.06)); src=[o for o in bpy.data.objects if o.name.startswith('paper')]; fl=[]; random.seed(8); [setattr(o,'hide_render',True) for o in bpy.data.objects if o.type=='MESH' and any(q in o.name.lower() for q in ('mug','cup','handle','pen','coffee','stationery','sharp','eraser')) and 'paper' not in o.name.lower()]
    for i in range(22): o=src[i%len(src)].copy(); link(o); fl.append((o,random.uniform(-.75,.75),random.uniform(-.30,.45),random.uniform(0,.55),random.uniform(0,6.28),random.uniform(-2,2))); MB.append(o)
    for i,(ch,x) in enumerate(zip('PILESUP',(-.50,-.335,-.17,-.005,.16,.42,.585))): o=src[0].copy(); o.data=o.data.copy(); o.active_material=o.active_material.copy() if 0 else o.active_material; m=src[0].active_material.copy(); o.data.materials.clear(); o.data.materials.append(m); link(o); swap(o,f'let_{ch}.png'); o.scale=(.76,.76,1); fl.append((o,x,.215+.008*math.sin(i*2.4),.22+i*.07,random.uniform(0,6.28),0.)); MB.append(o)
    def up(t):
        pose(.1+.05*math.sin(t*9)); red.data.energy=22*math.exp(-((t%.4)/.13))*min(1,t)*(1-.75*ss((t-1.2)/.6)); k=ss(t/3.2)
        for i,(o,x,y,d,a,w) in enumerate(fl): u=min(1,max(0,(t-d*1.05)/.70)); z=1.45*(1-u)+.004+i*.0011+(.014 if i>=22 else 0); q=1-u; o.location=(x+.12*math.sin(5*u+a)*q,y+.10*math.cos(4*u+a)*q,z); o.rotation_euler=(1.1*math.sin(6*u+a)*q,1.0*math.cos(5*u+a)*q,(a+w*u) if i<22 else .04*math.sin(i*5)+a*q)
        cam((.04,-.06,mix(1.75,1.42,k)),(.04,.10,0),30,6,(0,.2,.01)); C.scene.camera.rotation_euler.z+=mix(-.10,.0,k)
    return up
def redroom():
    R=desk_room(); fill(); rig,pose=student(); red=area((-1.2,-.9,1.4),(0,-.2,.3),.7,0,(1,.05,.04)); r2=area((1.2,.4,1.0),(0,-.3,.3),.4,0,(1,.12,.05)); area((0,.31,.14),(0,-.4,.25),.28,3,(1,.4,.4)); H1=neon('HEART RACING',.05,.68,.20)
    def up(t):
        pose(0); [flick(*n,t-i*.12,3.2+3.5*math.exp(-((t%.4)/.12))) for i,n in enumerate((H1,))]; b=math.exp(-((t%.4)/.15)); red.data.energy=26*b+4; r2.data.energy=30*b+6; k=t/2.4; s=shake(t,.010); cam(Vector((mix(.30,.12,k),mix(-1.9,-1.50,k),mix(.62,.56,k)))+s,(.02,-.1,mix(.36,.39,k)),mix(32,33,k),4,(0,-.35,.32))
    return up
# ---------- act 2: the reveal
def pstage(e=.30,rot=1.):
    hdri(e,rot); plane('floor',-40,40,-40,40,-1.15,mat('floor','#030407',.34,coat=.0,bump=[('noise',1.6,.08,.02),('noise',30,.03,.004)])); area((-1.8,1.7,2.0),(0,0,.1),1.0,60,(1,.60,.38)); area((2.2,1.3,.9),(0,0,.1),.5,55,(.36,.42,1),2.2); area((-1.0,-2.4,1.6),(0,0,0),1.4,9,(.95,.97,1))
def band_full(num=112,wrap=True):
    root,P,M,tex=load_band(T+f'band{num}.png',straps=False); X=enrich(P,M); MB.append(root)
    if wrap: s=wrist_strap(mat('silicone','#15181D',.5,bump=[('noise',160,.12,.001)])); s.parent=root; P['strap']=s
    return root,P,X
def sweep(): return area((-1,-.4,.9),(0,0,.28),.10,0,(1,1,1),1.2)
def lid_macro():
    pstage(.05); root,P,X=band_full(); sw=sweep(); P['screen'].active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0; co=P['lid_heartbeat_line'].active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    def up(t): k=t/1.6; sw.location=(mix(-.9,1.1,ez(t/1.3)),.35,.62); sw.rotation_euler=(Vector((.1,0,.28))-sw.location).to_track_quat('-Z','Y').to_euler(); sw.data.energy=4.5; co.default_value=.2+2.2*math.exp(-((t%.8)/.2)); cam((mix(-.05,.26,k),mix(-.52,-.44,k),mix(.50,.46,k)),(mix(-.02,.13,k),mix(-.02,.0,k),.275),62,3.2,(mix(-.02,.13,k),mix(-.04,-.0,k),.277))
    return up
def screen_macro():
    pstage(.07,2.); root,P,X=band_full(); b=P['screen'].active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    def up(t): k=t/2; b.default_value=0 if t<.14 else 2.6*(1 if t>.4 else .5+.5*math.sin(t*70)); cam((mix(-.24,-.12,k),mix(-.50,-.36,k),mix(.50,.60,k)),(mix(-.10,-.096,k),.0,.268),58,3,(-.10,-.0,.268))
    return up
def edge_macro():
    pstage(.08,.4); root,P,X=band_full()
    def up(t): k=t/1.2; cam((mix(.95,.62,k),mix(-.42,-.80,k),mix(.34,.40,k)),(.17,mix(-.08,-.12,k),.16),55,2.4,(.27,-.22,.2))
    return up
def orbit():
    pstage(.07); root,P,X=band_full(); floor=bpy.data.objects['floor']; floor.location.z=.665; N_=word('Meet\nHeartEcho',.245,(1,.86,.80),1.6,500,.03,'LEFT'); facing(N_,(0,-2.0,.72),(0,0,-.02),46,-.92-.46,.16,1.35)
    def up(t): k=ez(t/2.0); est(N_,1.7*ss((t-.12)/.35)); root.rotation_euler=(math.radians(8),0,math.radians(mix(-150,-24,k))); cam((0,mix(-1.6,-2.0,k),mix(1.05,.72,k)),(0,0,-.02),46,2.,(0,-.2,.15)); pan(.46)
    return up
def snap():
    R=desk_room(); fill(); lamp_light(9); area((.25,-.5,.45),(-.02,-.06,.05),.35,1.5,(.75,.82,1)); area((-.1,.35,.35),(-.02,-.06,.05),.3,1.8,(.45,.6,1)); r=link(bpy.data.objects.new('arm',None)); r.location=(-.02,-.06,.0455); r.rotation_euler=(0,math.radians(3),math.radians(6)); h,sl,b,P,M,tex=wrist(r,T+'hello.png'); enrich(P,M); MB.append(b); [setattr(q,'visible_glossy',False) for q in bpy.data.objects if q.type=='LIGHT']; fl=area((-.02,-.06,.25),(-.02,-.06,.05),.1,0,(1,.75,.6)); em=P['screen'].active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; st=[o for o in b.children if o.name.startswith('wstrap')][0]
    def up(t):
        u=min(1,t/.8); d=u**3; b.location=(0,.0,.30*(1-d)); b.rotation_euler=(math.radians(70*(1-d)),0,math.radians(-120*(1-d))); st.hide_render=u<1; hit=max(0,t-.8); fl.data.energy=1.6*math.exp(-hit*7) if hit>0 else 0; em.default_value=0 if hit<.1 else 2.4; s=shake(t,.006*math.exp(-hit*6)) if hit>0 else Vector(); k=t/2; cam(Vector((mix(.20,.09,k),mix(-.42,-.31,k),mix(.17,.19,k)))+s,(-.01,-.055,mix(.075,.052,min(1,u))),46,3,(-.02,-.075,.07))
    return up
def wrist_orbit():
    R=desk_room(); fill(); lamp_light(9); area((.25,-.5,.45),(-.02,-.06,.05),.35,1.2,(.75,.82,1)); r=link(bpy.data.objects.new('arm',None)); r.location=(-.02,-.06,.0455); r.rotation_euler=(0,math.radians(3),math.radians(6)); h,sl,b,P,M,tex=wrist(r,T+'band112.png'); enrich(P,M); [setattr(q,'visible_glossy',False) for q in bpy.data.objects if q.type=='LIGHT']; pl=area((-.03,-.08,.15),(-.03,-.06,.07),.05,0,(1,.2,.16))
    def up(t): k=ss(t/2); a=mix(-2.35,-1.15,k); pl.data.energy=.22*math.exp(-((t%.8)/.16)); cam((-.02+.25*math.cos(a),-.06+.25*math.sin(a),mix(.12,.24,k)),(-.02,-.06,.062),50,3.2,(-.02,-.075,.07))
    return up
OFF=dict(top=(0,0,.46),mid=(0,0,.14),bot=(0,0,-.22)); EX=dict(pulse_sensor=(0,0,-.16),pulse_sensor_chip=(0,0,-.16),pad_a=(0,0,-.10),pad_b=(0,0,-.10),battery=(0,0,.10),battery_plug=(0,0,.10),xiao=(0,0,.12),xiao_metal=(0,0,.12),dht11=(0,0,.09),dht11_sensor=(0,0,.09),gsr_board=(0,0,.06),gsr_board_sockets=(0,0,.06),screw_a=(0,0,.12),screw_b=(0,0,.12))
def open_world():
    pstage(.55); bpy.data.objects['floor'].hide_render=True; area((-1.4,-2.2,1.8),(0,0,.1),1.0,34,(1,.93,.85)); area((-.8,-1.6,-1.6),(0,0,-.4),.9,22,(.85,.88,1)); root,P,X=band_full(wrap=False); base={n:o.location.copy() for n,o in P.items()}; w=[o for n,o in P.items() if n.startswith('wire_')]; root.location.z=-.05
    bd=bpy.data.materials.new('back'); bd.use_nodes=True; n=bd.node_tree.nodes; l=bd.node_tree.links; e=n.new('ShaderNodeEmission'); tc=n.new('ShaderNodeTexCoord'); g=n.new('ShaderNodeTexGradient'); g.gradient_type='SPHERICAL'; mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.18,.28,.28); l.new(tc.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],g.inputs[0]); cr=n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.001,.001,.003,1); cr.color_ramp.elements[1].color=(.020,.022,.050,1); cr.color_ramp.interpolation='EASE'; l.new(g.outputs[0],cr.inputs[0]); l.new(cr.outputs[0],e.inputs[0]); l.new(e.outputs[0],n['Material Output'].inputs[0]); w_=plane('back',-14,14,-9,9,0,bd); w_.rotation_euler.x=math.radians(90); w_.location=(0,6,0)
    for o in P.values(): MB.append(o)
    def openup(e,wires=False):
        for ln,ns in LAY.items():
            for q in ns: P[q].location=base[q]+(Vector(OFF[ln])+Vector(EX.get(q,(0,0,0))))*e
        for o in w: o.hide_render=not wires
    return root,P,X,openup
def burst():
    root,P,X,op=open_world()
    W1=word('SMALL\nBOX.',.62,(1,1,1),1.2,600,align='LEFT'); W2=word('BIG\nBRAIN.',.62,(1,.55,.22),1.6,600,align='LEFT'); [facing(w,(.50,-2.95,.95),(0,0,.15),46,-.92-.44,0,1.5) for w in (W1,W2)]
    def up(t):
        est(W1,1.3*ss((t-.2)/.15)); W1.hide_render=t>=1.2; W2.hide_render=t<1.2; est(W2,1.3+2*math.exp(-max(0,t-1.2)*8)); u=max(0,t-.12); e=1-math.exp(-u*7)*math.cos(u*9); op(e*1.0,t<.12); root.rotation_euler.z=math.radians(mix(-70,-28,ez(t/2))); k=ez(t/1.2); cam((.50,mix(-1.9,-2.95,k),mix(.75,.95,k)),(0,0,mix(.1,.15,k)),46,3,(0,-.1,.1)); pan(.44)
    return up
def part(names,c0,c1,tg,lens=60,fst=1.6,colour=(1,1,1),key=None,rot=-24,say=None,sh=(0,0)):
    def build():
        root,P,X,op=open_world(); root.rotation_euler.z=0; root.location=(0,0,0); MB.clear(); l=area(Vector(tg)+Vector((-.3,-.3,.35 if c0[2]>tg[2] else -.35)),tg,.12,0,colour); sw=area(tg,tg,.05,0,(1,1,1),.5); g=X['green'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; op(1)
        for n,o in P.items():
            if key and n not in key and n not in names: o.hide_render=True; [setattr(q,'hide_render',True) for q in o.children_recursive]
        ws=[]
        for j,(tx,nx,ny,sz) in enumerate(say or ()):
            w=word(tx,1,colour,1.5,600,.02,'LEFT'); D=facing(w,Vector(c0).lerp(Vector(c1),.86),tg,lens,nx-sh[0],ny-sh[1],1.32); w.scale=(sz*20.25/lens*D,)*3; ws.append(w)
        def up(t):
            for j,w in enumerate(ws): est(w,(1.6+2.5*math.exp(-max(0,t-.1*j)*7))*ss((t-.10*j)/.12))
            k=ss(t/2); l.data.energy=.5+2.2*math.exp(-(t%.8)*2.2); sg=1 if c0[2]>tg[2] else -1; sw.location=Vector(tg)+Vector((mix(-.5,.5,ez(t/1.2)),.15,.35*sg)); sw.rotation_euler=(Vector(tg)-sw.location).to_track_quat('-Z','Y').to_euler(); sw.data.energy=2.2; g.default_value=7*(.35+.65*math.exp(-((t%.4)/.16))); cam(Vector(c0).lerp(Vector(c1),.72+.28*k),tg,lens,fst*2.6,tg); pan(*sh)
        return up
    return build
pulse_m=part(['pulse_sensor','pulse_sensor_chip'],(-.42,-.36,-.72),(-.12,-.27,-.70),(-.156,-.0,-.370),58,2.2,(.5,1,.65),say=[('FEELS',-.84,.38,.22),('EVERY',-.84,.0,.22),('BEAT',-.84,-.38,.22)],sh=(.46,0))
pads_m=part(['pad_a','pad_b'],(-.62,-.50,-.66),(-.36,-.52,-.58),(-.156,-.10,-.325),56,2.6,(.7,.55,1),key=['base','pad_a','pad_b'],say=[('SENSES SWEAT',-.82,-.70,.22)],sh=(0,.16))
dht_m=part(['dht11'],(.62,-.62,.60),(.40,-.58,.72),(.16,-.149,.445),58,2.6,(.6,.85,1),key=['deck','dht11','dht11_sensor','xiao','xiao_metal','dot_board','power_switch','power_switch_lever'],say=[('READS THE ROOM',-.92,.76,.20)],sh=(0,-.24))
xiao_m=part(['xiao'],(.02,-.42,.62),(.34,-.34,.70),(.15,.035,.430),58,2.6,(1,.75,.5),key=['xiao','xiao_metal','deck','power_switch','power_switch_lever','dot_board'],say=[('TALKS TO YOUR PHONE',-.82,.78,.150)],sh=(0,-.18))
bat_m=part(['battery'],(.55,-.62,.45),(-.10,-.62,.55),(.0,-.02,-.06),42,2.2,(.9,.95,1),key=['base','battery','battery_plug','gsr_board','gsr_board_sockets','antenna'],say=[('POWERS IT ALL',-.90,.76,.22)],sh=(0,-.50))
def close():
    root,P,X,op=open_world()
    def up(t): u=min(1,t/1.2); e=1-u**4; op(e,e<.02); hit=max(0,t-1.2); root.rotation_euler.z=math.radians(mix(-28,130,ss(t/1.6))-134); s=shake(t,.05*math.exp(-hit*7)) if hit>0 else Vector(); cam(Vector((.3,mix(-3.8,-1.9,u**2),.85))+s,(0,0,.10),46,2.4,(0,-.15,.1))
    return up
# ---------- act 3: calm
def br(t):      # t in film seconds; one breath in the wide shot, one in the close shot
    if t<42.133: return .55*ss((t-40)/1.2)
    a,i,o=(42.133,2.3,3.1); x=t-a; return ss(x/i) if x<i else 1-ss((x-i)/o)
def fbpm(t): return mix(112,98,ss((t-42.3)/4.8))
def calm_desk(form=False):
    def build():
        R=desk_room(); fill(); ll=lamp_light(6); warm=area((.2,-1.2,1.7),(0,.2,.2),1.5,0,(1,.55,.28)); r=link(bpy.data.objects.new('arm',None)); r.location=(-.03,-.10,.0455); r.rotation_euler=(0,math.radians(3),math.radians(8)); h,sl,b,P,M,tex=wrist(r,T+'band98.png'); enrich(P,M); O=Orb((-.02,.02,.215),.058); O.pw=1.3; R['lap'].location.y=.45; lm(R).default_value=.4; f0=40. if form else 44.4
        if form: W_=word('Now, slow down.',.052,(1,.35,.62),2.5,400,.03); W_.location=(.02,.20,.026); W_.rotation_euler=(math.radians(82),0,0)
        else: AR=Arc(O,.027,False,270); NB=word('112',.040,(1,1,1),3.,200,.01); NB.parent=AR.h; NU=word('BPM',.012,(1,1,1),2.5,400,.01); NU.parent=AR.h; NB.location=(0,.004,0); NU.location=(.001,-.024,0)
        def up(t):
            T0=t+f0; n=round(fbpm(T0)); p='live/%s_%d.png'%(TAG,round(T0*30)); os.makedirs(T+'live',exist_ok=True); art.band(p,n,1,T0*.5,(n-98)/14); im=bpy.data.images.load(T+p); old=tex.image; tex.image=im; bpy.data.images.remove(old); k=ss((T0-41)/7); warm.data.energy=9*k; ll.data.energy=mix(6,13,k); R['sky'].inputs[1].default_value=mix(.012,.16,k)
            if form: g=ez(t/1.4); est(W_,2.6*ss((t-.45)/.5)); O.root.location=(-.02,mix(-.10,.02,g),mix(.085,.215,g)); O.up(T0,112,.5+.5*g,max(.02,g)); k=ss(t/2.2); cam((mix(.10,.16,k),mix(-.36,-.55,k),mix(.17,.24,k)),(-.012,mix(-.06,0,k),mix(.10,.155,k)),mix(44,34,k),3.4,(-.02,-.07,.11))
            else: O.up(T0,fbpm(T0),br(T0)); q=ss(t/3.3); cam((mix(.17,.03,q),mix(-.62,-.54,q),mix(.25,.23,q)),(-.012,0,mix(.145,.15,q)),34,4.2,(-.02,-.02,.17)); ph,al=phase(T0); AR.up(ph,al,O.ring.scale.x,orb_col(fbpm(T0))[0],C.scene.camera.location); NB.data.body=str(round(fbpm(T0)))
        return up
    return build
def orbw():
    R=desk_room(); fill(); ll=lamp_light(4); warm=area((.2,-1.2,1.7),(0,.2,.2),1.5,0,(1,.55,.28)); rig,pose=student(); area((-1.3,.5,1.1),(0,-.35,.25),.5,10,(.42,.52,1)); area((1.3,.55,1.0),(0,-.35,.25),.4,12,(1,.5,.32)); O=Orb((0,.18,.42),.155); O.pw=9; lm(R).default_value=.5; AR=Arc(O,.082,True,112)
    def up(t): T0=t+42.1333; b=br(T0); k=ss((T0-41)/7); pose(mix(.80,1,ss(t/2.2)),b); O.up(T0,fbpm(T0),b,1); warm.data.energy=9*k; ll.data.energy=mix(4,13,k); R['sky'].inputs[1].default_value=mix(.012,.16,k); q=ss(t/2.6); cam((mix(-.95,-.48,q),mix(-1.60,-1.45,q),mix(.60,.58,q)),(0,.12,.32),34,2.2,(0,.08,.40)); ph,al=phase(T0); AR.up(ph,al,O.ring.scale.x,orb_col(fbpm(T0))[0],C.scene.camera.location)
    return up
def dawn():
    R=desk_room(); fill(); lamp_light(8); rig,pose=student(); area((.3,1.6,.8),(0,-.3,.3),1.6,60,(1,.52,.26)); area((-.6,-1.4,1.3),(0,-.3,.3),1.2,8,(1,.66,.45)); R['sky'].inputs[1].default_value=1.5; lm(R).default_value=.3; N_=neon('Pressure,\nmeet calm.',-.12,.58,.15,(1,.42,.16),4); N_[0].data.font=bpy.data.fonts.load(A+'font/outfit400.ttf')
    rz=rig.location.z; LIFT=.035
    def up(t): v=ss((t-.25)/.5); est(N_[0],4*v); N_[1].data.energy=2*v; pose(1,.5+.5*math.sin(t*1.6)); rig.location.z=rz+LIFT; k=ss(t/2.8); cam((mix(.95,.72,k),mix(-1.15,-1.25,k),mix(.42,.50,k)),(mix(.0,.0,k),.0,.30),36,3.2,(-.1,.45,.5)); pan(0,-.10)
    return up
def score2():
    f=S1.score(); 
    def up(t): f(44+t*1.25)
    return up
def finale():
    root,P,X=None,None,None; stage(); root,P,X=band_full(98); bpy.data.objects['floor'].location.z=.665; sw=area((-2.5,-1,1.6),(0,0,.1),.35,0,(1,1,1),2); O=Orb((0,1.9,.22),.62); O.pw=16; gm=glowmat((.86,.94,1),1.4); LW=[]; x=0
    for ch,w in zip('HEARTECHO',[500]*5+[200]*4): o=word(ch,.136,w=w,m=gm,align='LEFT',ext=.05); C.view_layer.update(); LW.append((o,x)); x+=o.dimensions.x+.029
    def up(t):
        k=ss(t/3.2); a_=ss((t-1.35)/.7); gm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.4*a_+2*math.exp(-((t-1.8)/.25)**2); sp_=1+.55*math.exp(-max(0,t-1.35)*3.2)
        for o,x in LW: o.location=(-.83+x*sp_,-.05,.225); o.rotation_euler=(math.radians(74),0,0); o.hide_render=a_<=0
        root.rotation_euler=(math.radians(9),0,math.radians(mix(-150,-22,1-(1-min(1,t/5.4))**3))); root.location=(.47,0,mix(.06,.02,k)); sw.location=(mix(-3,3.2,ss((t-.3)/1.8)),-1.4,1.5); sw.rotation_euler=(Vector((.5,0,.1))-sw.location).to_track_quat('-Z','Y').to_euler(); sw.data.energy=55*math.sin(math.pi*ss((t-.3)/1.8)); O.up(t+53.4,98,.5+.14*math.sin(t*1.1),1); O.root.location=(.84,1.9,.22); cam((mix(.10,-.02,k),mix(-2.15,-2.45,k),mix(.78,.72,k)),(.02,0,.03),46,1.8,(.42,-.25,.15))
    return up
# id, builder, first frame, last frame, start offset inside the shot (seconds)
V2=[('a01',phone_skim,0,72,0),('a02',keys,72,144,0),('a03',push,144,216,0),('a04',paper_macro,216,288,0),('a06',side,288,360,0),('a07',storm,360,456,0),('a10',redroom,456,528,0),
('b02',screen_macro,624,684,0),('b04',orbit,684,756,0),('b05',snap,756,828,0),
('c01',burst,828,900,0),('c02',pulse_m,900,960,0),('c03',pads_m,960,1020,0),('c04',dht_m,1020,1080,0),('c05',xiao_m,1080,1140,0),('c07',close,1140,1200,0),
('d01',calm_desk(True),1200,1272,0),('d02',orbw,1264,1340,0),('d03',calm_desk(),1332,1430,0),('d04',dawn,1422,1502,0),('d05',score2,1494,1610,0),('e01',finale,1602,1800,0)]
def key(o,f,v):
    o.location,o.rotation_euler,o.scale=v; [o.keyframe_insert(c,frame=f) for c in ('location','rotation_euler','scale')]
def near(a,b):                                            # keep euler angles continuous between the two blur samples
    b=b.copy()
    for i in range(3):
        while b[i]-a[i]>math.pi: b[i]-=2*math.pi
        while b[i]-a[i]<-math.pi: b[i]+=2*math.pi
    return b
def run(ids,pc,spp,out,step,only=None):
    global TAG
    for sid,bld,a,b,o in V2:
        if ids and sid not in ids: continue
        fs=[f for f in (only or range(a,b,step)) if a<=f<b and not os.path.exists(f'{S}/{out}/{sid}/{f:05d}.png')]
        if not fs: continue
        TAG=out.replace('/','_')+sid; S1.TAG=TAG; MB.clear(); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'; sc=setup(1920,1080,spp); sc.render.resolution_percentage=pc; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.5; os.makedirs(f'{S}/{out}/{sid}',exist_ok=True); up=bld()
        for f in fs:
            t0=time.time(); t=(f-a)/30+o; sm=[]
            for d in (-1/30,1/30):
                up(max(0,t+d)); sm.append({q:(q.location.copy(),q.rotation_euler.copy(),q.scale.copy()) for q in [sc.camera]+MB})
            up(t)
            for q in sm[0]:
                u,v=sm[0][q],sm[1][q]
                if u!=v or q.animation_data: key(q,0,u); key(q,2,(v[0],near(u[1],v[1]),v[2]))
            sc.frame_set(1); p=f'{S}/{out}/{sid}/{f:05d}.png'; sc.render.filepath=p+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.png',p); print('FRAME',sid,f,round(time.time()-t0,1),flush=True)
def track():
    from bpy_extras.object_utils import world_to_camera_view as wc
    global TAG; TAG=S1.TAG='trk'; bpy.ops.wm.read_factory_settings(use_empty=True); sc=setup(1920,1080,4); up=calm_desk()(); J={}
    for f in range(1230,1394): up((f-1230)/30); C.view_layer.update(); q=wc(sc,sc.camera,bpy.data.objects['orb'].matrix_world.translation); J[f]=[round(q.x,4),round(1-q.y,4)]
    json.dump(J,open(S+'/track2.json','w'))
_setup=setup
def setup(*a,**k):
    sc=_setup(*a,**k)
    if os.environ.get('THREADS'): sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ['THREADS'])
    return sc
if __name__=='__main__':
    if sys.argv[1]=='track': track(); sys.exit()
    pc,spp,out,step=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(sys.argv[4]); r=sys.argv[5:]
    if r and ':' in r[0]:
        for x in r: i,f=x.split(':'); run([i],pc,spp,out,1,[int(f)])
    else: run(r,pc,spp,out,step)
