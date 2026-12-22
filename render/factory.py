"""The mill at true scale. Here 1 unit = 10 cm, so an expeller is 26 units (2.6 m) long and people look from about z=16."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from scenes import *
from mathutils import Euler
def worn(name,color,rough=.45,metal=0,dirt=.8,chips=.5,ao=2.2,streak=.28):
    """machine paint that has worked for years: grease in the corners, runs, dust on top, bare metal on the edges"""
    m,t,b=node_mat(name)
    if t is None: return m
    N,L=t.nodes,t.links
    def n(k,**i):
        x=N.new('ShaderNode'+k)
        for a,v in i.items(): x.inputs[int(a[1:]) if a[0]=='_' else a.replace('_',' ')].default_value=v
        return x
    def math_(op,a,c=None,clamp=True):
        x=N.new('ShaderNodeMath'); x.operation=op; x.use_clamp=clamp
        for i,v in enumerate((a,c)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: L.new(v,x.inputs[i])
        return x.outputs[0]
    def mix(f,a,c):
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(f,x.inputs[0])
        for i,v in((6,a),(7,c)):
            if isinstance(v,tuple): x.inputs[i].default_value=(*v,1)
            else: L.new(v,x.inputs[i])
        return x.outputs[2]
    geo=N.new('ShaderNodeNewGeometry'); pos=geo.outputs['Position']
    def noise_(sc,stretch=(1,1,1),det=6):
        mp=n('Mapping'); mp.inputs['Scale'].default_value=stretch; L.new(pos,mp.inputs[0]); x=n('TexNoise',Scale=sc,Detail=det,Roughness=.62); L.new(mp.outputs[0],x.inputs['Vector']); return x.outputs[0]
    def ramp(v,a,c):
        r=N.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value=a; r.inputs[2].default_value=c; L.new(v,r.inputs[0]); return r.outputs[0]
    big=noise_(.22); fine=noise_(2.4); run=noise_(1.1,(1,1,.10))
    col=mix(math_('MULTIPLY',ramp(big,.35,.65),.75),color,tuple(c*.62+.02 for c in color))
    col=mix(math_('MULTIPLY',ramp(run,.47,.70),streak*dirt),col,(.055,.035,.018))
    a=n('AmbientOcclusion'); a.samples=5; a.inputs['Distance'].default_value=ao; g=math_('MULTIPLY',math_('ADD',math_('SUBTRACT',1,a.outputs['AO']),math_('MULTIPLY',math_('SUBTRACT',fine,.5,False),.35,False)),1.35*dirt); col=mix(g,col,(.022,.014,.008))
    s=N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'],s.inputs[0]); d=math_('MULTIPLY',ramp(s.outputs[2],.55,.95),math_('MULTIPLY',ramp(fine,.3,.65),.55*dirt)); col=mix(d,col,(.26,.20,.13))
    if chips:
        bv=n('Bevel',Radius=.09); bv.samples=4; v=N.new('ShaderNodeVectorMath'); v.operation='DOT_PRODUCT'; L.new(bv.outputs[0],v.inputs[0]); L.new(geo.outputs['Normal'],v.inputs[1]); e=math_('MULTIPLY',ramp(math_('SUBTRACT',1,v.outputs['Value']),.01,.10),ramp(fine,.60-.18*chips,.62)); spot=ramp(noise_(1.3),.70,.715); e=math_('MAXIMUM',e,math_('MULTIPLY',spot,chips)); col=mix(e,col,(.13,.09,.065)); L.new(math_('MULTIPLY',e,.6) if not metal else math_('MAXIMUM',e,1.0),b.inputs['Metallic'])
    elif metal: b.inputs['Metallic'].default_value=metal
    L.new(col,b.inputs['Base Color']); r=math_('ADD',rough-.12,math_('MULTIPLY',fine,.26)); L.new(math_('SUBTRACT',r,math_('MULTIPLY',g,.18)),b.inputs['Roughness'])
    u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.16; u.inputs['Distance'].default_value=.05; L.new(noise_(3.2),u.inputs['Height']); L.new(u.outputs[0],b.inputs['Normal']); return m
GREY=(.235,.275,.255); GREEN=(.10,.30,.17); OCH=(.40,.21,.03)
def bx(x,y,z,w,d,h,m,r=0,bev=.07,rot=None):
    o=rbox(w,d,h,r,m,0,bev); o.location=(x,y,z)
    if rot: o.rotation_euler=rot
    return o
def beam(p,q,w,d,m,bev=.05):
    p,q=Vector(p),Vector(q); o=rbox(w,d,(q-p).length,0,m,0,bev); o.location=p; o.rotation_euler=(q-p).to_track_quat('Z','Y').to_euler(); return o
def rcyl(r,p,q,m,bev=.06,seg=72): return cyl(r,p,q,m,seg=seg,bev=bev)
def collect(name,fn):
    """build something once, then stand copies of it anywhere"""
    old=set(D.objects); fn(); c=D.collections.new(name)
    for o in set(D.objects)-old: C.scene.collection.objects.unlink(o); c.objects.link(o)
    return c
def stand(c,loc=(0,0,0),rot=0,s=1):
    e=D.objects.new('copy',None); e.instance_type='COLLECTION'; e.instance_collection=c; e.location=loc; e.rotation_euler.z=rot; e.scale=(s,)*3; C.scene.collection.objects.link(e); return e
def ringbolts(c,r,n,axis,size,m,a0=0):
    P=[]
    for k in range(n):
        a=a0+k/n*6.283
        P.append((c[0],c[1]+math.cos(a)*r,c[2]+math.sin(a)*r) if axis=='x' else (c[0]+math.cos(a)*r,c[1],c[2]+math.sin(a)*r) if axis=='y' else (c[0]+math.cos(a)*r,c[1]+math.sin(a)*r,c[2]))
    bolts(P,size,{'x':(0,math.pi/2,0),'y':(math.pi/2,0,0),'z':(0,0,0)}[axis],m)
def wheel(x,y,z,R0,w,m,axis='x',spokes=6):
    o=[lathe('rim',[(R0-.55,-w/2),(R0,-w/2),(R0+.05,0),(R0,w/2),(R0-.55,w/2),(R0-.55,-w/2)],m,96),lathe('hub',[(0,-w*.7),(R0*.2,-w*.7),(R0*.2,w*.7),(0,w*.7)],m,48)]
    for k in range(spokes):
        a=k/spokes*6.283+.2; s=rbox(R0*.82,.55,.38,0,m,-.19,.12); s.location=(math.cos(a)*R0*.52,math.sin(a)*R0*.52,0); s.rotation_euler.z=a; o.append(s)
    g=group('wheel',o); g.rotation_euler=(0,math.pi/2,0) if axis=='x' else (0,0,0)
    if axis!='x': g.location=(x,y,z); return g
    e=D.objects.new('axle',None); C.scene.collection.objects.link(e); e.location=(x,y,z); g.parent=e; return e
def motor(x,y,z,m,L=5,r=1.7):
    rcyl(r,(x-L/2,y,z),(x+L/2,y,z),m)
    for k in range(20): a=k/20*6.283; o=bx(x-L*.38,0,0,L*.76,.12,.42,m,0,.02); o.location=(x,y+math.sin(a)*(r+.0),z+math.cos(a)*(r+.0)); o.rotation_euler.x=-a
    rcyl(r*1.05,(x-L/2-.5,y,z),(x-L/2+.1,y,z),m,.25); bx(x,y-r-.4,z-.2,1.5,.9,1.3,m); bx(x,y,z-r-.4,L*.8,r*2.2,.5,m)
def stain(m):
    t=m.node_tree; N,L=t.nodes,t.links; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.085; n.inputs['Detail'].default_value=8; n.inputs['Distortion'].default_value=.6; L.new(tc.outputs['Object'],n.inputs['Vector']); r=N.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value=.50; r.inputs[2].default_value=.64; L.new(n.outputs[0],r.inputs[0])
    for sock,to in(('Base Color',(.045,.032,.02,1)),('Roughness',.16)):
        src=b.inputs[sock].links[0].from_socket; x=N.new('ShaderNodeMix'); k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=.42; L.new(r.outputs[0],k.inputs[0]); L.new(k.outputs[0],x.inputs[0])
        if sock=='Base Color': x.data_type='RGBA'; L.new(src,x.inputs[6]); x.inputs[7].default_value=to; L.new(x.outputs[2],b.inputs[sock])
        else: L.new(src,x.inputs[2]); x.inputs[3].default_value=to; L.new(x.outputs[0],b.inputs[sock])
def hall(windows='l',bay=(-48,95)):
    fl=scan('hallfloor','concrete_floor_worn_001',.045,.8,-.04,tint=(.80,.74,.66)); plane(110,140,fl); stain(fl)
    wl=scan('hallwall','painted_plaster_wall',.03,.5,0,tint=(.92,.89,.82),box=True); st=worn('frame',(.23,.25,.25),.55,dirt=.7,chips=.2); X,Y=bay
    glass=D.materials.new('sky'); g=glass.node_tree.nodes; g.clear(); e=g.new('ShaderNodeEmission'); e.inputs[0].default_value=(.86,.93,1,1); e.inputs[1].default_value=9; ot=g.new('ShaderNodeOutputMaterial'); glass.node_tree.links.new(e.outputs[0],ot.inputs[0])
    def wall(along,at,lo,hi):
        w,h,z0=11,20,24; k=lo
        def pb(a,b,z1,z2):
            c=(a+b)/2
            if along=='y': bx(at,c,z1,1.4,b-a,z2-z1,wl,0,.03)
            else: bx(c,at,z1,b-a,1.4,z2-z1,wl,0,.03)
        pb(lo,hi,0,z0); pb(lo,hi,z0+h,64)
        while k<hi:
            pb(k,k+5,z0,z0+h); c=k+5+w/2
            pn=plane(w/2,h/2,glass,(at,c,z0+h/2) if along=='y' else (c,at,z0+h/2),(0,math.pi/2,0) if along=='y' else (math.pi/2,0,0))
            pn.visible_shadow=False
            if along=='y': pn.scale=(h/w,w/h,1); pn.location.x-=.8
            else: pn.location.y+=.8
            for i in range(1,4):
                if along=='y': bx(at+.2,k+5+w*i/4,z0,.3,.22,h,st,0,.03)
                else: bx(k+5+w*i/4,at-.2,z0,.22,.3,h,st,0,.03)
            for i in range(1,5):
                if along=='y': bx(at+.2,c,z0+h*i/5,.3,w,.22,st,0,.03)
                else: bx(c,at-.2,z0+h*i/5,w,.3,.22,st,0,.03)
            k+=w+5
    wall('y',X,-60,Y); wall('x',Y,X,100); bx(100,38,0,1.4,116,64,wl,0,.03)
    rf=scan('roofsheet','box_profile_metal_sheet',.05,1,.1,tint=(.55,.56,.55),box=True); bx(25,20,64,150,170,.6,rf,0,0)
    for y in range(-30,96,26):
        bx(X+2.2,y,0,2,2.6,60,st); beam((X,y,59),(100,y,59),1.6,1.6,st); beam((X,y,53),(100,y,53),1,1,st)
        for k in range(12): beam((X+k*12,y,53.3 if k%2 else 58.6),(X+k*12+12,y,58.6 if k%2 else 53.3),.6,.6,st)
    world('industrial_workshop_foundry',.35,2.6)
    area((X+3,10,36),(10,0,6),50,62000,(.93,.96,1),22); area((10,Y-3,38),(0,0,8),60,30000,(1,.97,.92),20); area((30,-20,60),(5,5,0),34,20000,(1,.96,.9)); area((35,-60,30),(0,0,8),22,9000,(1,.95,.88))
    sun((.80,.34,-.50),7,(1,.88,.70),.6); C.scene.view_settings.exposure=.22; return st
def tray_oil(name,x0,x1,y0,y1,z,mat,t,drop=0,nx=90,ny=14,amp=.03):
    V=[];F=[]
    for i in range(nx+1):
        for j in range(ny+1):
            x=x0+(x1-x0)*i/nx; y=y0+(y1-y0)*j/ny; V.append((x,y,z-drop*i/nx+amp*math.sin(2*math.pi*(i/nx*9-2*t)+j*.5)*math.sin(j/ny*math.pi)+amp*.6*math.sin(2*math.pi*(i/nx*5-t)+j*.9)*math.sin(j/ny*math.pi)))
    for i in range(nx):
        for j in range(ny): a=i*(ny+1)+j; F.append((a,a+ny+1,a+ny+2,a+1))
    o=D.objects.get(name)
    if o: o.data.vertices.foreach_set('co',[c for v in V for c in v]); o.data.update(); return o
    return obj(name,V,F,mat)
def film_oil(name='filmoil',col=(.27,.115,.004),rough=.05):
    """a thin sheet of oil over metal: cheap, wet and golden"""
    m,t,b=node_mat(name)
    if t: b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.03; b.inputs['IOR'].default_value=1.47; b.inputs['Subsurface Weight'].default_value=.15; b.inputs['Subsurface Radius'].default_value=(1,.5,.05); b.inputs['Subsurface Scale'].default_value=.4
    return m
def thread(name,x,y,z1,z0,r,m,t,ph=0,seg=10): return stream([(x,y,z1),(x,y,z1+(z0-z1)*.35),(x,y,z0)],r,m,(2*t+ph)%1,2,.30,name,seg)
def drops(name,x,y,z1,z0,r,m,t,ph=0,n=3):
    for k in range(n):
        o=D.objects.get(f'{name}_{k}') or lathe(f'{name}_{k}',spline([(.001,-1),(.6,-.75),(.95,-.1),(.6,.7),(.18,1.5),(.001,2.1)],4),m,16); u=(t+ph+k/n)%1; o.location=(x,y,z1+(z0-z1)*u*u); o.scale=(r,)*3
def expeller():
    g=worn('paintA',(.29,.34,.315),.40,dirt=.62,chips=.35); gd=worn('paintB',(.20,.23,.22),.45); oc=worn('paintC',OCH,.4,dirt=.9,chips=.35); st=worn('bare',(.42,.40,.37),.36,1,dirt=.75,chips=0); dk=worn('oily',(.10,.075,.05),.24,.6,dirt=1,chips=0); Z=9.5
    # gear housing on its pedestal
    rcyl(5,(-13.2,0,Z),(-7.4,0,Z),g,.5,96); bx(-10.3,2.4,Z-5,5.6,5.2,10,g,.4,.15); bx(-10.3,0,0,7.4,10.5,1.6,g,0,.1); bx(-10.3,0,1.4,5.2,8.4,4,g,0,.12)
    for s in(-1,1): beam((-10.3,s*5,1.2),(-10.3,s*3.4,6.2),5.2,.5,g)
    p=bx(-10.3,-4.35,11.6,3.4,.35,2.7,g,.2,.08,(-.62,0,0)); bolts([(-11.7+i*1.4,-4.15-.62*(1-k)*1.7-.35,11.95+k*1.95) for i in(0,1,2) for k in(0,1)],.17,(math.pi/2-.62,0,0),st)
    for zz,r in((11.2,1.7),(6.9,1.25)): rcyl(r,(-7.5,-2.4 if zz>9 else -2.9,zz),(-7.0,-2.4 if zz>9 else -2.9,zz),g,.1); ringbolts((-7.02,-2.4 if zz>9 else -2.9,zz),r*.75,6,'x',.17,st)
    rcyl(2.9,(-7.5,0,Z),(-6.7,0,Z),gd,.12); ringbolts((-7.38,0,Z),4.5,14,'x',.2,st,.2)
    # flywheel, belts, motor
    wheel(-16.4,0,Z,5.4,1.5,oc).name='turnbig'; rcyl(.9,(-17.4,0,Z),(-13,0,Z),st); motor(-14.8,13.5,3.6,gd); wheel(-18.2+1.8,13.5,3.6,1.7,1.5,gd)
    blt=pbr('belt',(.015,.014,.013),.65)
    for k in(-.4,0,.4): beam((-16.4+k,-.1,Z+5.45),(-16.4+k,13.4,5.4),.26,.26,blt); beam((-16.4+k,.1,Z-5.45),(-16.4+k,13.6,1.9),.26,.26,blt)
    # kettle: neck, drum, flanges, doors, stirrer drive
    bx(-10.3,.3,13.6,5.4,5.8,3.4,g,.3,.12); bx(-10.3,.3,16.7,7.4,7.4,.5,g,0,.08)
    lathe('kettle',[(0,17.1),(4.35,17.1),(4.35,17.6),(4.0,17.7),(4.0,24.2),(4.35,24.3),(4.35,24.8),(3.9,24.8),(3.9,24.4),(0,24.4)],g,112).location=(-10.3,.3,0); ringbolts((-10.3,.3,24.75),4.12,18,'z',.16,st); ringbolts((-10.3,.3,17.55),4.2,18,'z',.16,st)
    bx(-9.0,-3.65,19.2,2.6,.5,3,g,.2,.08,(0,0,.32)); rcyl(.14,(-8.3,-4.3,20.2),(-8.3,-4.3,21.6),st); lathe('seedtop',[(0,24.55),(2,24.5),(3.88,24.35)],pbr('seedbed',(.035,.017,.012),.6,bump=1,scale=9)).location=(-10.3,.3,0)
    beam((-14.3,.3,25.3),(-6.3,.3,25.3),1.5,.9,gd); bx(-10.3,.3,25.6,2.4,2.2,2.2,gd,.2); motor(-12.9,.3,27,worn('mblue',(.05,.12,.22)),2.6,.95); rcyl(.35,(-10.3,.3,24.4),(-10.3,.3,25.6),st)
    rcyl(.22,(-5.9,-1.4,14.2),(-5.9,-1.4,24.6),st)
    # feed chute from the kettle into the barrel
    hp=lathe('feed',[(1.0,0),(2.5,2.6),(2.55,3.3),(2.45,3.3),(2.4,2.65),(.9,.1)],g,4); hp.rotation_euler.z=math.pi/4; hp.location=(-5.3,0,12.0); hp.data.polygons.foreach_set('use_smooth',[False]*len(hp.data.polygons)); lathe('seedin',[(0,2.4),(2.2,2.35)],pbr('seedbed',(0,0,0)),4).location=(-5.3,0,12); beam((-7.6,0,17.0),(-5.5,0,14.6),1.8,1.8,g)
    # pressing barrel: steel bars held in split cast ribs
    for i in range(28):
        a=i/28*6.283; o=rbox(11.4,.40,.42,0,st,-.21,.05); o.rotation_euler.x=a; o.location=(-1.0,-math.sin(a)*1.95,Z+math.cos(a)*1.95)
    rcyl(1.78,(-6.6,0,Z),(4.6,0,Z),dk)
    for i in range(10):
        x=-5.8+i*1.06; lathe('rib',[(2.12,-.2),(2.85,-.2),(2.92,-.12),(2.92,.12),(2.85,.2),(2.12,.2),(2.12,-.2)],oc,72).location=(x,0,Z); D.objects[-1] if 0 else None; r=C.scene.collection.objects[-1]; r.rotation_euler.y=math.pi/2
        for s in(-1,1): bx(x,s*2.95,Z-.75,.5,.75,1.5,oc,0,.08); bolts([(x,s*3.0,Z+.75),(x,s*3.0,Z-.95)],.25,(0,0,0),st)
    for s in(-1,1): bx(-1.0,s*2.95,Z-.1,11,.55,.2,oc,0,.04)
    # tie bars
    for y in(-3.9,3.9):
        for z in(14.6,4.7): rcyl(.55,(-8.2,y,z),(5.6,y,z),g,.05,48); rcyl(.95,(4.4,y,z),(5.1,y,z),st,.08,6)
    # bearing frame with its wire-mesh door, and the shaft where the cake comes out
    for x in(5.7,11.0):
        for y in(-4.7,4.7): bx(x,y,0,1.4,1.4,16.6,g,0,.1)
    bx(8.35,0,15.9,7.2,11,1.5,g,0,.16); bx(8.35,0,0,8.4,12,1.5,g,0,.12); bx(8.35,-4.9,1.4,4.4,.8,2.4,g); bx(5.35,0,1.4,.6,8.4,14.8,gd); bx(11.2,0,1.4,.7,8.4,14.8,g,0,.08); bx(8.35,4.9,1.4,4.4,.5,14.6,gd)
    wr=worn('wire',(.45,.44,.41),.4,.6,chips=0,dirt=.6)
    for i in range(13): x=6.55+i*.3; rcyl(.035,(x,-5.25,4.1),(x,-5.25,15.4),wr,.005,6)
    for i in range(37): z=4.2+i*.3; rcyl(.035,(6.45,-5.25,z),(10.25,-5.25,z),wr,.005,6)
    for x in(6.4,10.3): bx(x,-5.25,4.0,.32,.25,11.5,g,0,.03)
    for z in(4.0,15.3): bx(8.35,-5.25,z,4.2,.25,.32,g,0,.03)
    bx(10.5,-5.5,9,.4,.35,1.3,st); rcyl(2.1,(6,0,Z),(10.8,0,Z),dk); wheel(8.3,0,Z,3.3,1.0,oc).name='turnworm'; rcyl(3.1,(11.4,0,Z),(12.3,0,Z),g,.15); ringbolts((12.28,0,Z),2.55,8,'x',.3,st); rcyl(1.55,(12.2,0,Z),(15.2,0,Z),st,.1); rcyl(.9,(15.1,0,Z),(16.2,0,Z),dk,.1)
    bolts([(11.6,y,z) for y in(-4.7,4.7) for z in(3,9,15)],.36,(0,math.pi/2,0),st)
    # oil pan under the barrel
    pan=worn('pan',(.33,.32,.30),.3,.8,dirt=.9,chips=0); bx(-1,0,3.5,12.6,6.4,.18,pan,0,.03)
    for y in(-3.2,3.2): bx(-1,y,3.5,12.6,.16,1.1,pan,0,.03)
    for x in(-7.3,5.3): bx(x,0,3.5,.16,6.4,1.1,pan,0,.03)
    for x in(-6.5,4.6):
        for y in(-2.6,2.6): bx(x,y,0,.7,.7,3.5,gd)
def flake():
    V,F=[],[]; n=8
    for z in(0,.07):
        for k in range(n): a=k/n*6.283; r=.42*R.uniform(.55,1.15); V.append((math.cos(a)*r,math.sin(a)*r*.8,z+.10*math.cos(a*1.0)))
    F=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)]
    o=obj('flake',V,F,worn('cake',(.20,.135,.05),.85,dirt=.3,chips=0,streak=0),False); me=o.data; D.objects.remove(o); return me
def cam(loc,target,lens,shift=(0,0),f=.9,focus=None):
    cam_reset(); return camera(loc,target,lens,f,focus or target,shift)
def crushing(v):
    st=hall(); ex=collect('expeller',expeller)
    for y in(0,25,50): stand(ex,(0,y,0))
    g=worn('duct',(.27,.31,.30),.45,dirt=.6)
    bx(-24,30,43,3.6,95,3.6,g); bx(-24,30,46.6,4.6,95,.3,g) # overhead screw conveyor, one chute per machine
    for y in(0,25,50): beam((-22.5,y+3,43),(-11.4,y+.6,26.8),2.6,2.6,g); bx(-24,y+14,44.2,4.1,.5,4.2,g)
    bx(-32,66,0,8,6,60,g); bx(-32,66,52,11,8,7,g,0,.2)
    for y in range(-10,80,18): bx(-27,y,0,.9,.9,43,st)
    # shared oil channel in the floor, sumps, cake on the floor
    pan=D.materials['pan']; tk=[(-1.2,-9.6+y) for y in(0,25)]
    for x,y in tk:
        for dx,dy,w,d in((0,-2.1,6.4,.14),(0,2.1,6.4,.14),(-3.2,0,.14,4.3),(3.2,0,.14,4.3)): bx(x+dx,y+dy,0,w,d,1.7,pan,0,.03)
        bx(x,y,0,6.4,4.3,.15,pan,0,0); bx(x,y+4.6,3.25,1.6,4.6,.12,pan,0,.03,(.09,0,0))
        for s in(-.75,.75): bx(x+s,y+4.6,3.3,.1,4.6,.55,pan,0,.02,(.09,0,0))
    fk=[flake() for _ in range(6)]
    for y0 in(0,25):
        for i in range(520 if y0==0 else 220):
            r=abs(R.gauss(0,1))*2.6; a=R.random()*6.283; h=max(.05,2.7*math.exp(-r*r/7)); o=D.objects.new('fk',fk[i%6]); o.location=(15.6+math.cos(a)*r,y0+math.sin(a)*r,h*R.uniform(.75,1.02)); o.rotation_euler=(R.gauss(0,.5),R.gauss(0,.5),a); C.scene.collection.objects.link(o)
        lathe('heap',[(0,2.5),(1.2,2.2),(2.6,1.0),(4.2,.25),(5.4,.0)],D.materials['cake'],40).location=(15.6,y0,0)
    ff=[D.objects.new('mvflake',fk[i%6]) for i in range(16)]
    for o in ff: C.scene.collection.objects.link(o)
    q=[(R.random(),R.gauss(0,.8),R.gauss(0,.9),R.random()*6) for _ in ff]
    # everyday clutter
    for (x,y,r) in((21,34,.3),(23.6,36,.8)): gltf('Barrel_01',(x,y,0),r)
    bx(-40,20,0,7,3,22,worn('panel',(.40,.42,.42),.4,dirt=.5)); gltf('hand_truck',(24,14,0),2.2)
    fo=film_oil(); thr=film_oil('threadoil',(.55,.27,.008)); spo=liquid('spoutoil',(.91,.73,.02),3.6); xs=[-5.6+i*.53+R.uniform(-.1,.1) for i in range(19)]; ys=[R.uniform(-1.2,.6) for _ in xs]
    wh=[D.objects['turnworm'],D.objects['turnbig']]; gh=obj('mvarea',[(x,y,z) for x,q0 in((8.3,3.4),(-16.4,5.6)) for y in(-q0,q0) for z in(9.5-q0,9.5+q0)],[]); gh.hide_render=True
    def step(t):
        for k,y0 in enumerate((0,25)):
            tray_oil(f'mvtray{k}',-7.2,5.2,y0-3.1,y0+3.1,4.3,fo,t); x,y=tk[k]; tray_oil(f'mvsump{k}',x-3.1,x+3.1,y-2,y+2,1.05,fo,t,0,40,20)
            tray_oil(f'mvlip{k}',x-.68,x+.68,y+2.35,y+6.6,3.62,fo,t,0,10,30,.02); stream([(x,y+2.6,3.55),(x,y+2.0,3.35),(x,y+1.6,2.4),(x,y+1.45,1.05)],.34,spo,t,3,.12,f'mvsp{k}')
        for i,x in enumerate(xs): (drops if i%3==1 else thread)(f'mvth{i}',x,ys[i],7.55,4.3,.11 if i%3==1 else .05+.04*(i%3==0),thr,t,i*.37)
        for o,q0 in zip(wh,(1/6,1/3)): o.rotation_euler.x=q0*t*2*math.pi
        for o,(p,a,b,c) in zip(ff,q): u=(p+t)%1; o.location=(15.4+a*.6+.5*u,b,9-7*u*u); o.rotation_euler=(c+u*6.283,c,0)
    if v=='p': cam((11,-46,18.5),(-1.6,3,12.5),25,(0,-.11),focus=(0,-3,10))
    else: cam((15,-38,18),(-2,4,13),25,(-.17,0),focus=(0,-3,10))
    return step
def cloth_mat():
    m=scan('pcloth','hessian_230',1.5,.8,.1,tint=(.80,.56,.27),box=True); return m
def filterpress():
    """plate-and-frame press: cast plates with cloth between them, squeezed by a screw, a tap on every plate"""
    g=worn('pressgreen',GREEN,.42,dirt=.9); st=worn('bare',(.42,.40,.37),.36,1,dirt=.75,chips=0); oc=worn('paintC',OCH,.4,dirt=1.1); pl=worn('castplate',(.085,.225,.135),.5,dirt=1.15,chips=.7); c=cloth_mat(); Z=11.5; rnd=random.Random(3)
    for x,w in((-15.5,3.2),(17.2,1.8)):
        for y in(-3.2,3.2): beam((x,y*1.35,0),(x,y,7.5),w,1.3,g); bx(x,y*1.38,0,w+1.4,2.4,.7,g)
        bx(x,0,6.6,w,8.2,8.8,g,0,.25); bx(x,0,2.6,w*.6,7,.9,g)
    bx(17.2,0,15.2,1.8,5.6,1.4,g,0,.4)
    for y in(-4.55,4.55): bx(1,y,Z-.9,35,.6,1.9,g,0,.08); bolts([(-16.2+i*1.3,y-(.3 if y<0 else -.3),Z-.35+k*.9) for i in(0,1) for k in(0,1)]+[(16.7+i,y-(.3 if y<0 else -.3),Z-.35+k*.9) for i in(0,1) for k in(0,1)],.26,(math.pi/2,0,0),st)
    # closing screw, toothed wheel and hand levers
    rcyl(.95,(-22.5,0,Z),(-6.6,0,Z),st,.1); 
    for i in range(46): o=lathe('turnthread',[(.95,-.06),(1.1,0),(.95,.06)],st,32); o.location=(-21.8+i*.27,0,Z); o.rotation_euler.y=math.pi/2
    gw=lathe('gear',[(0,-.55),(3.7,-.55),(3.7,.55),(0,.55)],g,216,lambda a,z:1+.045*max(-1,min(1,2.2*math.sin(a*36)))); gw.location=(-18.6,0,Z); gw.rotation_euler.y=math.pi/2; rcyl(1.7,(-19.6,0,Z),(-17.4,0,Z),st)
    for a in(.5,2.6,4.7): rcyl(.24,(-19.4,0,Z),(-19.4,math.sin(a)*6.4,Z+math.cos(a)*6.4),st,.05,24)
    bx(-5.9,0,Z-4.2,1.6,8.0,8.4,g,0,.2); rcyl(2.2,(-7.4,0,Z),(-6.6,0,Z),g)
    for i in range(6): a=i*1.047; o=rbox(.35,.5,3.6,0,g,1.4,.08); o.location=(-6.95,0,Z); o.rotation_euler.x=a
    n=24; p=.88
    for i in range(n):
        x=-4.6+i*p; dy,dz=rnd.gauss(0,.05),rnd.gauss(0,.05); bx(x,dy,Z-4+dz,.62,7.9,8.0,pl,0,.07); bx(x,dy,Z+.55,.5,10.4,1.0,pl,0,.12)
        for y in(-3.2,3.2): rcyl(.62,(x-.36,y+dy,Z+3.75+dz),(x+.36,y+dy,Z+3.75+dz),pl,.05,24)
        bx(x,-4.02+dy,Z+1.6,.28,.35,2.1,pl,0,.06)
        # the cloth hangs out between the plates, creased and soaked
        V=[];F=[];q=[];k0=rnd.random()*9
        for u in range(61):
            t=u/60; per=t*4
            if per<1: b=(-4.15,-3.9+per*8.1)
            elif per<3: b=(-4.15+(per-1)*4.15,4.2)
            else: b=(4.15,4.2-(per-3)*8.1)
            q.append(b)
        for r in(0,1,2,3):
            for u,(yy,zz) in enumerate(q): k=r/3; V.append((x+.44+.13*k*math.sin(u*.9+k0)+.08*k*math.sin(u*2.3+k0*2),yy*(.94+.075*k+.012*k*math.sin(u*.7+k0)),Z+zz*(.94+.085*k+.018*k*math.sin(u*1.3+k0))))
        for r in range(3):
            for u in range(60): F.append((r*61+u,r*61+u+1,(r+1)*61+u+1,(r+1)*61+u))
        obj('cl',V,F,c).modifiers.new('s','SOLIDIFY').thickness=.05
        rcyl(.17,(x,-4,Z-3.45),(x,-4.75,Z-3.45),st,.02,16); rcyl(.26,(x,-4.45,Z-3.75),(x,-4.45,Z-3.05),oc,.04,16); bx(x,-4.45,Z-3.0,.12,.75,.1,st,0,.02); rcyl(.13,(x,-4.72,Z-3.4),(x,-4.72,Z-3.95),st,.02,12)
    # collecting trough
    pan=worn('pan',(.33,.32,.30),.3,.8,dirt=.9,chips=0); bx(6,-4.6,5.0,29,2.5,.15,pan,0,.03); bx(6,-5.85,5.0,29,.14,1.4,pan,0,.03); bx(6,-3.35,5.0,29,.14,1.4,pan,0,.03); bx(-8.4,-4.6,5,.14,2.5,1.4,pan,0,.03)
    for x in(-6,17): bx(x,-4.6,0,.6,1.4,5,g)
def tank(r,h,name='tank'):
    m=worn('tankpaint',(.46,.47,.45),.38,dirt=.55,chips=.3); st=worn('bare',(.42,.40,.37),.36,1,dirt=.75,chips=0)
    lathe(name,[(0,2.2),(r,2.2),(r,h),(r*.55,h+2.2),(0,h+2.8)],m,128)
    for z in(2.4,h*.36,h*.68,h): lathe('band',[(r,z-.25),(r+.22,z-.2),(r+.22,z+.2),(r,z+.25)],m,128)
    for k in range(6): a=k/6*6.283+.3; bx(math.cos(a)*r*.86,math.sin(a)*r*.86,0,1,1,2.3,m)
    a=-1.9; X,Y=math.cos(a)*(r+1.1),math.sin(a)*(r+1.1); rcyl(.5,(X*.9,Y*.9,4),(X*1.12,Y*1.12,4),st); wheel(X*1.1,Y*1.1,5.6,1.0,.25,worn('vred',(.45,.03,.02)),'z',4)
    rcyl(.12,(X+2.2,Y+.6,3),(X+2.2,Y+.6,h-1),pbr('sight',(.62,.36,.03),.05,0,1),.01,16)
    for s in(-.9,.9): rcyl(.14,(X-4+s,Y+.9,1),(X-4+s,Y+.9,h+3),st,.02,12)
    for i in range(int(h/2.6)): rcyl(.1,(X-4.9,Y+.9,2+i*2.6),(X-3.1,Y+.9,2+i*2.6),st,.01,10)
def filtering(v):
    st=hall(); fp=collect('press',filterpress); stand(fp,(0,0,0)); stand(fp,(1,23,0))
    tc=collect('tank',lambda:tank(8.5,40))
    for x,y in((-24,54),(-4,58),(16,58)): stand(tc,(x,y,0),R.uniform(-.2,.2))
    sm=worn('smallpipe',(.62,.42,.05),.4); 
    for x in(-24,-4,16): rcyl(.55,(x,49,46),(x,49,40),sm)
    rcyl(.6,(-40,49,46),(60,49,46),sm); rcyl(.55,(19.6,2,Zp:=11.5),(24.5,2,Zp),sm); rcyl(.55,(24.5,2,.8),(24.5,2,Zp),sm); rcyl(.55,(24.5,2,.8),(24.5,30,.8),sm); bx(24.5,-1.5,0,4,5,.6,st); motor(27.4,2,2.6,worn('mblue',(.05,.12,.22)),4,1.4); lathe('elbow',[(0,-.7),(.72,-.7),(.72,.7),(0,.7)],sm).location=(24.5,2,Zp)
    pan=D.materials['pan']; tx,ty=21.8,-4.6
    lathe('drum',spline([(.01,.15),(2.7,.15),(2.8,.3),(2.8,2.3),(2.9,2.4),(2.8,2.5),(2.8,4.2),(2.92,4.3),(2.85,4.38),(2.7,4.3),(2.7,.5),(.01,.45)],3),D.materials['pan'],96).location=(tx,ty,0)
    gltf('Barrel_01',(33,12,0),.4); gltf('Barrel_01',(35.8,14.2,0),1.7)
    thr=film_oil('threadoil',(.55,.27,.008)); spo=liquid('spoutoil',(.91,.73,.02),3.6); fo=film_oil('clearoil',(.42,.20,.006)); rr=random.Random(5); act=[(i,rr.uniform(.05,.12),rr.random()) for i in range(24)]
    def step(t):
        for k,(ox,oy) in enumerate(((0,0),(1,23))):
            tray_oil(f'mvtr{k}',ox-8.3,ox+20.4,oy-5.75,oy-3.45,5.75,fo,t,.12,140,12,.028)
            for i,r,ph in act: (drops if i%4==2 else thread)(f'mv{k}_{i}',ox-4.6+i*.88,oy-4.72,7.5,5.75,.12 if i%4==2 else r,thr,t,ph)
        stream([(20.3,-4.6,5.66),(21.0,-4.6,5.5),(21.7,-4.6,4.5),(21.9,-4.6,3.2)],.5,spo,t,3,.10,'mvspout'); p=oil_pool(2.7,3.2,fo,(.1,0),t,'mvdrum',.4,.05,50,72,1); p.location=(tx,ty,0)
    if v=='p': cam((39,-32,20),(9.5,0,11),25,(0,-.12),focus=(12,-4,9))
    else: cam((36,-28,18),(8,3,12),26,(-.15,0),focus=(4,-4,9))
    return step
def sack():
    m=scan('jute','hessian_230',.55,1,.05,tint=(.95,.84,.62),box=True); o=rbox(7.5,4.6,2.0,1.0,m,-1,.0); o.modifiers.clear() if 0 else None
    bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=40,y_segments=26,size=1); V=[]
    for v in bm.verts: 
        x,y=v.co.x,v.co.y; e=(1-abs(x)**5)*(1-abs(y)**4); v.co=Vector((x*4.0*(1-.05*y*y),y*2.4*(1-.07*x*x),1.15*max(0,e)**.42+.10*noise.noise((x*3,y*3,1))+.05*noise.noise((x*9,y*7,4))))
    g=bmesh.ops.duplicate(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:]); 
    for v in [q for q in g['geom'] if isinstance(q,bmesh.types.BMVert)]: v.co.z=-v.co.z*.75
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.12); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); D.objects.remove(o); me=D.meshes.new('sack'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(m); return me
def seedpile(): return pbr('seedpile',(.022,.011,.008),.6,bump=1.0,scale=9)
def cleaning(v):
    st=hall(); g=worn('pressgreen',GREEN,.42,dirt=.7); w=worn('white',(.50,.50,.47),.42,dirt=.7,chips=.4); bl=worn('mblue',(.05,.12,.22)); tilt=.13; sd=seedpile()
    # vibrating seed cleaner on its frame
    for x in(-10,11):
        for y in(-6.3,6.3): bx(x,y,0,1.5,1.5,(8.5 if x<0 else 30),g); bx(x,y,0,2.6,2.6,.4,g)
    for y in(-6.3,6.3): bx(.5,y,7.2,21,1.3,1.6,g)
    for x,z in((-10,3),(11,3),(11,28.5)): bx(x,0,z,1.4,12.5,1.4,g)
    dk=[bx(.5,0,-2.6,20,10,5.2,w,0,.12)]+[bx(-9+i*4.7,s*5.05,-2.8,.4,.35,5.6,w,0,.05) for i in range(5) for s in(-1,1)]+[bx(-3+i*5,0,2.6,3.4,7,.4,w,.4,.1) for i in range(3)]
    for s in(-1,1): dk+=[rcyl(.75,(-6,s*5.2,0),(-6,s*5.5,0),st),rcyl(.75,(7,s*5.2,0),(7,s*5.5,0),st)]
    a=group('deck',dk); a.location=(0,0,12.3); a.rotation_euler.y=-tilt
    for x in(-7.5,8.5):
        for y in(-5.6,5.6): z=8.7; [setattr(lathe('coil',[(.62,-.12),(.8,0),(.62,.12)],st,32),'location',(x,y,z+i*.28)) for i in range(5)]
    motor(1.5,-6.6,10.4,bl,3.4,1.35); bx(9.2,0,15.6,6,8,2.4,w,0,.15); 
    for i in range(7): lathe('sleeve',[(1.55,0),(1.8,.4),(1.55,.8)],pbr('rubber',(.02,.02,.025),.6),48).location=(9.2,0,18+i*.8)
    rcyl(1.5,(9.2,0,23.6),(9.2,0,45),w); beam((9.2,0,45),(26,18,55),3,3,w); rcyl(2.2,(3,0,15),(3,0,24),w); beam((3,0,24),(-20,20,38),4,4,w) # feed spout, dust pipe
    # clean seed runs off the lip into the elevator boot, stones and straw drop to the side
    lip=bx(-11.6,0,10.6,4.4,8.4,.25,st,0,.03,(0,-.42,0)); 
    for y in(-4.2,4.2): bx(-11.6,y,10.6,4.4,.2,1.3,w,0,.03,(0,-.42,0))
    for dx,dy,ww,d in((0,-4.6,7,.3),(0,4.6,7,.3),(-3.4,0,.3,9.2),(3.4,0,.3,9.2)): bx(-16.4+dx,dy,0,ww,d,5.2,g,0,.05)
    mound=lathe('mound',[(0,5.6),(1.4,5.2),(3.1,4.4),(4.6,3.9)],sd,48); mound.location=(-16.4,0,0); mound.scale=(.72,.95,1)
    bx(-25,7,0,8,7,62,worn('elev',(.10,.24,.29),.42,dirt=.6)); [bx(-25,7,z,8.7,7.7,.7,D.materials['elev']) for z in(10,22,34,46)]; beam((-20,3,3),(-23.5,6,3),5,4,g)
    sk=sack()
    def ps(x,y,z,r): o=put(sk,(x,y,z),(R.gauss(0,.03),R.gauss(0,.03),r+R.gauss(0,.06)),R.uniform(.95,1.05))
    for L_ in range(6):
        for i in range(3):
            for j in range(2): ps(23+i*8.2+(L_%2)*.5,14+j*5.1,.95+L_*1.75,0)
    for L_ in range(5): ps(2.5+R.gauss(0,.15),-11.5,.95+L_*1.72,.1); ps(10.8+R.gauss(0,.15),-11.2,.95+L_*1.72,-.05)
    for L_ in range(2): ps(6.5,-16.6,.95+L_*1.72,.25)
    lathe('spillheap',[(0,2.55),(2,1.95),(4.6,.85),(6.6,.15),(7.4,-.05)],sd,72).location=(-5,-14.5,0); sm=seed_mesh(r=.062)
    hz=lambda q:max(.05,2.6-.33*q-.0*q) if q<2 else max(.05,1.95-.42*(q-2)) if q<4.6 else max(.05,.86-.35*(q-4.6)); heap=[]
    for _ in range(9000): q=7.6*math.sqrt(R.random()); a=R.random()*6.283; heap.append((-5+math.cos(a)*q,-14.5+math.sin(a)*q,hz(q)+.02+R.random()*.05,R.uniform(.85,1.15)))
    scatter(sm,heap,'heapseeds'); scatter(sm,[(-5+math.cos(a)*r,-14.5+math.sin(a)*r,.06,1) for a,r in((R.random()*6.283,6.8+abs(R.gauss(0,2.2))) for _ in range(900))],'crumbs')
    n=2600; q=[(R.random(),R.uniform(-4,4),R.gauss(0,.12),R.random()*6) for _ in range(n)]; fl=scatter(sm,[(0,0,0,1)]*n,'fall')
    def step(t):
        for o,(p,y,z,a) in zip(fl,q):
            u=(p+t)%1
            if u<.4: k=u/.4; o.location=(-9.6-4.0*k,y,11.75-1.78*k+.05+abs(z))
            else: k=(u-.4)/.6; o.location=(-13.6-2.6*k+z,y*(1-.12*k),9.95-1.4*k-3.9*k*k+z)
    if v=='p': cam((-17,-47,20),(-5.5,2,13.5),25,(0,-.10),focus=(-8,-4,10))
    else: cam((-17,-33,18),(-1.5,3,13),25,(-.17,0),focus=(-8,-4,10))
    return step
def bottling(v):
    st=hall(); s_=pbr('stainless',(.62,.62,.605),.25,1); red=worn('machred',LIN('a80d12'),.36,dirt=.35,chips=.3); dark=pbr('belt2',(.03,.032,.035),.4,bump=.1)
    H=9.0; h=3.05; p=1.42; bx(0,0,H-1.1,150,2.6,1.05,s_,0,.06)
    for x in range(-70,71,14):
        for y in(-1.1,1.1): bx(x,y,0,.5,.5,8,s_); 
        bx(x,0,2.4,.4,2.2,.4,s_)
    for i in range(420): bx(-74+i*.352,0,H-.09,.335,1.7,.09,dark,0,0) if 0 else None
    bx(0,0,H-.09,150,1.75,.1,dark,0,.02)
    for y in(-.98,.98):
        for z in(H+.75,H+1.5): rcyl(.09,(-75,y,z),(75,y,z),s_,.01,12)
        for x in range(-70,71,7): rcyl(.07,(x,y*1.3,H-.3),(x,y*1.3,H+1.6),s_,.01,10)
    def full():
        g=bottle('k',h)
    N=8; K=N+3; full_=collect('bfull',full); empty=collect('bempty',lambda:bottle('k',h,cap=None,fill=0)); brim=collect('bbrim',lambda:bottle('k',h,cap=None)); x0=-9; line=[]
    for i in list(range(-26,0))+list(range(N,N+34)): e=stand(empty if i<0 else brim if i<K else full_,(x0+p*i,0,H),R.uniform(-.1,.1)); line.append((e,i))
    # inline filler: gantry, product tank, eight valves and hoses; capper after it
    xc=x0+p*3.5
    for x in(xc-7.6,xc+7.6):
        bx(x,3.4,0,1,1,27,s_,0,.05); bx(x,-3.4,19.5,1,1,7.5,s_,0,.05); bx(x,0,19.5,1,6.8,1,s_,0,.05)
    for z in(19.5,26): 
        for y in(-3.4,3.4): bx(xc,y,z,16.2,1,1,s_,0,.05)
    bx(xc,2.2,14.6,12.6,1.2,1.3,s_); rcyl(2.6,(xc-6.6,0,23.2),(xc+6.6,0,23.2),s_,.5,96); bx(xc,-3.5,20.5,15,.35,5.0,red,0,.06)
    oilm=liquid('pourf',(.90,.70,.02),13); hose=pbr('hosec',(.75,.72,.62),.25,0,.5)
    def valve():
        rcyl(.3,(0,0,3.75),(0,0,5.9),s_,.05,32); rcyl(.42,(0,0,4.6),(0,0,5.2),s_,.06,32); lathe('nozz',[(0,-.55),(.15,-.55),(.17,-.4),(.3,0),(0,0)],s_,32).location=(0,0,3.75); bx(0,1.1,5.0,.35,2.2,.35,s_); V,F,M,U=[],[],[],[]; tube(V,F,M,U,[Vector(q) for q in spline([(0,0,5.8),(0,-.1,8),(0,.8,10.5),(0,.4,12.8)],6)],.22,.22,0,14); obj('hosep',V,F,hose)
    vc=collect('valve',valve); vs=[stand(vc,(0,0,H)) for _ in range(N)]
    xk=x0+p*(N+3); bx(xk,3.6,0,4,3,24,red,0,.1); bx(xk,1.0,15.4,2.8,5,2.2,s_); hd=collect('caphead',lambda:(rcyl(.62,(0,0,2.72),(0,0,6.9),s_,.08,48),rcyl(.75,(0,0,2.66),(0,0,3.0),D.materials['machred'],.06,48))); hs=stand(hd,(xk,0,H)); motor(xk,1.2,18.6,worn('mblue',(.05,.12,.22)),3,1.1)
    bx(xc+11.5,6.5,0,5,2.6,18,worn('panel',(.40,.42,.42),.4,dirt=.3),.2); bx(xc+11.5,5.1,12.6,3.2,.12,2.2,pbr('screen',(.02,.05,.07),.1,0,1)); bolts([(xc+10.2+i*.9,5.15,11) for i in range(4)],.25,(math.pi/2,0,0),red)
    ct=collect('ct',lambda:carton(3.6,2.7,3.5))
    for i in range(7):
        for j in range(3):
            for k in range(5-(j==0)*2): stand(ct,(8+i*3.75,24+j*2.9,k*3.55),R.gauss(0,.02))
    tc=collect('tank',lambda:tank(8.5,40)); stand(tc,(-22,52,0)); stand(tc,(-2,56,0)); rcyl(.5,(xc,3,26),(xc,3,46),s_); rcyl(.5,(xc,3,46),(-2,48,46),s_)
    gh=obj('mvarea',[(x,y,z) for x in(-46,20) for y in(-1.2,1.2) for z in(H-.1,H+6)],[]); gh.hide_render=True; hold=[]
    def step(t):
        for o in hold: [D.objects.remove(c) for c in list(o.children)]; D.objects.remove(o)
        hold.clear()
        for e,i in line: e.location.x=x0+p*(i+t)
        for i in range(N):
            u=i+t; x=x0+p*u; lv=max(24,min(985,(u-.45)/7*985)); g=bottle('k',h,cap=None,fill=lv); g.location=(x,0,H); hold.append(g)
            up=1.5*(1-ss(u,0,.45))+1.5*ss(u,7.55,8); vs[i].location=(x,0,H+up); on=.45<u<7.5
            stream([(x,0,H+3.2),(x,0,H+2.7),(x,0,H+max(.05,lv*PX*h/3.4-.01))],.075 if on else .0005,oilm,(2*t+i*.17)%1,3,.2,f'mvf{i}',12)
        hs.location.z=H+1.5*ss(t,.12,.45)*(1-ss(t,.6,.95))
    if v=='p': cam((13.5,-17,15.6),(-.6,0,12.4),25,(0,-.11),focus=(-1,-1,11))
    else: cam((10,-17,14.5),(-2.5,1,13),26,(-.12,0),focus=(-2,-1,11))
    return step
def gltf(n,loc,rot=0,s=10):
    if n not in D.collections:
        old=set(D.objects); bpy.ops.import_scene.gltf(filepath=PH+f'{n}/{n}.gltf'); c=D.collections.new(n)
        for o in set(D.objects)-old:
            for k in list(o.users_collection): k.objects.unlink(o)
            c.objects.link(o)
    return stand(D.collections[n],loc,rot,s)
SC+=[None]*(9-len(SC)); SC[3],SC[4],SC[5],SC[8]=crushing,filtering,bottling,cleaning
if __name__=='__main__':
    i,v,w,h,sp,out=int(sys.argv[1]),sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
    import time; t0=time.time(); s=reset(w,h,sp); random.seed(7); st=SC[i](v); st and st(float(os.environ.get('T','.3'))); t=time.time(); render(out); print(SC[i].__name__,v,'build',round(t-t0,1),'render sec',round(time.time()-t,1),flush=True)
