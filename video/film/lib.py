import bpy, math, os
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S='/tmp/claude-0/s/523143759794/scratchpad'
GLB=S+'/kit/heartecho-video-kit/heartecho-band.glb'
F='/usr/share/fonts/opentype/inter/'
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def mat(name,col,rough=.5,metal=0,coat=0,sss=0,bump=None,emit=None,estr=0,spec=.5):
    m=bpy.data.materials.new(name); m.use_nodes=True
    n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(col) if isinstance(col,str) else col
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.12
    b.inputs['Specular IOR Level'].default_value=spec
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Scale'].default_value=.02
    if emit: b.inputs['Emission Color'].default_value=lin(emit); b.inputs['Emission Strength'].default_value=estr
    if bump:
        tc=n.new('ShaderNodeTexCoord'); prev=None
        for kind,scale,strength,dist in bump:
            if kind=='layers':
                t=n.new('ShaderNodeTexWave'); t.bands_direction='Z'; t.inputs['Scale'].default_value=scale
                t.inputs['Distortion'].default_value=.6; t.inputs['Detail Scale'].default_value=6; out='Fac'
            elif kind=='lines':
                t=n.new('ShaderNodeTexWave'); t.bands_direction='DIAGONAL'; t.inputs['Scale'].default_value=scale; out='Fac'
            else:
                t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=5; out='Fac'
            l.new(tc.outputs['Object'],t.inputs['Vector'])
            bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=strength; bp.inputs['Distance'].default_value=dist
            l.new(t.outputs[0] if out not in t.outputs else t.outputs[out],bp.inputs['Height'])
            if prev: l.new(prev.outputs[0],bp.inputs['Normal'])
            prev=bp
        l.new(prev.outputs[0],b.inputs['Normal'])
    return m
def screen_img(path,bpm,phase=0.,label='BPM',w=1080,h=640,col=(190,232,255)):
    im=Image.new('RGB',(w,h),(0,1,3)); d=ImageDraw.Draw(im)
    f=ImageFont.truetype(F+'Inter-SemiBold.otf',330); g=ImageFont.truetype(F+'Inter-Medium.otf',100)
    d.text((90,40),str(bpm),font=f,fill=col); tw=d.textlength(str(bpm),font=f)
    d.text((118+tw,262),label,font=g,fill=tuple(int(c*.7) for c in col))
    pts=[]
    for x in range(90,w-90,4):
        t=((x-90)/300-phase)%1
        y=math.exp(-((t-.3)/.022)**2)*110-math.exp(-((t-.36)/.025)**2)*40+math.exp(-((t-.6)/.05)**2)*22
        pts.append((x,555-y))
    d.line(pts,fill=(255,122,95),width=9,joint='curve')
    gl=im.filter(ImageFilter.GaussianBlur(9))
    Image.blend(im,Image.eval(gl,lambda v:min(255,int(v*1.5))),.3).save(path)
def img_emit(name,path,strength):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']
    t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path)
    b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Roughness'].default_value=.08
    l.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=strength
    return m,t
