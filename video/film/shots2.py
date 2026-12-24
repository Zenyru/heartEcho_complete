"""version 2: fast cut. usage: shots2.py <res%> <samples> <outdir> <step> [shot ids...]     150 BPM, 12 frames per beat"""
import sys; sys.path.insert(0,'/tmp/claude-0/s/523143759794/scratchpad/film')
from shots import *; from parts import *; import shots as S1, art, json
BT=.4; MB=[]
ez=lambda x:1-(1-min(1,max(0,x)))**3                      # fast start, soft landing
def shake(t,a): return Vector((noise.noise((t*9,1,0)),noise.noise((t*9,7,3)),noise.noise((t*9,3,9))))*a
def lm(R): return R['lmat'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
def typing(t):
    for i,o in enumerate(x for x in bpy.data.objects if x.name.startswith('key')):
        h=math.sin(i*12.9898)*43758.5; ph=(h-math.floor(h))*1.7; u=(t+ph)%1.7; o.location.z=.0078-.0021*max(0,1-abs(u-.06)/.05)
def rims(): area((-1.3,.5,1.1),(0,-.35,.25),.5,16,(.42,.52,1)); area((1.3,.55,1.0),(0,-.35,.25),.4,14,(1,.45,.30))
# ---------- act 1: pressure
def phone_skim():
    desk_room(); fill(); lamp_light(5); p,m,t_=phone('alert.png',2.4); p.location=(.12,-.03,.0085); p.rotation_euler=(0,0,.28); MB.append(p)
    def up(t): p.rotation_euler.z=.28+.012*math.sin(t*190)*(1 if t%.8<.35 else 0); k=t/1.2; cam((mix(.20,.165,k),mix(-.20,-.155,k),mix(.085,.115,k)),(mix(.105,.118,k),mix(.0,.005,k),.01),40,2.6,(.118,.0,.012))
    return up
def keys():
    R=desk_room(); fill(); lm(R).default_value=5; area((.3,.1,.25),(0,.2,0),.2,2.4,(1,.3,.5)); area((-.25,.42,.25),(0,.22,0),.25,3.0,(.45,.6,1))
    def up(t): typing(t*1.6); k=t/1.; cam((mix(-.20,-.08,k),mix(.09,.11,k),mix(.105,.09,k)),(mix(-.05,.05,k),.285,.012),42,3.2,(mix(-.06,.04,k),.262,.017))
    return up
def push():
    desk_room(); fill(); lamp_light(4); rig,pose=student(); rims(); area((0,.31,.14),(0,-.4,.25),.28,3.0,(.55,.68,1))
    def up(t): pose(.86,.6*math.sin(t*16)); k=ez(t/1.2); cam((mix(1.0,.42,k),mix(-2.6,-1.6,k),mix(.95,.60,k)),(.02,.15,.20),mix(28,40,k),1.6,(0,-.25,.3))
    return up
def paper_macro():
    desk_room(); fill(); lamp_light(3.2)
    def up(t): k=t/.8; cam((mix(-.46,-.30,k),mix(-.16,-.10,k),mix(.13,.115,k)),(mix(-.39,-.28,k),mix(.03,.05,k),0),48,3.5,(mix(-.39,-.28,k),mix(.03,.05,k),.004))
    return up
def timer():
    R=desk_room(); fill(); lm(R).default_value=2.6
    def up(t): k=t/.8; cam((mix(.03,.075,k),mix(-.02,.10,k),mix(.13,.115,k)),(mix(.07,.098,k),.40,mix(.10,.085,k)),50,2.2,(.10,.40,.08))
    return up
def side():
    R=desk_room(); fill(); lamp_light(5); rig,pose=student(); rims(); area((0,.31,.14),(0,-.4,.30),.3,7,(.55,.68,1)); lm(R).default_value=3
    def up(t): typing(t*1.6); pose(1,.5*math.sin(t*15)); k=t/1.2; cam((mix(-.80,-.66,k),mix(-1.42,-1.28,k),mix(.34,.42,k)),(.02,.04,.20),40,1.8,(-.05,-.2,.25))
    return up
def storm():
    R=desk_room(); fill(); lamp_light(2.2); rig,pose=student(); area((0,-.2,2.2),(0,0,0),1.0,5.5,(.6,.7,1)); red=area((-1.2,-.6,1.5),(0,0,0),.6,0,(1,.08,.06)); src=[o for o in bpy.data.objects if o.name.startswith('paper')]; fl=[]; random.seed(8)
    for i in range(22): o=src[i%len(src)].copy(); link(o); fl.append((o,random.uniform(-.75,.75),random.uniform(-.30,.45),random.uniform(0,1.),random.uniform(0,6.28),random.uniform(-2,2))); MB.append(o)
    def up(t):
        pose(.1+.05*math.sin(t*9)); red.data.energy=22*math.exp(-((t%.4)/.13))*min(1,t); k=t/1.6
        for i,(o,x,y,d,a,w) in enumerate(fl): u=min(1,max(0,(t-d*1.0)/.62)); z=1.45*(1-u)+.004+i*.0011; q=1-u; o.location=(x+.12*math.sin(5*u+a)*q,y+.10*math.cos(4*u+a)*q,z); o.rotation_euler=(1.1*math.sin(6*u+a)*q,1.0*math.cos(5*u+a)*q,a+w*u)
        cam((.02+.02*k,-.12,mix(1.95,1.60,k)),(0,.05,0),30,3,(0,.0,.05)); C.scene.camera.rotation_euler.z+=mix(-.12,.16,k)
    return up
def redroom():
    R=desk_room(); fill(); rig,pose=student(); red=area((-1.2,-.9,1.4),(0,-.2,.3),.7,0,(1,.05,.04)); r2=area((1.2,.4,1.0),(0,-.3,.3),.4,0,(1,.12,.05)); area((0,.31,.14),(0,-.4,.25),.28,3,(1,.4,.4)); C.scene.collection
    def up(t): pose(0); b=math.exp(-((t%.4)/.15)); red.data.energy=26*b+4; r2.data.energy=30*b+6; k=t/1.2; s=shake(t,.02); cam(Vector((mix(.5,.20,k),mix(-1.7,-1.05,k),mix(.62,.48,k)))+s,(.02,-.1,.28),mix(34,40,k),1.8,(0,-.35,.32))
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
    def up(t): k=t/1.2; b.default_value=0 if t<.14 else 2.6*(1 if t>.4 else .5+.5*math.sin(t*70)); cam((mix(-.24,-.12,k),mix(-.50,-.36,k),mix(.50,.60,k)),(mix(-.10,-.096,k),.0,.268),58,3,(-.10,-.0,.268))
    return up
def edge_macro():
    pstage(.08,.4); root,P,X=band_full()
    def up(t): k=t/1.2; cam((mix(.95,.62,k),mix(-.42,-.80,k),mix(.34,.40,k)),(.17,mix(-.08,-.12,k),.16),55,2.4,(.27,-.22,.2))
    return up
def orbit():
    pstage(.07); root,P,X=band_full(); floor=bpy.data.objects['floor']; floor.location.z=.665
    def up(t): k=ez(t/1.6); root.rotation_euler=(math.radians(8),0,math.radians(mix(-150,-24,k))); cam((0,mix(-1.6,-2.0,k),mix(1.05,.72,k)),(0,0,-.02),46,2.,(0,-.2,.15))
    return up
def snap():
    R=desk_room(); fill(); lamp_light(9); area((.25,-.5,.45),(-.02,-.06,.05),.35,1.5,(.75,.82,1)); area((-.1,.35,.35),(-.02,-.06,.05),.3,1.8,(.45,.6,1)); r=link(bpy.data.objects.new('arm',None)); r.location=(-.02,-.06,.0455); r.rotation_euler=(0,math.radians(3),math.radians(6)); h,sl,b,P,M,tex=wrist(r,T+'band112.png'); enrich(P,M); MB.append(b); [setattr(q,'visible_glossy',False) for q in bpy.data.objects if q.type=='LIGHT']; fl=area((-.02,-.06,.25),(-.02,-.06,.05),.1,0,(1,.75,.6)); em=P['screen'].active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; st=[o for o in b.children if o.name.startswith('wstrap')][0]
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
    def up(t): u=max(0,t-.12); e=1-math.exp(-u*7)*math.cos(u*9); op(e*1.0,t<.12); root.rotation_euler.z=math.radians(mix(-70,-28,ez(t/2))); k=ez(t/1.2); cam((.50,mix(-1.9,-2.95,k),mix(.75,.95,k)),(0,0,mix(.1,.15,k)),46,3,(0,-.1,.1))
    return up
def part(names,c0,c1,tg,lens=60,fst=1.6,colour=(1,1,1),key=None,rot=-24):
    def build():
        root,P,X,op=open_world(); root.rotation_euler.z=0; root.location=(0,0,0); MB.clear(); l=area(Vector(tg)+Vector((-.3,-.3,.35 if c0[2]>tg[2] else -.35)),tg,.12,0,colour); sw=area(tg,tg,.05,0,(1,1,1),.5); g=X['green'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; op(1)
        for n,o in P.items():
            if key and n not in key and n not in names: o.hide_render=True; [setattr(q,'hide_render',True) for q in o.children_recursive]
        def up(t):
            k=ez(t/1.75); l.data.energy=.5+2.2*math.exp(-(t%.8)*2.2); sg=1 if c0[2]>tg[2] else -1; sw.location=Vector(tg)+Vector((mix(-.5,.5,ez(t/1.2)),.15,.35*sg)); sw.rotation_euler=(Vector(tg)-sw.location).to_track_quat('-Z','Y').to_euler(); sw.data.energy=2.2; g.default_value=7*(.35+.65*math.exp(-((t%.4)/.16))); cam(Vector(c0).lerp(Vector(c1),k),tg,lens,fst,tg)
        return up
    return build
pulse_m=part(['pulse_sensor','pulse_sensor_chip'],(-.42,-.36,-.72),(-.12,-.27,-.70),(-.156,-.0,-.370),58,2.2,(.5,1,.65))
pads_m=part(['pad_a','pad_b'],(-.62,-.50,-.66),(-.36,-.52,-.58),(-.156,-.10,-.325),56,2.6,(.7,.55,1),key=['base','pad_a','pad_b'])
dht_m=part(['dht11'],(.62,-.62,.60),(.40,-.58,.72),(.16,-.149,.445),58,2.6,(.6,.85,1),key=['deck','dht11','dht11_sensor','xiao','xiao_metal','dot_board','power_switch','power_switch_lever'])
xiao_m=part(['xiao'],(.02,-.42,.62),(.34,-.34,.70),(.15,.035,.430),58,2.6,(1,.75,.5),key=['xiao','xiao_metal','deck','power_switch','power_switch_lever','dot_board'])
bat_m=part(['battery'],(.55,-.62,.45),(-.10,-.62,.55),(.0,-.02,-.06),42,2.2,(.9,.95,1),key=['base','battery','battery_plug','gsr_board','gsr_board_sockets','antenna'])
def close():
    root,P,X,op=open_world()
    def up(t): u=min(1,t/1.2); e=1-u**4; op(e,e<.02); hit=max(0,t-1.2); root.rotation_euler.z=math.radians(mix(-28,130,ss(t/1.6))-134); s=shake(t,.05*math.exp(-hit*7)) if hit>0 else Vector(); cam(Vector((.3,mix(-3.8,-1.9,u**2),.85))+s,(0,0,.10),46,2.4,(0,-.15,.1))
    return up
# ---------- act 3: calm
def br(t):      # t in film seconds; one breath in the wide shot, one in the close shot
    if t<36.8: return .55*ss((t-35.2)/1.2)
    a,i,o=(36.8,1.8,2.4) if t<41 else (41.,2.2,3.0); x=t-a; return ss(x/i) if x<i else 1-ss((x-i)/o)
def fbpm(t): return mix(112,98,ss((t-37)/8.6))
def calm_desk(form=False):
    def build():
        R=desk_room(); fill(); ll=lamp_light(6); warm=area((.2,-1.2,1.7),(0,.2,.2),1.5,0,(1,.55,.28)); r=link(bpy.data.objects.new('arm',None)); r.location=(-.03,-.10,.0455); r.rotation_euler=(0,math.radians(3),math.radians(8)); h,sl,b,P,M,tex=wrist(r,T+'band98.png'); enrich(P,M); O=Orb((-.02,.02,.215),.058); O.pw=1.3; R['lap'].location.y=.45; lm(R).default_value=.4; f0=35.2 if form else 41.
        def up(t):
            T0=t+f0; n=round(fbpm(T0)); p='live/%s_%d.png'%(TAG,round(T0*30)); os.makedirs(T+'live',exist_ok=True); art.band(p,n,1,T0*.5,(n-98)/14); im=bpy.data.images.load(T+p); old=tex.image; tex.image=im; bpy.data.images.remove(old); k=ss((T0-36)/10); warm.data.energy=9*k; ll.data.energy=mix(6,13,k); R['sky'].inputs[1].default_value=mix(.012,.16,k)
            if form: g=ez(t/1.4); O.root.location=(-.02,mix(-.10,.02,g),mix(.085,.215,g)); O.up(T0,112,.5+.5*g,max(.02,g)); k=ss(t/1.6); cam((mix(.10,.16,k),mix(-.36,-.55,k),mix(.17,.24,k)),(-.012,mix(-.06,0,k),mix(.10,.155,k)),mix(44,34,k),3.4,(-.02,-.07,.11))
            else: O.up(T0,fbpm(T0),br(T0)); q=ss(t/5.2); cam((mix(.17,.03,q),mix(-.60,-.50,q),mix(.25,.23,q)),(-.012,0,mix(.135,.145,q)),36,3.6,(-.02,-.06,.12))
        return up
    return build
def orbw():
    R=desk_room(); fill(); ll=lamp_light(4); warm=area((.2,-1.2,1.7),(0,.2,.2),1.5,0,(1,.55,.28)); rig,pose=student(); area((-1.3,.5,1.1),(0,-.35,.25),.5,10,(.42,.52,1)); area((1.3,.55,1.0),(0,-.35,.25),.4,12,(1,.5,.32)); O=Orb((0,.18,.42),.155); O.pw=9; lm(R).default_value=.5
    def up(t): T0=t+36.8; b=br(T0); k=ss((T0-36)/10); pose(mix(.80,1,ss(t/3)),b); O.up(T0,fbpm(T0),b,1); warm.data.energy=9*k; ll.data.energy=mix(4,13,k); R['sky'].inputs[1].default_value=mix(.012,.16,k); q=ss(t/4.2); cam((mix(-.95,-.48,q),mix(-1.60,-1.45,q),mix(.60,.58,q)),(0,.12,.30),36,1.8,(0,.02,.35))
    return up
def dawn():
    R=desk_room(); fill(); lamp_light(8); rig,pose=student(); area((.3,1.6,.8),(0,-.3,.3),1.6,60,(1,.52,.26)); area((-.6,-1.4,1.3),(0,-.3,.3),1.2,8,(1,.66,.45)); R['sky'].inputs[1].default_value=1.5; lm(R).default_value=.3
    def up(t): pose(1,.5+.5*math.sin(t*1.6)); k=ss(t/2.2); cam((mix(.95,.72,k),mix(-1.15,-1.25,k),mix(.42,.50,k)),(mix(.0,.0,k),.0,.30),36,1.8,(0,-.38,.38))
    return up
def score2():
    f=S1.score(); 
    def up(t): f(44+t*1.25)
    return up
def finale():
    root,P,X=None,None,None; stage(); root,P,X=band_full(98); bpy.data.objects['floor'].location.z=.665; sw=area((-2.5,-1,1.6),(0,0,.1),.35,0,(1,1,1),2); O=Orb((0,1.9,.22),.62); O.pw=16
    def up(t):
        k=ss(t/7.8); root.rotation_euler=(math.radians(9),0,math.radians(mix(-150,-22,1-(1-min(1,t/6.5))**3))); root.location=(.47,0,mix(.06,.02,k)); sw.location=(mix(-3,3.2,ss((t-.3)/1.8)),-1.4,1.5); sw.rotation_euler=(Vector((.5,0,.1))-sw.location).to_track_quat('-Z','Y').to_euler(); sw.data.energy=55*math.sin(math.pi*ss((t-.3)/1.8)); O.up(t+52,98,.5+.14*math.sin(t*1.1),1); O.root.location=(.84,1.9,.22); cam((mix(.10,-.02,k),mix(-2.15,-2.45,k),mix(.78,.72,k)),(.02,0,.03),46,1.8,(.42,-.25,.15))
    return up
# id, builder, first frame, last frame, start offset inside the shot (seconds)
V2=[('a01',phone_skim,0,36,0),('a02',keys,36,60,0),('a03',push,60,96,0),('a04',paper_macro,96,120,0),('a05',timer,120,144,0),('a06',side,144,180,0),('a07',storm,180,228,0),('a08',keys,228,252,.5),('a09',phone_skim,252,276,.4),('a10',redroom,276,312,0),('a11',timer,312,324,.3),('a12',paper_macro,324,336,.4),('a13',side,336,348,.8),('a14',redroom,348,384,.7),
('b01',lid_macro,432,480,0),('b02',screen_macro,480,516,0),('b03',edge_macro,516,552,0),('b04',orbit,552,600,0),('b05',snap,600,660,0),('b06',wrist_orbit,660,720,0),
('c01',burst,720,780,0),('c02',pulse_m,780,828,0),('c03',pads_m,828,876,0),('c04',dht_m,876,924,0),('c05',xiao_m,924,972,0),('c06',bat_m,972,1008,0),('c07',close,1008,1056,0),
('d01',calm_desk(True),1056,1112,0),('d02',orbw,1104,1238,0),('d03',calm_desk(),1230,1394,0),('d04',dawn,1386,1454,0),('d05',score2,1446,1566,0),('e01',finale,1566,1800,0)]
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
if __name__=='__main__':
    if sys.argv[1]=='track': track(); sys.exit()
    pc,spp,out,step=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(sys.argv[4]); r=sys.argv[5:]
    if r and ':' in r[0]:
        for x in r: i,f=x.split(':'); run([i],pc,spp,out,1,[int(f)])
    else: run(r,pc,spp,out,step)
