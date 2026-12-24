"""usage: shots.py <shot> <res%> <samples> <outdir> <f0,f1,step | f>     every shot is numbered in film frames (30 fps)"""
import sys; sys.path.insert(0,'/tmp/claude-0/s/523143759794/scratchpad/film')
from world import *; import time
ss=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)))
mix=lambda a,b,k:a+(b-a)*k
def cam(loc,tgt,lens,f,focus=None):
    c=C.scene.camera or camera(loc,tgt,lens,f,focus); d=Vector(tgt)-Vector(loc); c.location=loc; c.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); c.data.lens=lens; c.data.dof.aperture_fstop=f; c.data.dof.focus_distance=(Vector(focus or tgt)-Vector(loc)).length; c.data.clip_start=.005; return c
def fill(): 
    area((0,.8,1.0),(0,0,0),1.6,7,(.30,.42,1)); area((-.2,-1.6,1.9),(0,.2,.2),1.4,2.5,(.4,.45,.75))
def lamp_light(p,col=(1,.62,.32)): return area((-.40,.26,.52),(-.25,.05,0),.10,p,col)

def night_wide():
    desk_room(); fill(); lamp_light(4); rig,pose=student(); pose(0); area((0,.31,.14),(0,-.4,.25),.28,3.0,(.55,.68,1)); area((-1.3,.5,1.1),(0,-.35,.25),.5,16,(.42,.52,1)); area((1.3,.55,1.0),(0,-.35,.25),.4,14,(1,.45,.30))
    def up(t): k=ss(t/4.6); cam((mix(.62,.40,k),mix(-1.95,-1.62,k),mix(.72,.60,k)),(.02,.15,.20),40,1.6,(.0,-.25,.3))
    return up
def desk_macro():
    desk_room(); fill(); lamp_light(5); p,m,t=phone('alert.png',2.4); p.location=(.12,-.03,.0085); p.rotation_euler=(0,0,.28)
    def up(t): 
        t-=4.6; k=t/3.6; p.rotation_euler.z=.28+(.004*math.sin(t*170) if .5<t<.95 or 1.5<t<1.95 else 0); cam((mix(.34,.20,k),mix(-.40,-.34,k),mix(.24,.20,k)),(mix(.13,.10,k),mix(.02,-.0,k),.01),50,2.4,(.12,-.02,.01))
    return up
def wake():
    desk_room(); fill(); lamp_light(9); area((.25,-.5,.45),(-.02,-.06,.05),.35,1.1,(.75,.82,1)); area((-.1,.35,.35),(-.02,-.06,.05),.3,1.6,(.45,.6,1)); r=link(bpy.data.objects.new('arm',None)); r.location=(-.02,-.06,.0455); r.rotation_euler=(0,math.radians(3),math.radians(6)); h,sl,b,P,M,tex=wrist(r,T+'band112.png'); [setattr(q,'visible_glossy',False) for q in bpy.data.objects if q.type=='LIGHT']; sm=P['screen'].active_material.node_tree.nodes['Principled BSDF']
    pl=area((-.03,-.08,.13),(-.03,-.06,.07),.05,0,(1,.25,.2))
    def up(t):
        t-=8.2; k=ss(t/6.8); on=0 if t<1.6 else min(1,(t-1.6)/.25)*(1 if t>2 else .55+.45*math.sin(t*60)); sm.inputs['Emission Strength'].default_value=2.4*on
        beat=(t*112/60)%1; pl.data.energy=.10*on*(math.exp(-((beat-.1)/.07)**2)+.02); cam((mix(.10,.035,k),mix(-.36,-.235,k),mix(.17,.225,k)),(mix(.0,-.018,k),mix(-.06,-.058,k),mix(.05,.066,k)),mix(50,58,k),mix(2.8,4,k),(-.03,-.07,.073))
    return up