def plane(name,x0,x1,y0,y1,z,m):
    me=bpy.data.meshes.new(name); me.from_pydata([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[],[(0,1,2,3)])
    uv=me.uv_layers.new(); 
    for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[i].uv=c
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(m); return o
def strap(m,curl=1.0,L=1.15,width=.215):
    """two strap halves leaving the lugs and curling down round the wrist"""
    obs=[]
    for sgn in (1,-1):
        N=60; vs=[]; fs=[]; y,z,a=.262,.055,-.25
        prof=[(-1,-.6),(-.93,-1),(.93,-1),(1,-.6),(1,.6),(.93,1),(-.93,1),(-1,.6)]
        for i in range(N+1):
            s=i/N; th=.017
            ny,nz=-math.sin(a),math.cos(a)
            for px,pz in prof: vs.append((px*width/2,sgn*(y+ny*pz*th),z+nz*pz*th))
            y+=math.cos(a)*L/N; z+=math.sin(a)*L/N; a-=curl*(.075 if s<.35 else .05)
        k=len(prof)
        for i in range(N):
            for j in range(k):
                q=(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j); fs.append(q if sgn<0 else q[::-1])
        fs+= [tuple(range(k)),tuple(range(N*k,N*k+k))]
        me=bpy.data.meshes.new('strap'); me.from_pydata(vs,[],fs); me.materials.append(m)
        o=bpy.data.objects.new('strap_%d'%sgn,me); bpy.context.collection.objects.link(o)
        import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth=True
        me.set_sharp_from_angle(angle=.9); obs.append(o)
    return obs
def load_band(screen,straps=True,curl=1.):
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=GLB)
    new=[o for o in bpy.data.objects if o not in before]; P={o.name:o for o in new}
    root=bpy.data.objects.new('band',None); bpy.context.collection.objects.link(root)
    petg=[('layers',95,.16,.002),('noise',60,.08,.002)]
    M=dict(base=mat('pbase','#6B7A8F',.48,bump=petg),lid=mat('plid','#ECE7DF',.46,sss=.12,bump=[('noise',300,.05,.0008),('noise',90,.07,.0015)]),
      coral=mat('coral','#E07A5F',.4,emit='#FF6A48',estr=.15),deck=mat('deck','#E0A458',.5,bump=petg),
      pcb=mat('pcb','#0B1524',.32,coat=.6,bump=[('noise',140,.08,.001)]),blue=mat('bpcb','#123F94',.3,coat=.7,bump=[('noise',140,.08,.001)]),
      glass=mat('glass','#020305',.05,coat=1),steel=mat('steel','#C9CDD4',.24,1,bump=[('noise',220,.05,.001)]),
      foil=mat('foil','#B9BDC6',.33,.85,bump=[('noise',14,.25,.006)]),white=mat('white','#E4E0D8',.42,sss=.1),
      dht=mat('dht','#3F8FE0',.42),black=mat('black','#0C0D10',.45),perf=mat('perf','#B58A45',.45,bump=[('noise',90,.1,.001)]))
    pick=dict(base='base',lid='lid',lid_heartbeat_line='coral',deck='deck',oled='blue',oled_screen_glass='glass',xiao='pcb',xiao_metal='steel',
      battery='foil',battery_plug='white',pulse_sensor='black',pulse_sensor_chip='coral',gsr_board='blue',gsr_board_sockets='white',dht11='pcb',
      dht11_sensor='dht',power_switch='steel',power_switch_lever='coral',dot_board='perf',antenna='black',pad_a='steel',pad_b='steel',screw_a='steel',screw_b='steel')
    for nme,o in P.items():
        if nme in pick: o.data.materials.clear(); o.data.materials.append(M[pick[nme]])
        for p in o.data.polygons: p.use_smooth=True
        import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bm.to_mesh(o.data); bm.free()
        for p in o.data.polygons: p.use_smooth=True
        o.data.set_sharp_from_angle(angle=.6); o.parent=root
    sm,tex=img_emit('scr',screen,2.2); sm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.12; s=plane('screen',-.222,.032,-.0745,.0785,.2655,sm); s.parent=root; P['screen']=s
    if straps:
        for o in strap(mat('silicone','#15181D',.55,sss=.0,bump=[('noise',160,.12,.001)]),curl): o.parent=root; P[o.name]=o
    return root,P,M,tex
def area(loc,target,size,power,col,sy=None):
    d=bpy.data.lights.new('a','AREA'); d.energy=power; d.color=col; d.size=size
    if sy: d.shape='RECTANGLE'; d.size_y=sy
    o=bpy.data.objects.new('a',d); o.location=loc; bpy.context.collection.objects.link(o)
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def camera(loc,target,lens,f,focus=None):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.dof.use_dof=True; c.dof.aperture_fstop=f; c.dof.focus_distance=(Vector(focus or target)-Vector(loc)).length
    o=bpy.data.objects.new('c',c); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    bpy.context.collection.objects.link(o); bpy.context.scene.camera=o; return o
def setup(w=1920,h=1080,spp=48,world=(.002,.003,.006)):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.resolution_percentage=100
    c=sc.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.sample_clamp_indirect=4; c.caustics_reflective=c.caustics_refractive=False
    sc.render.use_persistent_data=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(*world,1); return sc
