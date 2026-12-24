"""real-looking electronics: circuit-board artwork plus small soldered components, built on top of the team's CAD parts"""
from world import *
from PIL import Image,ImageDraw,ImageFont,ImageFilter
PX=60                                                     # texture pixels per mm
def board_art(name,x0,x1,y0,y1,mask,trace,seed,texts=(),pads=(),grid=False):
    w,h=int((x1-x0)*100*PX),int((y1-y0)*100*PX); rnd=random.Random(seed); c=Image.new('RGB',(w,h),mask); m=Image.new('L',(w,h),0); z=Image.new('L',(w,h),90); d,dm,dz=ImageDraw.Draw(c),ImageDraw.Draw(m),ImageDraw.Draw(z)
    if grid:                                              # perfboard: copper ring round every hole
        s=int(2.54*PX/1.0*.5)
        for yy in range(s//2,h,s):
            for xx in range(s//2,w,s):
                r=int(s*.36); d.ellipse((xx-r,yy-r,xx+r,yy+r),fill=(214,140,84)); dm.ellipse((xx-r,yy-r,xx+r,yy+r),fill=255); dz.ellipse((xx-r,yy-r,xx+r,yy+r),fill=150); r=int(s*.17); d.ellipse((xx-r,yy-r,xx+r,yy+r),fill=(6,5,4)); dm.ellipse((xx-r,yy-r,xx+r,yy+r),fill=0); dz.ellipse((xx-r,yy-r,xx+r,yy+r),fill=0)
    else:
        g=int(.42*PX)
        for _ in range(int(w*h/(PX*PX)*.62)):             # traces with 45 degree bends, ending in vias
            x,y=rnd.randrange(0,w,g),rnd.randrange(0,h,g); a=rnd.choice((0,90,180,270)); lw=rnd.choice((7,8,8,14)); P=[(x,y)]
            for _ in range(rnd.randint(2,5)):
                L=g*rnd.randint(2,11); x+=L*math.cos(math.radians(a)); y+=L*math.sin(math.radians(a)); P.append((x,y)); a+=rnd.choice((45,-45))
            d.line(P,fill=trace,width=lw,joint='curve'); dz.line(P,fill=128,width=lw,joint='curve')
            for X,Y in (P[0],P[-1]):
                r=11; d.ellipse((X-r,Y-r,X+r,Y+r),fill=(200,160,84)); dm.ellipse((X-r,Y-r,X+r,Y+r),fill=255); dz.ellipse((X-r,Y-r,X+r,Y+r),fill=150); d.ellipse((X-4,Y-4,X+4,Y+4),fill=(8,8,8)); dz.ellipse((X-4,Y-4,X+4,Y+4),fill=20)
    T_=lambda x,y:((x-x0)*100*PX,(y1-y)*100*PX)
    for (px,py,pw,ph,rd) in pads:
        X,Y=T_(px,py); W,H=pw*50*PX,ph*50*PX; bx=(X-W,Y-H,X+W,Y+H); R=min(W,H) if rd else 4; d.rounded_rectangle(bx,R,fill=(224,178,92)); dm.rounded_rectangle(bx,R,fill=255); dz.rounded_rectangle(bx,R,fill=165)
        if rd: r=R*.45; d.ellipse((X-r,Y-r,X+r,Y+r),fill=(10,9,8)); dm.ellipse((X-r,Y-r,X+r,Y+r),fill=0); dz.ellipse((X-r,Y-r,X+r,Y+r),fill=0)
    for (tx,ty,s,mm) in texts:
        f=ImageFont.truetype(A+'font/outfit600.ttf',int(mm*PX)); X,Y=T_(tx,ty); d.text((X,Y),s,font=f,fill=(232,234,236),anchor='mm'); dz.text((X,Y),s,font=f,fill=135,anchor='mm')
    os.makedirs(T+'pcb',exist_ok=True); c.save(T+f'pcb/{name}_c.png'); m.save(T+f'pcb/{name}_m.png'); z.filter(ImageFilter.GaussianBlur(1.6)).save(T+f'pcb/{name}_h.png')
def bevel_into(m,r=.004):
    """rounds the razor-sharp CAD edges in the shading"""
    n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; bv=n.new('ShaderNodeBevel'); bv.samples=4; bv.inputs[0].default_value=r; k=b.inputs['Normal'].links
    if k:
        q=k[0].from_node
        while q.inputs['Normal'].links: q=q.inputs['Normal'].links[0].from_node
        l.new(bv.outputs[0],q.inputs['Normal'])
    else: l.new(bv.outputs[0],b.inputs['Normal'])
    return m
def board_mat(name,x0,x1,y0,y1,rough=.33):
    m=mat('b_'+name,'#FFFFFF',rough,coat=.35); n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/(x1-x0),1/(y1-y0),1); mp.inputs['Location'].default_value=(-x0/(x1-x0),-y0/(y1-y0),0); l.new(tc.outputs['Object'],mp.inputs[0]); t={}
    for k in 'cmh':
        q=n.new('ShaderNodeTexImage'); q.image=bpy.data.images.load(T+f'pcb/{name}_{k}.png'); q.extension='EXTEND'; l.new(mp.outputs[0],q.inputs[0]); t[k]=q
        if k!='c': q.image.colorspace_settings.name='Non-Color'
    l.new(t['c'].outputs[0],b.inputs['Base Color']); l.new(t['m'].outputs[0],b.inputs['Metallic']); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.0022; l.new(t['h'].outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return bevel_into(m,.003)
class Kit:
    def __init__(s):
        s.ic=bevel_into(mat('ic','#0D0E10',.42,bump=[('noise',500,.18,.0006)]),.002); s.tin=mat('tin','#D5D8DC',.20,1,bump=[('noise',260,.22,.0008)]); s.cap=bevel_into(mat('cap','#8A6A4A',.38),.002); s.res=bevel_into(mat('res','#101114',.3),.001); s.gold=mat('gold','#E3B45C',.22,1,bump=[('noise',300,.1,.0005)]); s.led=mat('led','#F6F4E4',.15,coat=1); s.wht=bevel_into(mat('jst','#ECE6D6',.42,sss=.08),.004); s.dark=mat('hole','#040405',.8); s.sil=mat('silk','#E8EAEC',.6)
    def b(s,par,x,y,z,sx,sy,sz,m,bev=.0012): o=box('p',(sx,sy,sz),(x,y,z+sz/2),m,bev); o.parent=par; return o
    def smd(s,par,x,y,z,rot=0,kind='cap'):
        a,b=(.010,.005) if not rot else (.005,.010); m=s.cap if kind=='cap' else s.res; s.b(par,x,y,z,a*.62,b,.0048 if kind=='cap' else .003,m,.0004)
        for g in (-1,1): s.b(par,x+(g*a*.42 if not rot else 0),y+(g*b*.42 if rot else 0),z,a*.24 if not rot else a*1.02,b*.24 if rot else b*1.02,.0052 if kind=='cap' else .0034,s.tin,.0006)
    def chip(s,par,x,y,z,sx,sy,n=8,text=None):
        s.b(par,x,y,z+.001,sx,sy,.008,s.ic)
        for i in range(n):
            u=(i+.5)/n-.5
            for g in (-1,1): s.b(par,x+u*sx*.9,y+g*(sy/2+.002),z,sx/n*.45,.007,.003,s.tin,.0005); s.b(par,x+g*(sx/2+.002),y+u*sy*.9,z,.007,sy/n*.45,.003,s.tin,.0005)
        dt=lathe('dot',[(0,.0092),(.0022,.0092)],s.sil,(x-sx*.36,y+sy*.36,z),12); dt.parent=par
    def pins(s,par,x,y,z,n,dx,dy,h=.012):
        for i in range(n):
            q=lathe('sj',[(0,h),(.0016,h*.98),(.0022,h*.55),(.0052,h*.14),(.0066,0)],s.tin,(x+dx*i,y+dy*i,z),14); q.parent=par
def set_mat(o,m): o.data.materials.clear(); o.data.materials.append(m)
def enrich(P,M):
    K=Kit(); g=.0254
    # XIAO: black board, gold castellated edge pads, shield can, USB-C, two buttons, passives
    x0,x1,y0,y1=.041,.264,-.044,.134; pads=[(x0+.030+g*i,yy,.017,.020,0) for i in range(7) for yy in (y0+.010,y1-.010)]
    if not os.path.exists(T+'pcb/xiao_h.png'): board_art('xiao',x0,x1,y0,y1,(16,17,20),(34,36,42),5,[(.058,.045,'XIAO',2.0),(.150,-.028,'ESP32-C3',1.3)],pads)
    set_mat(P['xiao'],board_mat('xiao',x0,x1,y0,y1)); can=mat('can','#C4C8CE',.27,1,bump=[('noise',420,.12,.0006),('noise',40,.10,.001)]); set_mat(P['xiao_metal'],bevel_into(can,.005)); tx=bpy.data.curves.new('esp','FONT'); tx.body='ESP32-C3'; tx.font=bpy.data.fonts.load(A+'font/outfit500.ttf'); tx.size=.022; tx.extrude=.0002; tx.materials.append(K.ic); to=link(bpy.data.objects.new('esp',tx)); to.parent=P['xiao']; mv=[v.co for v in P['xiao_metal'].data.vertices]; to.location=(.083,.052,max(v.z for v in mv if v.x<.15)+.0004)
    K.pins(P['xiao'],x0+.030,y0+.010,.161,7,g,0,.006); K.pins(P['xiao'],x0+.030,y1-.010,.161,7,g,0,.006)
    for i in range(6): K.smd(P['xiao'],.056,.000+.012*i,.161,0,'cap' if i%2 else 'res')
    for yy in (-.024,.114): K.b(P['xiao'],.236,yy,.161,.018,.014,.007,K.tin); q=lathe('btn',[(0,.0105),(.0040,.0105),(.0044,.007)],K.ic,(.236,yy,.161),20); q.parent=P['xiao']
    # DHT11 module: vented blue grille over a dark chamber
    x0,x1,y0,y1=-.058,.262,-.219,-.079
    if not os.path.exists(T+'pcb/dht_h.png'): board_art('dht',x0,x1,y0,y1,(14,24,48),(28,44,84),9,[(.03,-.095,'DHT11',2.2),(-.035,-.12,'+',2.4),(-.035,-.177,'-',2.4)],[(-.045,-.149+s*g,.017,.017,1) for s in (-1,0,1)])
    set_mat(P['dht11'],board_mat('dht',x0,x1,y0,y1)); K.pins(P['dht11'],-.045,-.149-g,.175,3,0,g,.016); [K.smd(P['dht11'],.012+.02*i,-.13,.175,1,'res' if i else 'cap') for i in range(3)]; K.chip(P['dht11'],.055,-.175,.175,.04,.035,4)
    s=P['dht11_sensor']; X0,X1,Y0,Y1,Z0,Z1=.104,.259,-.209,-.089,.175,.230; blue=bevel_into(mat('dhtb','#2C7FD0',.36,sss=.05,bump=[('noise',160,.10,.0008)]),.003); set_mat(s,K.dark)
    for v in s.data.vertices: v.co.x=mix_(v.co.x,X0,X1,.006); v.co.y=mix_(v.co.y,Y0,Y1,.006); v.co.z=Z0+(v.co.z-Z0)*.74
    s.data.update(); w=.007; nx,ny=8,5
    for i in range(nx+1): xx=X0+w/2+(X1-X0-w)*i/nx; K.b(s,xx,(Y0+Y1)/2,Z0 if i in (0,nx) else Z1-.016,w if i in (0,nx) else .0062,Y1-Y0,Z1-Z0 if i in (0,nx) else .016,blue,.0015)
    for j in range(ny+1): yy=Y0+w/2+(Y1-Y0-w)*j/ny; K.b(s,(X0+X1)/2,yy,Z0 if j in (0,ny) else Z1-.0165,X1-X0,w if j in (0,ny) else .0062,Z1-Z0 if j in (0,ny) else .016,blue,.0015)
    # pulse sensor: black board, clear optical window with green emitter
    x0,x1,y0,y1=-.235,-.078,-.104,.104
    if not os.path.exists(T+'pcb/pulse_h.png'): board_art('pulse',x0,x1,y0,y1,(12,13,16),(30,32,38),12,[],[(-.156+s*g,-.09,.016,.016,1) for s in (-1.5,-.5,.5,1.5)])
    set_mat(P['pulse_sensor'],board_mat('pulse',x0,x1,y0,y1)); set_mat(P['pulse_sensor_chip'],bevel_into(mat('optic','#0A0C0E',.08,coat=1),.003))
    gl=mat('green','#0B3B1C',.1,emit='#1CFF6A',estr=0); q=P['pulse_sensor_chip']; o1=K.b(q,-.1555,.013,.0016,.017,.013,.0014,gl,.0005); o2=K.b(q,-.1555,-.012,.0016,.017,.016,.0014,mat('photod','#1A1420',.06,coat=1),.0005); fr=[K.b(q,-.1555,yy,.0014,.028,.0015,.0016,K.gold,.0003) for yy in (.0235,.0015,-.0235)]
    for i in range(5): K.smd(P['pulse_sensor'],-.205+.0*i,-.06+.028*i,.0145-.001,1,'cap' if i%2 else 'res')
    for i in range(4): K.smd(P['pulse_sensor'],-.106,-.05+.03*i,.0135,1,'res')
    for sx in (-.195,): K.chip(P['pulse_sensor'],-.196,.075,.0105,.024,.024,3)
    # GSR amplifier board
    x0,x1,y0,y1=-.262,-.062,-.219,.181
    if not os.path.exists(T+'pcb/gsr_h.png'): board_art('gsr',x0,x1,y0,y1,(14,58,140),(30,84,176),21,[(-.09,.03,'GSR',3.0),(-.23,-.05,'v1.2',1.5)],[(-.245,yy,.026,.026,1) for yy in (-.2,.16)]+[(-.08,yy,.026,.026,1) for yy in (-.2,.16)])
    set_mat(P['gsr_board'],board_mat('gsr',x0,x1,y0,y1)); set_mat(P['gsr_board_sockets'],K.wht); [K.b(P['gsr_board_sockets'],-.162,yy,.166,.076,.030,.0046,K.dark,.0005) for yy in (-.170,.131)]; [K.b(P['gsr_board_sockets'],-.162+.02*(i-1.5),yy,.168,.004,.004,.0035,K.gold,.0004) for yy in (-.170,.131) for i in range(4)]; K.chip(P['gsr_board'],-.165,.0,.096,.05,.04,7); [K.smd(P['gsr_board'],-.235+.022*(i%3),.05+.02*(i//3),.096,i%2,'cap' if i%3 else 'res') for i in range(9)]; tp=K.b(P['gsr_board'],-.10,-.05,.096,.045,.045,.04,bevel_into(mat('trim','#1E63C8',.4),.004)); q=lathe('screw',[(0,.0405),(.009,.0405),(.0095,.038)],K.gold,(-.10,-.05,.0975),24); q.parent=P['gsr_board']
    # perfboard
    x0,x1,y0,y1=-.083,.019,.091,.219
    if not os.path.exists(T+'pcb/dot_h.png'): board_art('dot',x0,x1,y0,y1,(150,104,48),(0,0,0),3,grid=True)
    set_mat(P['dot_board'],board_mat('dot',x0,x1,y0,y1,.5)); K.pins(P['dot_board'],-.074,.116,.135,4,g,0,.014)
    # LiPo pouch: crinkled foil, printed label, orange tape
    im=Image.new('RGB',(1220,1480),(178,182,190)); d=ImageDraw.Draw(im); f=lambda s,w=600: ImageFont.truetype(A+f'font/outfit{w}.ttf',s); d.rectangle((0,0,1220,120),fill=(196,120,30)); d.text((110,300),'LI-PO',font=f(190),fill=(28,30,36)); d.text((110,520),'3.7 V',font=f(150,500),fill=(28,30,36)); d.line((110,730,1110,730),fill=(40,42,48),width=6); d.text((110,770),'RECHARGEABLE CELL',font=f(62,400),fill=(40,42,48)); d.text((110,860),'Do not bend or puncture',font=f(56,400),fill=(150,30,30)); [d.rectangle((110+i*17,1080,110+i*17+random.Random(i).randint(3,12),1300),fill=(30,32,38)) for i in range(38)]; im.save(T+'pcb/bat.png')
    bm_=mat('bat','#FFFFFF',.34,.45,bump=[('noise',11,.55,.006),('noise',46,.35,.002)]); n=bm_.node_tree.nodes; l=bm_.node_tree.links; tc=n['Texture Coordinate']; mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/.305,1/.37,1); mp.inputs['Location'].default_value=(.044/.305,.207/.37,0); ti=n.new('ShaderNodeTexImage'); ti.image=bpy.data.images.load(T+'pcb/bat.png'); ti.extension='EXTEND'; l.new(tc.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],ti.inputs[0]); l.new(ti.outputs[0],n['Principled BSDF'].inputs['Base Color']); set_mat(P['battery'],bevel_into(bm_,.008)); set_mat(P['battery_plug'],K.wht)
    # turned stainless pads and screws, printed plastics
    ring=mat('turned','#CDD0D5',.22,1); n=ring.node_tree.nodes; l=ring.node_tree.links; tc=n.new('ShaderNodeTexCoord'); wv=n.new('ShaderNodeTexWave'); wv.wave_type='RINGS'; wv.rings_direction='Z'; wv.inputs['Scale'].default_value=190; wv.inputs['Distortion'].default_value=1.; bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.16; bp.inputs['Distance'].default_value=.0006; mp=n.new('ShaderNodeMapping'); l.new(tc.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],wv.inputs[0]); l.new(wv.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],n['Principled BSDF'].inputs['Normal'])
    for nme,cy in (('pad_a',.155),('pad_b',-.155)): m=ring.copy(); m.node_tree.nodes['Mapping'].inputs['Location'].default_value=(.156,-cy,0); set_mat(P[nme],m)
    def printed(nm,col,rg,s=0):
        m=mat(nm,col,rg,sss=s,bump=[('layers',160,.10,.0010),('noise',260,.10,.0007),('noise',22,.06,.0015)]); b=m.node_tree.nodes['Principled BSDF']; t=m.node_tree.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=9; t.inputs['Detail'].default_value=8; r=m.node_tree.nodes.new('ShaderNodeMapRange'); r.inputs[3].default_value=rg-.10; r.inputs[4].default_value=rg+.12; m.node_tree.links.new(t.outputs[0],r.inputs[0]); m.node_tree.links.new(r.outputs[0],b.inputs['Roughness']); return bevel_into(m,.005)
    set_mat(P['base'],printed('pbase2','#5F6E84',.45)); set_mat(P['deck'],printed('pdeck2','#D98F3C',.47,.05)); set_mat(P['lid'],printed('plid2','#ECE7DF',.43,.10)); return dict(kit=K,green=gl)
def mix_(v,a,b,e): return max(a+e,min(b-e,v))
def hdri(st=.35,rot=0.,name='studio_small_09'):
    w=C.scene.world; n=w.node_tree.nodes; l=w.node_tree.links; e=n.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(A+f'hdri/{name}.hdr'); tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,rot); l.new(tc.outputs['Generated'],mp.inputs[0]); l.new(mp.outputs[0],e.inputs[0]); lp=n.new('ShaderNodeLightPath'); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); l.new(e.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(0,0,0,1); l.new(mx.outputs[2],n['Background'].inputs[0]); n['Background'].inputs[1].default_value=st