def stage(warm=0):
    plane('floor',-40,40,-40,40,-1.15,mat('floor','#07080D',.24,coat=.3,bump=[('noise',1.6,.10,.02),('noise',30,.04,.004)]))
    area((-1.8,1.7,2.4),(0,0,.1),1.2,95,(1,.62,.40)); area((2.4,1.4,1.0),(0,0,.1),.5,75,(.36,.42,1),2.4); area((-1.2,-2.6,1.8),(0,0,0),1.8,62,(.9,.94,1)); area((0,.3,3),(0,0,0),.9,22,(1,.92,.85)); area((0,-1.4,-1.1),(0,0,0),1.2,10,(.6,.3,1))
LAY=dict(top=['lid','lid_heartbeat_line','oled','oled_screen_glass','screw_a','screw_b','screen'],mid=['deck','xiao','xiao_metal','dht11','dht11_sensor','power_switch','power_switch_lever','dot_board'],bot=['base','battery','battery_plug','gsr_board','gsr_board_sockets','pulse_sensor','pulse_sensor_chip','antenna','pad_a','pad_b'])
KEY=dict(pulse=(['pulse_sensor','pulse_sensor_chip'],(1,.22,.25)),sweat=(['pad_a','pad_b'],(.62,.38,1)),room=(['dht11_sensor'],(.2,.75,1)),brain=(['xiao','xiao_metal'],(1,.6,.2)))
WIN=dict(pulse=(19.2,21.9),sweat=(21.9,24.6),room=(24.6,27.2),brain=(27.2,30))
XP=[(15,(.1,-2.0,1.0),(0,0,.10)),(16.4,(.12,-1.9,.90),(0,0,.10)),(18.3,(.65,-3.95,.80),(0,0,.13)),(18.9,(.65,-3.9,.74),(0,0,.12)),(20.1,(-.22,-1.22,-1.02),(-.10,.0,-.47)),(21.8,(-.16,-1.16,-1.00),(-.10,.0,-.47)),(22.7,(-.46,-1.12,-.98),(-.12,-.0,-.43)),(24.4,(-.54,-1.08,-.96),(-.12,-.0,-.43)),(25.6,(.42,-1.16,.66),(.12,-.09,.36)),(27.0,(.48,-1.12,.66),(.12,-.09,.36)),(28.0,(.86,-.98,.66),(.13,-.01,.38)),(29.2,(.90,-.95,.66),(.13,-.01,.38)),(30.4,(.5,-3.3,.9),(0,0,.08))]
def path(K,t):
    for (a,p,q),(b,u,v) in zip(K,K[1:]):
        if t<=b: k=ss((t-a)/(b-a)); return Vector(p).lerp(Vector(u),k),Vector(q).lerp(Vector(v),k)
    return Vector(K[-1][1]),Vector(K[-1][2])
