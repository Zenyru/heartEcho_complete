from lib import *
import glob, random, bmesh, numpy as np
from mathutils import Quaternion, noise
A=S+'/assets/'; T=S+'/tex/'; C=bpy.context
HUM=glob.glob(A+'human/*/*.blend')[0]
def link(o): C.collection.objects.link(o); return o
def pbr(name,tex,scale=1.,tint=None,rough=None,nstr=1.,coord='Object',rot=0,sheen=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']
    tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; mp.inputs['Rotation'].default_value=(0,0,rot); l.new(tc.outputs[coord],mp.inputs[0])
    def im(k,cs):
        t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(A+f'tex/{tex}_{k}.jpg'); t.image.colorspace_settings.name=cs
        if coord=='Object': t.projection='BOX'; t.projection_blend=.3
        l.new(mp.outputs[0],t.inputs[0]); return t
    d=im('Diffuse','sRGB'); src=d.outputs[0]
    if tint:
        mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; l.new(src,mx.inputs[6]); mx.inputs[7].default_value=tint; src=mx.outputs[2]
    l.new(src,b.inputs['Base Color'])
    if rough is None: l.new(im('Rough','Non-Color').outputs[0],b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value=rough
    nm=n.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=nstr; l.new(im('nor_gl','Non-Color').outputs[0],nm.inputs[1]); l.new(nm.outputs[0],b.inputs['Normal'])
    if sheen: b.inputs['Sheen Weight'].default_value=sheen
    return m
def box(name,size,loc,m,bev=.003,rot=(0,0,0)):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=Vector((v.co.x*size[0],v.co.y*size[1],v.co.z*size[2]))
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=3,profile=.5,affect='EDGES')
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for p in me.polygons: p.use_smooth=True
    me.set_sharp_from_angle(angle=.7); o=link(bpy.data.objects.new(name,me)); o.location=loc; o.rotation_euler=rot; return o
def rslab(name,w,h,t,r,m,seg=10):
    """rounded-rectangle slab, like a phone or a laptop shell"""
    pts=[]
    for cx,cy,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(seg+1): a=math.radians(a0+90*i/seg); pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    bm=bmesh.new(); f=bm.faces.new([bm.verts.new((x,y,-t/2)) for x,y in pts]); e=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,verts=[v for v in e['geom'] if isinstance(v,bmesh.types.BMVert)],vec=(0,0,t))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); ed=[x for x in bm.edges if len(x.link_faces)==2 and x.calc_face_angle()>1.2]; bmesh.ops.bevel(bm,geom=ed,offset=t*.22,segments=3,profile=.5,affect='EDGES')
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for p in me.polygons: p.use_smooth=True
    me.set_sharp_from_angle(angle=.7); return link(bpy.data.objects.new(name,me))
def lathe(name,prof,m,loc,seg=48):
    vs=[(r*math.cos(2*math.pi*j/seg),r*math.sin(2*math.pi*j/seg),z) for r,z in prof for j in range(seg)]
    fs=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(len(prof)-1) for j in range(seg)]
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); me.materials.append(m)
    for p in me.polygons: p.use_smooth=True
    me.set_sharp_from_angle(angle=.8); o=link(bpy.data.objects.new(name,me)); o.location=loc; return o
def prop(nm,keep=None):
    b4=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=A+f'{nm}/{nm}.gltf'); r={o.name:o for o in bpy.data.objects if o not in b4}
    if keep is not None:
        for k,o in list(r.items()):
            if o.type=='MESH' and not any(x in k for x in keep): bpy.data.objects.remove(o); del r[k]
    e=link(bpy.data.objects.new(nm+'_root',None))
    for o in r.values():
        if o.parent is None: o.parent=e
    return e,r
def screen(name,w,h,path,strength,parent,z):
    m,t=img_emit(name,path,strength); o=plane(name,-w/2,w/2,-h/2,h/2,z,m); o.parent=parent; return o,m,t