def explode():
    stage(); bpy.data.objects['floor'].location.z=-1.6; area((-.8,-1.6,-1.6),(0,0,-.4),.9,26,(.8,.85,1)); H=Orb((0,3.4,.1),1.0); H.pw=0; H.ring.hide_render=True
    for o,*_ in H.sh: o.hide_render=True
    H.dm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.6
    for o,*_ in H.dust: o.scale=o.scale*.45
    bd=bpy.data.materials.new('back'); bd.use_nodes=True; n=bd.node_tree.nodes; l=bd.node_tree.links; e=n.new('ShaderNodeEmission'); tc=n.new('ShaderNodeTexCoord'); g=n.new('ShaderNodeTexGradient'); g.gradient_type='SPHERICAL'; mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.16,.24,.24); l.new(tc.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],g.inputs[0]); cr=n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.002,.002,.006,1); cr.color_ramp.elements[1].color=(.050,.014,.085,1); cr.color_ramp.interpolation='EASE'; l.new(g.outputs[0],cr.inputs[0]); l.new(cr.outputs[0],e.inputs[0]); l.new(e.outputs[0],n['Material Output'].inputs[0]); w_=plane('back',-14,14,-9,9,0,bd); w_.rotation_euler.x=math.radians(90); w_.location=(0,6,0); root,P,M,tex=load_band(T+'band112.png',straps=False); wires=[o for n,o in P.items() if n.startswith('wire_')]; base={n:o.location.copy() for n,o in P.items()}; G={}
    for k,(ns,c) in KEY.items():
        for n in ns:
            o=P[n]; m=o.active_material.copy(); o.data.materials.clear(); o.data.materials.append(m); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(*c,1)
            if n!='pulse_sensor': G.setdefault(k,[]).append(b)
        cc=sum((o.matrix_world@Vector(v) for o in [P[n] for n in ns] for v in o.bound_box),Vector())/(8*len(ns)); l=bpy.data.lights.new(k,'POINT'); l.color=c; l.shadow_soft_size=.05; lo=link(bpy.data.objects.new(k,l)); lo.parent=root; G[k].append((lo,l,cc,ns[0]))
    off=dict(top=(0,0,.52),mid=(0,0,.14),bot=(0,0,-.28)); extra=dict(pulse_sensor=(0,0,-.16),pulse_sensor_chip=(0,0,-.20),pad_a=(0,0,-.13),pad_b=(0,0,-.13),battery=(0,0,.10),battery_plug=(0,0,.10),xiao=(0,0,.12),xiao_metal=(0,0,.12),dht11=(0,0,.09),dht11_sensor=(0,0,.09),gsr_board=(0,0,.06),gsr_board_sockets=(0,0,.06),screw_a=(0,0,.10),screw_b=(0,0,.10))
    def up(t):
        for o,rr,a0,h,sp in H.dust: o.location=(3.2*math.cos(a0+t*sp*.25)*rr/2,-2.2+2.2*math.sin(a0+t*sp*.25)*rr/2,h*1.7)
        H.dm.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(.9,.4,.9,1)
        for i,(ln,ns) in enumerate(LAY.items()):
            for n in ns:
                e=ss((t-16.6-.12*i)/1.7); P[n].location=base[n]+Vector(off[ln])*e+Vector(extra.get(n,(0,0,0)))*ss((t-17.4)/1.5)
        for w in wires: w.hide_render=t>16.7
        for k,L in G.items():
            a,b=WIN[k]; g=ss((t-a)/.35)*(1-ss((t-b+.1)/.5)); (lo,l,cc,n0)=L[-1]; lo.location=cc+P[n0].location-base[n0]+Vector((0,-.10,.05 if k in('room','brain') else -.10)); l.energy=2.6*g
            for b_ in L[:-1]: b_.inputs['Emission Strength'].default_value=dict(pulse=1.6,sweat=.35,room=.14,brain=.10)[k]*g
        root.rotation_euler=(0,0,math.radians(-34+2.2*(t-15))); root.location=(0,0,-.05); c,g=path(XP,t); cam(c,g,48,mix(1.6,2.6,ss((t-16.6)/1)),(g[0],g[1]-.12,g[2]))
    return up
def orb_col(b):
    st=[(112,(1,.10,.12),(.72,.02,.40)),(104,(1,.03,.60),(.30,.03,1)),(98,(.05,.60,1),(.03,.16,1))]
    if b>=112: return st[0][1:]
    for (h,a,c),(l,d,e) in zip(st,st[1:]):
        if b>=l: k=(h-b)/(h-l); return tuple(mix(p,q,k) for p,q in zip(a,d)),tuple(mix(p,q,k) for p,q in zip(c,e))
    return st[-1][1:]
def bpm(t): return mix(112,98,ss((t-31)/12))
def breath(t):  # two full breaths: in 3 s, out 4 s
    x=(t-30)%7; return ss(x/3) if x<3 else 1-ss((x-3)/4)