def human(objs,bake=False):
    with bpy.data.libraries.load(HUM) as (a,b): b.objects=objs
    for o in b.objects:
        link(o)
        if bake:
            for m in o.modifiers: m.levels=m.render_levels=min(3,m.total_levels)
            C.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(C.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me
        o.modifiers.clear()
    C.view_layer.update()
    return b.objects

def tidy(r):
    """the pen set arrives as a floating row: stand the pens in the cup, lay the eraser and the old pencil on the desk"""
    from mathutils import Matrix as X, Vector as V
    C.view_layer.update(); z0=-.0737; cup=V((.0968,0,z0))
    put={'pen_blue':(20,15,1),'pen_red':(95,13,-1),'pen_fancy':(165,17,1),'pencil_new_a':(235,14,-1),'pencil_new_b':(310,18,-1),'pencil_used':(350,16,-1)}
    for k,o in r.items():
        if o.type!='MESH' or 'pencilcup' in k: continue
        P=[o.matrix_world@v.co for v in o.data.vertices]; lo=V([min(p[i] for p in P) for i in range(3)]); hi=V([max(p[i] for p in P) for i in range(3)]); mid=(lo+hi)/2; h=(hi.x-lo.x)/2
        n=k.replace('stationery_supplies_','')
        if n in put:
            a,t,s=put[n]; a=math.radians(a)
            M=X.Translation(cup)@X.Rotation(a,4,'Z')@X.Translation((-.019,.007,.008))@X.Rotation(math.radians(t),4,'Y')@X.Translation((0,0,h))@X.Rotation(math.radians(-90*s),4,'Y')@X.Translation(-mid)
        else:
            q=(-.0,.078,.7) if 'eraser' in n else (-.06,.02,.25)
            M=X.Translation((q[0],q[1],z0+(hi.z-lo.z)/2))@X.Rotation(q[2],4,'Z')@X.Translation(-mid)
        o.matrix_world=M@o.matrix_world

def desk_room(calm=0.):
    """desk top is z=0; student sits at -y looking to +y; the window is at +y"""
    R={}
    wood=pbr('desk','wood_table_001',1.1,rough=None); box('desk',(1.9,.86,.036),(0,.1,-.018),wood,.004)
    wall=pbr('wall','painted_plaster_wall',.6,tint=(.30,.32,.40,1))
    box('wl',(2.2,.1,3),(-2.05,1.0,.6),wall,0); box('wr',(2.2,.1,3),(2.15,1.0,.6),wall,0); box('wb',(2.0,.1,1.0),(.05,1.0,-.44),wall,0); box('wt',(2.0,.1,.8),(.05,1.0,1.55),wall,0)
    fr=mat('frame','#15171C',.4); 
    for x in (-.95,.06,1.05): box('fr',(.035,.07,1.12),(x,.98,.6),fr,.004)
    for z in (.06,1.14): box('fr',(2.0,.07,.035),(.05,.98,z),fr,.004)
    # night city, far enough away to melt into bokeh
    random.seed(11)
    cm=[]
    for i in range(4):
        m,t=img_emit('city%d'%i,T+f'city{i}.png',3.2); t.interpolation='Closest'; cm.append(m)
    for i in range(46):
        d=random.uniform(28,75); x=random.uniform(-.75,.75)*d; w=random.uniform(3,7); h=random.uniform(6,22)*(d/45); 
        me=bpy.data.meshes.new('b'); me.from_pydata([(x,d,-12),(x+w,d,-12),(x+w,d,h-9),(x,d,h-9)],[],[(0,1,2,3)]); uv=me.uv_layers.new(); s=random.random()
        for k,c in enumerate([(s,0),(s+w/8,0),(s+w/8,h/16),(s,h/16)]): uv.data[k].uv=c
        me.materials.append(random.choice(cm)); link(bpy.data.objects.new('b',me))
    for i in range(70):
        c=random.choice([(1,.35,.2),(1,.7,.35),(.35,.6,1),(1,.2,.55),(.3,1,.8)]); m=mat('pt%d'%i,(0,0,0,1)); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=random.uniform(15,60)
        d=random.uniform(18,60); me=bpy.data.meshes.new('pt'); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=d*.0022); bm.to_mesh(me); bm.free(); me.materials.append(m); o=link(bpy.data.objects.new('pt',me)); o.location=(random.uniform(-.7,.7)*d,d,random.uniform(-.13,.16)*d)
    sk=bpy.data.materials.new('sky'); sk.use_nodes=True; n=sk.node_tree.nodes; l=sk.node_tree.links; n.clear(); ou=n.new('ShaderNodeOutputMaterial'); e=n.new('ShaderNodeEmission'); tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-12; mr.inputs[2].default_value=32; cr=n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(1,.36,.13,1); cr.color_ramp.elements[1].color=(.10,.20,.55,1); q=cr.color_ramp.elements.new(.45); q.color=(.75,.34,.42,1); l.new(tc.outputs['Object'],sp.inputs[0]); l.new(sp.outputs[2],mr.inputs[0]); l.new(mr.outputs[0],cr.inputs[0]); l.new(cr.outputs[0],e.inputs[0]); l.new(e.outputs[0],ou.inputs[0]); e.inputs[1].default_value=.012; R['sky']=e
    me=bpy.data.meshes.new('sky'); me.from_pydata([(-120,90,-60),(120,90,-60),(120,90,80),(-120,90,80)],[],[(0,1,2,3)]); me.materials.append(sk); link(bpy.data.objects.new('sky',me))
    # modern laptop
    alu=mat('alu','#8D9199',.32,1,bump=[('noise',900,.03,.0002)]); key=mat('key','#0D0E11',.5)
    L=link(bpy.data.objects.new('lap',None)); L.location=(0,.26,.009); R['lap']=L
    b=rslab('lbase',.325,.225,.014,.014,alu); b.parent=L
    for r in range(5):
        for c in range(14):
            k=box('key',(.0185,.0165,.003),(-.1415+c*.0218,.074-r*.0195,.0078),key,.0012); k.parent=L
    tp=rslab('tp',.12,.07,.0006,.006,mat('tp','#7C8088',.25,1)); tp.location=(0,-.07,.0073); tp.parent=L
    H=link(bpy.data.objects.new('hinge',None)); H.parent=L; H.location=(0,.112,.006); H.rotation_euler.x=math.radians(-19)
    ld=rslab('llid',.325,.215,.006,.012,alu); ld.parent=H; ld.location=(0,.003,.109); ld.rotation_euler.x=math.radians(90)
    bz=rslab('bz',.319,.209,.0008,.010,mat('bz','#050507',.15)); bz.parent=ld; bz.location.z=.0033
    R['lscreen'],R['lmat'],_=screen('lscreen',.306,.191,T+'laptop.png',2.6,ld,.0039)
    # lamp
    e,r=prop('desk_lamp_arm_01'); e.location=(-.62,.42,.09); e.rotation_euler.z=math.radians(-62); e.scale=(.72,)*3; R['lamp']=e
    blk=mat('lampblk','#101114',.35,.4)
    # books, papers, plant, mug, stationery
    e,r=prop('book_encyclopedia_set_01',keep=['book0%d'%i for i in range(1,8)]); e.location=(.60,.40,0); e.rotation_euler.z=math.radians(-8)
    cols=[(.05,.08,.16,1),(.55,.13,.08,1),(.75,.7,.6,1),(.06,.2,.2,1),(.12,.12,.14,1),(.5,.3,.08,1),(.16,.1,.3,1)]
    for i,o in enumerate(x for x in r.values() if x.type=='MESH'):
        for s in o.material_slots:
            s.material=s.material.copy(); nt=s.material.node_tree; bs=nt.nodes['Principled BSDF']; k=bs.inputs['Base Color'].links
            if k:
                hs=nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Hue'].default_value=(.5+i*.17)%1; hs.inputs['Saturation'].default_value=.55; hs.inputs['Value'].default_value=.6; src=k[0].from_socket; nt.links.new(src,hs.inputs['Color']); nt.links.new(hs.outputs[0],bs.inputs['Base Color'])
    e,r=prop('potted_plant_04'); e.location=(-.40,.40,0); e.scale=(.8,)*3
    e,r=prop('stationery_supplies'); tidy(r); e.location=(.44,.28,.0745); e.rotation_euler.z=.5
    for i,(x,y,a,t) in enumerate(((-.36,.06,.22,'p1.png'),(-.27,-.07,-.12,'p2.png'),(.34,-.02,-.3,'p1.png'),(.42,.08,.14,'p2.png'),(-.52,.12,.5,'p2.png'))):
        me=bpy.data.meshes.new('paper'); N=12; vs=[((u/N-.5)*.21,(v/N-.5)*.297,.0012+i*.0009+.004*max(0,(u/N-.75))**2*30+.0012*math.sin(v*.9+i)*(u/N)) for v in range(N+1) for u in range(N+1)]
        me.from_pydata(vs,[],[(v*(N+1)+u,v*(N+1)+u+1,(v+1)*(N+1)+u+1,(v+1)*(N+1)+u) for v in range(N) for u in range(N)]); uv=me.uv_layers.new()
        for lp in me.loops: q=lp.vertex_index; uv.data[lp.index].uv=((q%(N+1))/N,(q//(N+1))/N)
        m=mat('paper%d'%i,'#FFFFFF',.8); t_=m.node_tree.nodes.new('ShaderNodeTexImage'); t_.image=bpy.data.images.load(T+t); m.node_tree.links.new(t_.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
        me.materials.append(m); o=link(bpy.data.objects.new('paper%d'%i,me)); o.location=(x,y,0); o.rotation_euler.z=a
    cer=mat('ceramic','#1B2733',.25,coat=.6,bump=[('noise',60,.05,.0006)]); lathe('mug',[(0,.004),(.030,.004),(.036,0),(.040,.004),(.041,.09),(.0395,.093),(.037,.09),(.036,.012),(0,.010)],cer,(.27,.16,0)); lathe('coffee',[(0,.074),(.0368,.074)],mat('coffee','#1A0B05',.06,coat=1),(.27,.16,0))
    return R

def phone(tex,strength=2.):
    e=link(bpy.data.objects.new('phone',None)); b=rslab('pbody',.0745,.158,.0082,.0125,mat('titan','#3A3D44',.3,1)); b.parent=e
    g=rslab('pglass',.0725,.156,.0006,.0118,mat('pg','#020204',.05,coat=1)); g.parent=e; g.location.z=.0041
    s,m,t=screen('pscreen',.0685,.1484,T+tex,strength,e,.00455); return e,m,t

def wrist_strap(m,width=.215):
    """closed strap in band units (1 = 100 mm) hugging an oval wrist under the case"""
    P=[]
    for i in range(97):
        a=math.radians(28)-(math.radians(236))*i/96; P.append((.335*math.cos(a),-.215+.262*math.sin(a)))
    P=[(.262,.075),(.292,.045),(.318,-.01)]+P[4:-4]+[(-.318,-.01),(-.292,.045),(-.262,.075)]
    prof=[(-1,-.5),(-.94,-1),(.94,-1),(1,-.5),(1,.5),(.94,1),(-.94,1),(-1,.5)]; k=8; vs=[]
    for i,(y,z) in enumerate(P):
        a=P[max(0,i-1)]; b=P[min(len(P)-1,i+1)]; ty,tz=b[0]-a[0],b[1]-a[1]; L=math.hypot(ty,tz); ny,nz=-tz/L,ty/L
        for px,pz in prof: vs.append((px*width/2,y+ny*pz*.015,z+nz*pz*.015))
    n=len(P); fs=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)]
    me=bpy.data.meshes.new('ws'); me.from_pydata(vs,[],fs); me.materials.append(m); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    me.set_sharp_from_angle(angle=.9); return link(bpy.data.objects.new('wstrap',me))

def skin():
    m=mat('skin',(.40,.205,.125,1),.47,sss=.22,bump=[('noise',900,.12,.0004),('noise',240,.10,.0006)]); n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']
    b.inputs['Subsurface Radius'].default_value=(1,.35,.18); b.inputs['Subsurface Scale'].default_value=.006
    t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=38; t.inputs['Detail'].default_value=6; r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.33,.15,.09,1); r.color_ramp.elements[1].color=(.47,.255,.16,1); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.68
    l.new(n['Texture Coordinate'].outputs['Object'],t.inputs[0]); l.new(t.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Base Color']); return m
def hoodie_mat(): return pbr('hoodie','knitted_fleece',7,tint=(.16,.19,.27,1),rough=.92,nstr=1.2,sheen=.35)

def wrist(root,scr,tilt=0):
    """left hand lying on the desk with the band on. root empty = band origin (bottom centre of the case), in metres"""
    h=human(['Hand  - Realistic'],True)[0]; co=[h.matrix_world@v.co for v in h.data.vertices]; cx,topy,zc=1.407,-.0125,.382
    for v,c in zip(h.data.vertices,co): v.co=(zc-c.z,-(c.x-cx),topy-c.y)   # fingers +x, thumb toward the viewer, back of hand up
    h.matrix_world=Matrix(); h.parent=root; h.data.materials.clear(); h.data.materials.append(skin())
    bm=bmesh.new(); bm.from_mesh(h.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(h.data); bm.free()
    for p in h.data.polygons: p.use_smooth=True
    sd=h.modifiers.new('s','SUBSURF'); sd.levels=sd.render_levels=1
    # sleeve: ribbed cuff then loose folds
    N,Kk=70,72; vs=[]
    for i in range(N+1):
        x=-.036-.34*i/N; base=(.0385,.0305) if i<9 else (.041+.013*min(1,(i-9)/22),.033+.013*min(1,(i-9)/22)); 
        for j in range(Kk):
            a=2*math.pi*j/Kk; rib=.0007*math.cos(a*18) if i<9 else 0
            w=0 if i<9 else (.0050*noise.noise(Vector((x*42,math.cos(a)*1.3,math.sin(a)*1.3)))+.0032*noise.noise(Vector((x*95+a,math.cos(a)*2,math.sin(a)*2+5))))*min(1,(i-8)/6)
            s=1-.10*max(0,1-i/1.5); vs.append((x,(base[0]*s+rib+w)*math.cos(a),-.0225+(base[1]*s+rib+w)*math.sin(a)))
    fs=[(i*Kk+j,i*Kk+(j+1)%Kk,(i+1)*Kk+(j+1)%Kk,(i+1)*Kk+j) for i in range(N) for j in range(Kk)]
    me=bpy.data.meshes.new('sleeve'); me.from_pydata(vs,[],fs); me.materials.append(hoodie_mat()); o=link(bpy.data.objects.new('sleeve',me)); o.parent=root
    for p in me.polygons: p.use_smooth=True
    so=o.modifiers.new('t','SOLIDIFY'); so.thickness=.0022; so.offset=-1
    b,P,M,tex=load_band(scr,straps=False); b.scale=(.1,)*3; b.parent=root
    s=wrist_strap(mat('silicone','#15181D',.55,bump=[('noise',160,.12,.001)])); s.parent=b
    return h,o,b,P,M,tex

def student():
    """hooded student, seated, from behind. returns pose(k): k=0 head in hands, k=1 upright and relaxed"""
    o=human(['GEO-body_male_realistic'])[0]; xs=[(o.matrix_world@v.co).x for v in o.data.vertices]; cx=(min(xs)+max(xs))/2
    for v in o.data.vertices: c=o.matrix_world@v.co; v.co=(-(c.x-cx),-c.y,c.z)      # now faces +y
    o.matrix_world=Matrix(); C.view_layer.update()
    ar=bpy.data.armatures.new('rig'); rig=link(bpy.data.objects.new('rig',ar)); C.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='EDIT'); E=ar.edit_bones
    def bone(n,a,b,p=None):
        e=E.new(n); e.head=a; e.tail=b
        if p: e.parent=E[p]
    bone('hip',(0,-.0,.90),(0,-.0,1.02)); bone('sp1',(0,-.0,1.02),(0,-.01,1.20),'hip'); bone('sp2',(0,-.01,1.20),(0,-.02,1.40),'sp1'); bone('neck',(0,-.02,1.40),(0,.02,1.50),'sp2'); bone('head',(0,.02,1.50),(0,.03,1.69),'neck')
    for s,n in ((1,'L'),(-1,'R')):
        bone('ua'+n,(s*.175,-.01,1.365),(s*.295,-.01,1.10),'sp2'); bone('fa'+n,(s*.295,-.01,1.10),(s*.395,.05,.86),'ua'+n); bone('ha'+n,(s*.395,.05,.86),(s*.43,.08,.68),'fa'+n)
        bone('th'+n,(s*.09,0,.88),(s*.13,.02,.48),'hip'); bone('sh'+n,(s*.13,.02,.48),(s*.15,-.02,.08),'th'+n)
    bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); rig.select_set(True); C.view_layer.objects.active=rig; bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    w=o.copy(); w.data=o.data.copy(); link(w); bm=bmesh.new(); bm.from_mesh(w.data); gone=[v for v in bm.verts if v.co.z<.80 and abs(v.co.x)<.3 or v.co.z>1.475 or (abs(v.co.x)>.30 and v.co.z<.875)]
    bmesh.ops.delete(bm,geom=gone,context='VERTS'); bm.normal_update()
    for _ in range(9): bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.normal_update()
    for v in bm.verts:
        lim=abs(v.co.x)>.21; v.co+=v.normal*((.016 if lim else .030)+.012*noise.noise(v.co*9)+.006*noise.noise(v.co*22))
    bm.to_mesh(w.data); bm.free(); w.data.materials.clear(); hm=hoodie_mat(); w.data.materials.append(hm)
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if .86<v.co.z<1.43 and not (abs(v.co.x)>.30 and v.co.z<.935)],context='VERTS'); bm.to_mesh(o.data); bm.free()      # no skin under the hoodie, so none can poke through
    for ob in (o,w):
        for p in ob.data.polygons: p.use_smooth=True
        s=ob.modifiers.new('s','SUBSURF'); s.levels=0; s.render_levels=1 if ob is o else 2
    dt=bpy.data.textures.new('fold','CLOUDS'); dt.noise_scale=.07; d=w.modifiers.new('fold','DISPLACE'); d.texture=dt; d.strength=.016; d.mid_level=.5
    o.data.materials.clear(); o.data.materials.append(skin())
    # hood
    vs=[];N,K=26,48; cen=Vector((0,-.025,1.575))
    for i in range(N+1):
        t=math.pi*(.0+.80*i/N)      # axis points backwards/up: opening faces +y (front) and down
        for j in range(K):
            a=2*math.pi*j/K; q=Vector((math.sin(t)*math.cos(a)*.118,-math.cos(t)*.150,math.sin(t)*math.sin(a)*.142)); q+=q.normalized()*(.011*noise.noise(q*15)+.005*noise.noise(q*34))
            if q.z<-.05: q.x*=1+(-q.z-.05)*3.2; q.y-=(-q.z-.05)*.25
            vs.append(cen+q)
    me=bpy.data.meshes.new('hood'); me.from_pydata(vs,[],[(i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j) for i in range(N) for j in range(K)]); me.materials.append(hm); hd=link(bpy.data.objects.new('hood',me))
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    g1=hd.vertex_groups.new(name='head'); g2=hd.vertex_groups.new(name='sp2')
    for v in me.vertices: k=min(1,max(0,(v.co.z-1.43)/.09)); g1.add([v.index],k,'REPLACE'); g2.add([v.index],1-k,'REPLACE')
    hd.modifiers.new('a','ARMATURE').object=rig; so=hd.modifiers.new('t','SOLIDIFY'); so.thickness=.006; s=hd.modifiers.new('s','SUBSURF'); s.render_levels=1; hd.parent=rig
    rig.location=(0,-.44,-1.13); pb=rig.pose.bones
    def aim(n,d,roll=0):
        b=pb[n]; C.view_layer.update(); M_=b.matrix.copy(); q=(M_.to_3x3()@Vector((0,1,0))).rotation_difference(Vector(d).normalized()); b.matrix=Matrix.Translation(M_.translation)@(q.to_matrix().to_4x4())@M_.to_3x3().to_4x4()
    def pose(k,breath=0.):
        for b in pb: b.matrix_basis=Matrix()
        L=lambda a,b: Vector(a).lerp(Vector(b),k)
        aim('hip',L((0,.18,1),(0,-.02,1))); aim('sp1',L((0,.42,1),(0,.04,1))); aim('sp2',L((0,.62,1),(0,.12+.01*breath,1))); aim('neck',L((0,.95,.8),(0,.30,1))); aim('head',L((0,.62,.8),(0,.10,1)))
        pb['sp2'].scale=(1+.012*breath,)*3
        for s,n in ((1,'L'),(-1,'R')):
            aim('ua'+n,L((s*.12,.95,-.75),(s*.22,.42,-1))); aim('fa'+n,L((-s*.52,.05,.95),(-s*.16,1,-.12))); aim('ha'+n,L((-s*.35,-.15,1),(-s*.10,1,-.10))); aim('th'+n,(s*.16,1,-.02)); aim('sh'+n,(0,.05,-1))
        C.view_layer.update()
    pose(0); return rig,pose