class Orb:
    def __init__(s,cen,R):
        s.R=R; s.sh=[]; s.root=link(bpy.data.objects.new('orb',None)); s.root.location=cen
        for i in range(5):
            me=bpy.data.meshes.new('orb%d'%i); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=150,v_segments=90,radius=1); bm.to_mesh(me); bm.free(); o=link(bpy.data.objects.new('orb%d'%i,me)); o.parent=s.root
            for p in me.polygons: p.use_smooth=True
            m=bpy.data.materials.new('o%d'%i); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); out=n.new('ShaderNodeOutputMaterial'); mx=n.new('ShaderNodeMixShader'); tr=n.new('ShaderNodeBsdfTransparent'); em=n.new('ShaderNodeEmission'); lw=n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.45
            pw=n.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=2.1; l.new(lw.outputs['Facing'],pw.inputs[0]); tc=n.new('ShaderNodeTexCoord'); wv=n.new('ShaderNodeTexWave'); wv.bands_direction='Z'; wv.inputs['Scale'].default_value=15; wv.inputs['Distortion'].default_value=2.5; wv.inputs['Detail Scale'].default_value=.8; l.new(tc.outputs['Object'],wv.inputs[0]); ml=n.new('ShaderNodeMath'); ml.operation='MULTIPLY_ADD'; l.new(wv.outputs['Fac'],ml.inputs[0]); ml.inputs[1].default_value=.95; ml.inputs[2].default_value=.05; m2=n.new('ShaderNodeMath'); m2.operation='MULTIPLY'; l.new(pw.outputs[0],m2.inputs[0]); l.new(ml.outputs[0],m2.inputs[1])
            sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'],sp.inputs[0]); mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-.8; mr.inputs[2].default_value=.8; l.new(sp.outputs[2],mr.inputs[0]); cr=n.new('ShaderNodeMix'); cr.data_type='RGBA'; l.new(mr.outputs[0],cr.inputs[0]); l.new(cr.outputs[2],em.inputs[0]); em.inputs[1].default_value=3.4
            l.new(m2.outputs[0],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(em.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],out.inputs[0]); me.materials.append(m); co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); s.sh.append((o,co.reshape(-1,3).copy(),cr,em))
        d=bpy.data.lights.new('orbl','POINT'); s.l=link(bpy.data.objects.new('orbl',d)); s.l.parent=s.root; d.shadow_soft_size=R*.9; random.seed(3); s.dust=[]
        me=bpy.data.meshes.new('d'); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); bm.to_mesh(me); bm.free(); s.dm=mat('dust',(0,0,0,1)); me.materials.append(s.dm)
        for i in range(150): o=link(bpy.data.objects.new('d',me)); o.parent=s.root; o.scale=(random.uniform(.004,.013)*R,)*3; s.dust.append((o,random.uniform(1.15,2.6),random.uniform(0,6.28),random.uniform(-.9,.9),random.uniform(.05,.25)))
        me=bpy.data.meshes.new('ring'); K,J=160,10; me.from_pydata([((1+.007*math.cos(6.283*j/J))*math.cos(6.283185*i/K),.007*math.sin(6.283*j/J),(1+.007*math.cos(6.283*j/J))*math.sin(6.283185*i/K)) for i in range(K) for j in range(J)],[],[(i*J+j,((i+1)%K)*J+j,((i+1)%K)*J+(j+1)%J,i*J+(j+1)%J) for i in range(K) for j in range(J)]); s.rm=mat('ring',(0,0,0,1)); me.materials.append(s.rm); s.ring=link(bpy.data.objects.new('ring',me)); s.ring.parent=s.root
    def up(s,t,b,br,vis=1.,rough=None):
        a,c=orb_col(b); amp=mix(.09,.28,(b-98)/14) if rough is None else rough; R=s.R*mix(.72,1.08,br)*vis
        for i,(o,co,cr,em) in enumerate(s.sh):
            ph=i*.55; x,y,z=co.T; d=np.sin(2.1*x+t*.9+ph)*np.sin(2.6*y-t*.7+ph*1.3)*np.cos(2.2*z+t*.6)+.45*np.sin(4.6*x-t*1.3+ph*2)*np.cos(4.1*z+t*1.1+ph)*np.sin(3.7*y+ph); q=co*(1+amp*d+.02*(i-2))[:,None]*R; o.data.vertices.foreach_set('co',(co*(1+amp*d+.02*(i-2))[:,None]).ravel()); o.data.update(); o.scale=(R,)*3
            cr.inputs[6].default_value=(*c,1); cr.inputs[7].default_value=(*a,1); em.inputs[1].default_value=1.15*vis
        s.l.data.color=tuple(.5*(p+q)+.05 for p,q in zip(a,c)); s.l.data.energy=s.pw*vis*mix(.7,1.15,br)
        s.ring.scale=(s.R*mix(1.12,1.42,br)*max(vis,.001),)*3; k=s.rm.node_tree.nodes['Principled BSDF']; k.inputs['Emission Color'].default_value=(*(.8*v+.06 for v in a),1); k.inputs['Emission Strength'].default_value=2.2*vis
        k=s.dm.node_tree.nodes['Principled BSDF']; k.inputs['Emission Color'].default_value=(*(v+.05 for v in a),1); k.inputs['Emission Strength'].default_value=5*vis
        for o,r,a0,h,sp in s.dust: q=r*s.R*mix(.85,1.15,br); o.location=(q*math.cos(a0+t*sp),q*math.sin(a0+t*sp),h*s.R*1.4+.05*s.R*math.sin(t+a0*5))
def orb_wide():
    R=desk_room(); fill(); ll=lamp_light(4); warm=area((.2,-1.2,1.7),(0,.2,.2),1.5,0,(1,.55,.28)); rig,pose=student(); area((-1.3,.5,1.1),(0,-.35,.25),.5,10,(.42,.52,1)); area((1.3,.55,1.0),(0,-.35,.25),.4,12,(1,.5,.32)); O=Orb((0,.18,.42),.155); O.pw=9; R['lmat'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.5
    def up(t): k=ss((t-30)/14); br=breath(t); pose(mix(.86,1,ss((t-30)/9)),br); O.up(t,bpm(t),br,ss((t-30)/1.4)); warm.data.energy=9*k; ll.data.energy=mix(4,13,k); q=ss((t-30)/7.5); cam((mix(-.75,-.50,q),mix(-1.65,-1.42,q),mix(.62,.58,q)),(0,.12,.30),36,1.8,(0,.02,.35))
    return up
def orb_close():
    R=desk_room(); fill(); ll=lamp_light(6); warm=area((.2,-1.2,1.7),(0,.2,.2),1.5,0,(1,.55,.28)); r=link(bpy.data.objects.new('arm',None)); r.location=(-.03,-.10,.0455); r.rotation_euler=(0,math.radians(3),math.radians(8)); h,sl,b,P,M,tex=wrist(r,T+'band98.png'); O=Orb((-.02,.02,.215),.058); O.pw=1.3
    R['lap'].location.y=.45; R['lmat'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.4; cur=[None]
    def up(t):
        import art; n=round(bpm(t)); beat=(t*n/60)%1; p='live/%s_%d.png'%(TAG,round(t*30)); os.makedirs(T+'live',exist_ok=True); art.band(p,n,1,t*.5,(n-98)/14); im=bpy.data.images.load(T+p); old=tex.image; tex.image=im; bpy.data.images.remove(old)
        k=ss((t-30)/14); br=breath(t); O.up(t,bpm(t),br); warm.data.energy=9*k; ll.data.energy=mix(6,13,k); q=ss((t-37.5)/7); cam((mix(.17,.07,q),mix(-.60,-.54,q),mix(.25,.24,q)),(-.012,0,mix(.135,.14,q)),36,3.6,(-.02,-.06,.12))
    return up
def score():
    R=desk_room(); fill(); lamp_light(15); area((.3,-1.2,1.6),(0,.1,.1),1.5,10,(1,.58,.30)); R['lmat'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.25; p,m,tx=phone('score99.png',1.9); p.location=(.125,.08,.095); p.rotation_euler=(math.radians(68),0,math.radians(-9)); st=box('stand',(.06,.055,.024),(.125,.095,.012),mat('st','#C9C5BC',.35,.0),.004); box('st2',(.05,.008,.10),(.130,.128,.060),st.active_material,.003,(math.radians(-22),0,math.radians(-9)))
    r=link(bpy.data.objects.new('arm',None)); r.location=(-.072,-.045,.0455); r.rotation_euler=(0,math.radians(3),math.radians(-6)); wrist(r,T+'band98.png')
    def up(t):
        import art; t-=44; e=1-(1-min(1,max(0,(t-.6)/2.4)))**3; p_='live/%s_%d.png'%(TAG,round(t*30)); os.makedirs(T+'live',exist_ok=True); art.phone_score(p_,round(mix(50,99,e)),min(1,max(0,(t-2.4)/1.2))); im=bpy.data.images.load(T+p_); old=tx.image; tx.image=im; bpy.data.images.remove(old)
        k=ss(t/7.4); cam((mix(.03,.075,k),mix(-.42,-.335,k),mix(.17,.135,k)),(mix(.005,.035,k),.0,mix(.075,.082,k)),38,2.8,(.125,.04,.085))
    return up
def hero():
    stage(); root,P,M,tex=load_band(T+'band98.png',straps=False); s=wrist_strap(mat('silicone','#15181D',.5,bump=[('noise',160,.12,.001)])); s.parent=root; sw=area((-2.5,-1,1.6),(0,0,.1),.35,0,(1,1,1),2); plane_=bpy.data.objects['floor']; plane_.location.z=.665
    O=Orb((0,1.6,.45),.62); O.pw=16
    def up(t):
        t0=t-51.4; k=ss(t0/8.6); root.rotation_euler=(math.radians(9),0,math.radians(mix(-62,-20,1-(1-k)**1.6))); root.location=(.47,0,.02); sw.location=(mix(-3,3.2,ss((t0-.4)/2.6)),-1.4,1.5); sw.rotation_euler=(Vector((.5,0,.1))-sw.location).to_track_quat('-Z','Y').to_euler(); sw.data.energy=60*math.sin(math.pi*ss((t0-.4)/2.6)); O.up(t,98,.5+.12*math.sin(t*.9),1); O.root.location=(.84,1.9,.22); cam((mix(.10,-.02,k),mix(-2.15,-2.45,k),mix(.78,.72,k)),(.02,0,.03),46,1.8,(.5,-.25,.15))
    return up
CUT=dict(night_wide=(0,4.6),desk_macro=(4.6,8.2),wake=(8.2,15),explode=(15,30),orb_wide=(30,37),orb_close=(36.4,44),score=(43.4,51.4),hero=(51.4,60))
if __name__=='__main__':
    name,pc,spp,out,fr=sys.argv[1:6]; TAG=out.strip('/').split('/')[-1]+name; bpy.ops.wm.read_factory_settings(use_empty=True); sc=setup(1920,1080,int(spp)); sc.render.resolution_percentage=int(pc); os.makedirs(S+'/'+out,exist_ok=True); t0=time.time(); up=globals()[name](); print('BUILT',name,round(time.time()-t0,1),flush=True)
    if fr=='track':
        import json; from bpy_extras.object_utils import world_to_camera_view as wc; J={}; a,b=CUT[name]
        def pt(v): q=wc(sc,sc.camera,v); return [round(q.x,4),round(1-q.y,4)]
        for f in range(round(a*30),round(b*30)):
            up(f/30); C.view_layer.update()
            if name=='explode': J[f]={k:pt(sum((bpy.data.objects[ns[-1] if k in ('pulse','sweat') else ns[0]].matrix_world@Vector(v) for v in bpy.data.objects[ns[-1] if k in ('pulse','sweat') else ns[0]].bound_box),Vector())/8) for k,(ns,_) in KEY.items()}
            else: J[f]=pt(bpy.data.objects['orb'].matrix_world.translation)
        json.dump(J,open(S+f'/track_{name}.json','w')); sys.exit()
    q=[int(x) for x in fr.split(',')]; fs=range(*q) if len(q)>1 else q
    for f in fs:
        p=f'{S}/{out}/{f:05d}.png'
        if os.path.exists(p): continue
        t=time.time(); up(f/30); sc.cycles.seed=0; sc.render.filepath=p+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.png',p); print('FRAME',name,f,round(time.time()-t,1),flush=True)
