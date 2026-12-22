"""Photoreal building blocks for the Laxmi & Company films (Blender / Cycles). 1 unit = about 8 cm."""
import bpy, bmesh, math, random, os, json
from mathutils import Vector, Matrix, noise
HERE=os.path.dirname(os.path.abspath(__file__)); S=os.environ.get('LAXMI_TMP','/tmp'); PH=HERE+'/ph/'; LAB=HERE+'/inputs/'; WEB=HERE+'/inputs/'
PX=3.4/1235
D=bpy.data; C=bpy.context

def reset(w,h,samples=64):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles
    c.device='CPU'; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.03
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=14; c.transmission_bounces=12; c.glossy_bounces=5; c.diffuse_bounces=3; c.transparent_max_bounces=12; c.volume_bounces=0
    c.caustics_refractive=True; c.caustics_reflective=False; c.sample_clamp_indirect=6; c.blur_glossy=.6
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.use_persistent_data=True
    s.view_settings.view_transform='Khronos PBR Neutral'; s.view_settings.exposure=-.15
    s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=93
    return s
def node_mat(name):
    m=D.materials.get(name)
    if m: return m,None,None
    m=D.materials.new(name); m.use_nodes=True; return m,m.node_tree,m.node_tree.nodes.get('Principled BSDF')
def pbr(name,color=(.8,.8,.8),rough=.4,metal=0,coat=0,sss=0,bump=0,scale=30,**k):
    m,t,b=node_mat(name)
    if t is None: return m
    b.inputs['Base Color'].default_value=(*color,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.08
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.3,.12,.06); b.inputs['Subsurface Scale'].default_value=.15
    if bump:
        n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=6; o=t.nodes.new('ShaderNodeTexCoord'); u=t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=bump; u.inputs['Distance'].default_value=.03
        t.links.new(o.outputs['Object'],n.inputs['Vector']); t.links.new(n.outputs['Fac'],u.inputs['Height']); t.links.new(u.outputs['Normal'],b.inputs['Normal'])
        r=t.nodes.new('ShaderNodeMapRange'); r.inputs[3].default_value=max(0,rough-.1); r.inputs[4].default_value=min(1,rough+.12); t.links.new(n.outputs['Fac'],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Roughness'])
    return m
def image_mat(name,path,rough=.35,coat=.3,ext='png'):
    m,t,b=node_mat(name)
    if t is None: return m
    i=t.nodes.new('ShaderNodeTexImage'); i.image=D.images.load(path); i.interpolation='Cubic'; t.links.new(i.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.12
    return m
def scan(name,folder,scale=1,bump=1,rough_add=0,tint=None,box=False):
    """A photographed Poly Haven surface."""
    m,t,b=node_mat(name)
    if t is None: return m
    N,L=t.nodes,t.links; co=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; L.new(co.outputs['Object'],mp.inputs['Vector'])
    def tex(f,cs):
        i=N.new('ShaderNodeTexImage'); i.image=D.images.load(PH+f'{folder}/{f}.jpg'); i.image.colorspace_settings.name=cs; L.new(mp.outputs[0],i.inputs[0])
        if box: i.projection='BOX'; i.projection_blend=.3
        return i
    d=tex('diffuse','sRGB'); out=d.outputs[0]
    if tint: x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; L.new(out,x.inputs[6]); x.inputs[7].default_value=(*tint,1); out=x.outputs[2]
    L.new(out,b.inputs['Base Color'])
    if os.path.exists(PH+f'{folder}/rough.jpg'):
        r=tex('rough','Non-Color'); a=N.new('ShaderNodeMath'); a.inputs[1].default_value=rough_add; L.new(r.outputs[0],a.inputs[0]); L.new(a.outputs[0],b.inputs['Roughness'])
    n=tex('nor_gl','Non-Color'); nm=N.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=bump; L.new(n.outputs[0],nm.inputs[1]); L.new(nm.outputs[0],b.inputs['Normal']); return m
def liquid(name='oil',col=(.915,.755,.02),dens=6.2,ior=1.47):
    m,t,b=node_mat(name)
    if t is None: return m
    N,L=t.nodes,t.links; N.remove(b); g=N.new('ShaderNodeBsdfGlass'); g.inputs['IOR'].default_value=ior; g.inputs['Roughness'].default_value=0
    # let light through for shadows, tinted like the oil, so it glows without slow caustics
    lp=N.new('ShaderNodeLightPath'); tr=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]); L.new(g.outputs[0],mx.inputs[1]); L.new(tr.outputs[0],mx.inputs[2])
    o=N['Material Output']; L.new(mx.outputs[0],o.inputs['Surface'])
    if dens: v=N.new('ShaderNodeVolumeAbsorption'); v.inputs['Color'].default_value=(*col,1); v.inputs['Density'].default_value=dens; L.new(v.outputs[0],o.inputs['Volume'])
    return m
def obj(name,verts,faces,mat=None,smooth=True,uvs=None):
    me=D.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    if uvs:
        l=me.uv_layers.new(); 
        for lp in me.loops: l.data[lp.index].uv=uvs[lp.vertex_index]
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if mat: me.materials.append(mat)
    o=D.objects.new(name,me); C.scene.collection.objects.link(o); return o
def spline(pts,n=6):
    out=[]
    for i in range(len(pts)-1):
        p0,p1,p2,p3=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)]
        for k in range(n):
            t=k/n; out.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a,b,c,d in zip(p0,p1,p2,p3)))
    return out+[tuple(pts[-1])]
def lathe(name,prof,mat,seg=128,shape=None):
    v=[];f=[]
    for r,z in prof:
        for k in range(seg):
            a=2*math.pi*k/seg; q=max(r,1e-4)*(shape(a,z) if shape else 1); v.append((math.cos(a)*q,math.sin(a)*q,z))
    for j in range(len(prof)-1):
        for k in range(seg): a=j*seg+k; b=j*seg+(k+1)%seg; f.append((a,b,b+seg,a+seg))
    return obj(name,v,f,mat)
def ss(x,a,b): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
PROFILE=[(2,14),(100,12),(128,2),(152,14),(164,48),(165,120),(165,184),(158,200),(165,216),(166,262),(157,280),(163,298),(163,460),(163,612),(156,628),(170,646),(171,668),(163,684),(174,704),(175,760),(170,810),(150,885),(118,965),(88,1025),(66,1064),(58,1092),(58,1125)]
def moulding(a,z):
    """teardrops pressed into the shoulder, window panels in the foot"""
    y=z/PX; k=1
    if 690<y<1040:
        u=((a/(2*math.pi)*6)%1-.5)*2; t=(y-725)/265
        w=.62*math.sqrt(max(0,min(1,t*4)))*(1-max(0,t))**.75 if 0<t<1 else 0
        d=(abs(u)-w)
        if 0<t<1: k-=.052*math.exp(-(d/.13)**2)*min(1,t*7)*min(1,(1-t)*5); k-=.02*ss(-d,.05,.3)
    if 30<y<190:
        u=((a/(2*math.pi)*8)%1-.5)*2; t=(y-110)/62; d=max(abs(u)/.72,abs(t)); k-=.035*ss(1-d,-.02,.16); 
    return k
def ridged(name,r,z0,z1,n,mat,bev=.03):
    prof=[(0,z0),(r-bev*2,z0),(r,z0+.01),(r,z1-bev),(r-bev*.4,z1-bev*.3),(r-bev,z1),(0,z1)]; seg=n*8
    return lathe(name,prof,mat,seg,lambda a,z:1-.035*(z<z1-bev*.5)*(.5-.5*math.cos(a*n))**3)
LIN=lambda h:tuple(((int(h[i:i+2],16)/255)/12.92 if int(h[i:i+2],16)/255<=.04045 else ((int(h[i:i+2],16)/255+.055)/1.055)**2.4) for i in(0,2,4))
RED,YEL=LIN('c4080d'),LIN('f7bd00')
def group(name,objs):
    e=D.objects.new(name,None); C.scene.collection.objects.link(e)
    for o in objs: o.parent=e
    return e
FRONT={'k':.5,'f':.5,'s':.195}
def bottle(brand='k',h=3.4,kr=1,cap='two',fill=985,label=True,oilmat=None):
    red,yel=pbr('capred',RED,.32,0,.25,.25),pbr('capyel',YEL,.32,0,.25,.25); pet=liquid('pet',dens=0,ior=1.5)
    full=spline([(r*kr if r>5 else r,y) for r,y in PROFILE],7); P=[(r*PX,y*PX) for r,y in full]; f=fill*PX; parts=[]
    rf=max((r for r,z in P if z>=f),default=.1)
    if fill>20:
        low=[p for p in P if p[1]<f or p[1]<.05]; rf=low[-1][0]
        parts.append(lathe('oil',[(0,low[0][1])]+low[1:]+[(rf*.985,f+.012),(rf*.95,f),(rf*.5,f-.004),(0,f-.004)],oilmat or liquid(),160,moulding))
    up=[p for p in P if p[1]>=f] if fill>20 else P
    inner=[(max(.001,r-.028),z+(.03 if z<.1 else 0)) for r,z in reversed(up)]
    parts.append(lathe('pet',up+inner+([up[0]] if fill>20 else []),pet,160,moulding))
    r=166.5*kr*PX+.006
    if label:
        n=128; z0,z1=302*PX,610*PX; v=[];uv=[]
        for j in(0,1):
            for k in range(n+1): a=2*math.pi*k/n; v.append((math.sin(a)*r,-math.cos(a)*r,(z0,z1)[j])); uv.append((k/n,j))
        path={'k':LAB+'k_wrap.png','f':LAB+'f_wrap.png','s':LAB+'kes_wrap.png'}[brand]
        l=obj('label',v,[(k,k+1,k+n+2,k+n+1) for k in range(n)],image_mat('lab'+brand,path),uvs=uv); l.rotation_euler.z=-2*math.pi*FRONT[brand]; parts.append(l)
    z=1160*PX
    if cap=='two': parts+=[ridged('cap',73*PX,z+14*PX,z+76*PX,30,red),lathe('ring',[(0,z-46*PX),(74*PX,z-46*PX),(76*PX,z-42*PX),(76*PX,z+10*PX),(73*PX,z+14*PX),(0,z+14*PX)],yel)]
    elif cap=='red': parts+=[ridged('cap',96*PX,z,z+78*PX,44,red),lathe('ring',[(0,z-42*PX),(98*PX,z-42*PX),(100*PX,z-38*PX),(99*PX,z-4*PX),(94*PX,z),(0,z)],red),lathe('flange',[(60*PX,z-56*PX),(108*PX,z-55*PX),(108*PX,z-49*PX),(60*PX,z-48*PX)],pet)]
    g=group('bottle_'+brand,parts); g.scale=(h/3.4,)*3; return g
def seed_mesh(name='seed',r=.042):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=r)
    for v in bm.verts: v.co*=1+.05*noise.noise(v.co*40)+.03*noise.noise(v.co*110)
    me=D.meshes.new(name); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    m,t,b=node_mat('seedmat')
    if t:
        N,L=t.nodes,t.links; i=N.new('ShaderNodeObjectInfo'); c=N.new('ShaderNodeValToRGB'); e=c.color_ramp.elements; e[0].color=(.012,.005,.004,1); e[1].color=(.10,.032,.016,1); x=e.new(.6); x.color=(.035,.012,.008,1); L.new(i.outputs['Random'],c.inputs[0])
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=90; u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.25; u.inputs['Distance'].default_value=.01; tc=N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'],n.inputs[0]); L.new(n.outputs[0],u.inputs['Height']); L.new(u.outputs[0],b.inputs['Normal'])
        L.new(c.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.36
    me.materials.append(m); return me
def scatter(me,places,col='bits'):
    cl=D.collections.new(col); C.scene.collection.children.link(cl); out=[]
    for x,y,z,s in places:
        o=D.objects.new(me.name,me); o.location=(x,y,z); o.scale=(s,)*3; o.rotation_euler=[random.random()*6 for _ in range(3)]; cl.objects.link(o); out.append(o)
    return out
def petal_mat():
    m,t,b=node_mat('petal')
    if t:
        b.inputs['Base Color'].default_value=(.88,.71,.0,1); b.inputs['Roughness'].default_value=.6; b.inputs['Sheen Weight'].default_value=.2
        N,L=t.nodes,t.links; tr=N.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(.93,.80,.0,1); mx=N.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.5; o=N['Material Output']; L.new(b.outputs[0],mx.inputs[1]); L.new(tr.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0])
        w=N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value=9; w.inputs['Distortion'].default_value=2; u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.04; tc=N.new('ShaderNodeTexCoord'); L.new(tc.outputs['UV'],w.inputs[0]); L.new(w.outputs[1],u.inputs['Height']); L.new(u.outputs[0],b.inputs['Normal'])
    return m
def leaf_mat():
    m,t,b=node_mat('leaf')
    if t:
        b.inputs['Base Color'].default_value=(.10,.20,.025,1); b.inputs['Roughness'].default_value=.5; N,L=t.nodes,t.links; tr=N.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(.25,.42,.04,1); mx=N.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.35; L.new(b.outputs[0],mx.inputs[1]); L.new(tr.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],N['Material Output'].inputs[0])
    return m
def add_flower(V,F,M,U,mat,R):
    """four rounded, cupped, slightly crumpled petals plus stamens"""
    for i in range(4):
        rot=mat@Matrix.Rotation(i*math.pi/2+R.uniform(-.12,.12),4,'Z')@Matrix.Rotation(-R.uniform(.05,.4),4,'X'); b=len(V); nu,nv=6,9; ph=R.random()*9
        for j in range(nv+1):
            t=j/nv; w=.012+.088*math.sin(min(1,t*1.05)*math.pi*.60)**2.3*math.sqrt(max(.02,1-(max(0,t-.62)/.385)**2))
            for k in range(nu+1):
                u=k/nu*2-1; y=.02+.215*t-.035*u*u*t; V.append(rot@Vector((u*w,y,.045*math.sin(t*2.6)-.018*u*u+.004*math.sin(u*3+ph+t*3)))); U.append((k/nu,t))
        for j in range(nv):
            for k in range(nu): a=b+j*(nu+1)+k; F.append((a,a+1,a+nu+2,a+nu+1)); M.append(0)
    for i in range(7):
        a=i*.9; b=len(V); d=Vector((math.cos(a)*.022*(i>0),math.sin(a)*.022*(i>0),0)); 
        for z,r in((0,.004),(.075,.004),(.085,.011),(.1,.004)):
            for k in range(4): V.append(mat@(d*(1+z*8)+Vector((math.cos(k*1.57)*r,math.sin(k*1.57)*r,z)))); U.append((0,0))
        for j in range(3):
            for k in range(4): F.append((b+j*4+k,b+j*4+(k+1)%4,b+j*4+4+(k+1)%4,b+j*4+4+k)); M.append(1 if j else 2)
def tube(V,F,M,U,pts,r0,r1,mi,seg=7):
    b=len(V); n=len(pts)
    for i,p in enumerate(pts):
        p=Vector(p); d=(Vector(pts[min(n-1,i+1)])-Vector(pts[max(0,i-1)])).normalized(); x=d.orthogonal().normalized(); y=d.cross(x); r=r0+(r1-r0)*i/(n-1)
        for k in range(seg): a=k/seg*2*math.pi; V.append(p+x*math.cos(a)*r+y*math.sin(a)*r); U.append((0,0))
    for i in range(n-1):
        for k in range(seg): F.append((b+i*seg+k,b+i*seg+(k+1)%seg,b+(i+1)*seg+(k+1)%seg,b+(i+1)*seg+k)); M.append(mi)
def raceme(V,F,M,U,R,base,top,n,s=1):
    """mustard flower head: open flowers in a loose dome, buds on top, young pods below"""
    ax=(top-base).normalized()
    for i in range(n):
        t=i/n; a=i*2.4+R.random()*.3; p=base.lerp(top,-.15+1.12*t); L=(.40-.27*t)*s*R.uniform(.85,1.15); side=ax.orthogonal().normalized(); side.rotate(Matrix.Rotation(a,3,ax)); d=(side*(1.15-.6*t)+ax*(.45+.9*t)).normalized(); e=p+d*L
        tube(V,F,M,U,[p,p+d*L*.5+ax*.01,e],.007*s,.006*s,2,5)
        m=Matrix.Translation(e)@d.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Rotation(R.random()*6,4,'Z')@Matrix.Scale(s*R.uniform(.62,.8),4); add_flower(V,F,M,U,m,R)
    for i in range(12):
        a=i*2.4; r=.05*s*math.sqrt(i/12); side=ax.orthogonal().normalized(); side.rotate(Matrix.Rotation(a,3,ax)); p=top+side*r+ax*(.07-.5*r)*s; b=len(V); 
        for z,q in((-.035,.004),(-.015,.016),(.012,.017),(.034,.004)):
            for k in range(6): V.append(p+ax*z*s+(side*math.cos(k*1.047)+ax.cross(side)*math.sin(k*1.047))*q*s); U.append((0,0))
        for j in range(3):
            for k in range(6): F.append((b+j*6+k,b+j*6+(k+1)%6,b+j*6+6+(k+1)%6,b+j*6+6+k)); M.append(2 if i%3 else 1)
def mustard(seed=1,h=4.4,branches=4,n=18,stem=True):
    R=random.Random(seed); V,F,M,U=[],[],[],[]; X=lambda a:R.uniform(-a,a)
    pts=[(0,0,0),(X(.1),X(.1),h*.35),(X(.14),X(.14),h*.7),(X(.18),X(.18),h)]; pts=[Vector(p) for p in spline(pts,5)]
    tube(V,F,M,U,pts,.045,.016,2); raceme(V,F,M,U,R,pts[-3],pts[-1]+Vector((0,0,.12)),n)
    for i in range(branches):
        p=pts[int(len(pts)*(.45+.11*i))]; a=i*2.2+R.random(); L=h*R.uniform(.24,.36); d=Vector((math.cos(a)*.42,math.sin(a)*.42,1)).normalized(); q=[p,p+Vector((math.cos(a)*.18,math.sin(a)*.18,L*.35)),p+d*L]
        q=[Vector(x) for x in spline(q,4)]; tube(V,F,M,U,q,.022,.011,2); raceme(V,F,M,U,R,q[-3],q[-1]+Vector((0,0,.08)),int(n*.65),.9)
    for i in range(9 if stem else 0):
        a=i*2.3; z=h*(.06+.075*i); p=pts[min(len(pts)-1,int(z/h*(len(pts)-1)))]; L=(1.35-.1*i)*R.uniform(.8,1.1)*h/4.4; b=len(V); nu,nv=4,10; droop=R.uniform(.5,1.1)
        for j in range(nv+1):
            t=j/nv; w=L*.2*math.sin(math.pi*min(1,t*.93+.05))**.8*(1+.22*math.sin(t*26))
            for k in range(nu+1):
                u=k/nu*2-1; x=L*t; zz=.75*x-droop*x*x/L+abs(u)*w*.35+.02*math.sin(t*17+u*3); V.append(p+Vector((math.cos(a)*x-math.sin(a)*u*w,math.sin(a)*x+math.cos(a)*u*w,zz))); U.append((k/nu,t))
        for j in range(nv):
            for k in range(nu): c=b+j*(nu+1)+k; F.append((c,c+1,c+nu+2,c+nu+1)); M.append(3)
    me=D.meshes.new(f'mustard{seed}'); me.from_pydata(V,[],F); l=me.uv_layers.new(); 
    for lp in me.loops: l.data[lp.index].uv=U[lp.vertex_index]
    for m in(petal_mat(),pbr('stamen',(.75,.45,.02),.6),pbr('stem',(.16,.27,.045),.5,sss=.15),leaf_mat()): me.materials.append(m)
    me.polygons.foreach_set('material_index',M); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.update(); return me
def put(me,loc=(0,0,0),rot=(0,0,0),s=1):
    o=D.objects.new(me.name,me); o.location=loc; o.rotation_euler=rot; o.scale=(s,)*3; C.scene.collection.objects.link(o); return o
def world(hdr,strength=1,rot=0,visible=True):
    w=D.worlds.new('w'); C.scene.world=w; w.use_nodes=True; N,L=w.node_tree.nodes,w.node_tree.links; e=N.new('ShaderNodeTexEnvironment'); e.image=D.images.load(PH+hdr+'.hdr'); m=N.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value=(0,0,rot); t=N.new('ShaderNodeTexCoord'); L.new(t.outputs['Generated'],m.inputs[0]); L.new(m.outputs[0],e.inputs[0]); L.new(e.outputs[0],N['Background'].inputs[0]); N['Background'].inputs[1].default_value=strength; w.cycles_visibility.camera=visible
def area(loc,target,size,power,color=(1,1,1),sy=None,cam=False):
    l=D.lights.new('a','AREA'); l.energy=power; l.size=size; l.color=color
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=D.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=cam; C.scene.collection.objects.link(o); return o
def sun(direction,power,color=(1,.86,.66),angle=1.2):
    l=D.lights.new('sun','SUN'); l.energy=power; l.angle=math.radians(angle); l.color=color; o=D.objects.new('sun',l); o.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler(); C.scene.collection.objects.link(o); return o
def camera(loc,target,lens=70,f=4,focus=None,shift=(0,0)):
    c=D.cameras.new('cam'); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=24; c.shift_x,c.shift_y=shift; o=D.objects.new('cam',c); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); C.scene.collection.objects.link(o); C.scene.camera=o
    c.dof.use_dof=True; c.dof.aperture_fstop=f*.01 if False else f; c.dof.focus_distance=(Vector(focus or target)-Vector(loc)).length; return o
def plane(sx,sy,mat,loc=(0,0,0),rot=(0,0,0)):
    o=obj('plane',[(-sx,-sy,0),(sx,-sy,0),(sx,sy,0),(-sx,sy,0)],[(0,1,2,3)],mat,False); o.location=loc; o.rotation_euler=rot; return o
def render(path):
    C.scene.render.filepath=path; bpy.ops.render.render(write_still=True)

JL=[(336,666),(480,665),(522,680),(560,728),(622,786),(740,846),(786,880),(797,930),(797,1190),(786,1222),(330,1227),(300,1212),(283,1130),(275,1000),(284,860),(306,730)]
def jar(brand='k',h=3.9):
    d=json.load(open(WEB+'jar.json')); p=d['position']; fl=-1 if brand=='f' else 1
    v=[(fl*p[i]/1000,-p[i+2]/1000,p[i+1]/1000) for i in range(0,len(p),3)]; ix=d['index']; f=[(ix[i],ix[i+1],ix[i+2])[::fl] for i in range(0,len(ix),3)]
    m,t,b=node_mat('hdpe'+brand); lo,hi={'k':(LIN('b8060c'),LIN('c4080d')),'f':(LIN('8a7a08'),LIN('e8b800')),'s':(LIN('8e120a'),LIN('d0200f'))}[brand]
    if t:
        N,L=t.nodes,t.links; o=N.new('ShaderNodeTexCoord'); x=N.new('ShaderNodeSeparateXYZ'); r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=9.0; r.inputs[2].default_value=9.12; c=N.new('ShaderNodeMix'); c.data_type='RGBA'; c.inputs[6].default_value=(*lo,1); c.inputs[7].default_value=(*hi,1)
        L.new(o.outputs['Object'],x.inputs[0]); L.new(x.outputs['Z'],r.inputs[0]); L.new(r.outputs[0],c.inputs[0]); L.new(c.outputs[2],b.inputs['Base Color'])
        b.inputs['Roughness'].default_value=.33; b.inputs['Subsurface Weight'].default_value=.35; b.inputs['Subsurface Radius'].default_value=(.8,.5,.1); b.inputs['Subsurface Scale'].default_value=.3; b.inputs['Coat Weight'].default_value=.25; b.inputs['Coat Roughness'].default_value=.2
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.2; u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.12; u.inputs['Distance'].default_value=.2; L.new(o.outputs['Object'],n.inputs[0]); L.new(n.outputs[0],u.inputs['Height']); L.new(u.outputs[0],b.inputs['Normal'])
    body=obj('jar',v,f,m); sm=body.modifiers.new('s','CORRECTIVE_SMOOTH'); sm.iterations=6; sm.use_only_smooth=True
    q=[(fl*(x-575)/100,(1303-y)/100) for x,y in spline(JL+[JL[0]],8)[:-1]]; x0,x1=min(a for a,_ in q),max(a for a,_ in q); z0,z1=min(a for _,a in q),max(a for _,a in q)
    l=obj('jl',[(a,-1.675,b) for a,b in q],[tuple(range(len(q)))[::fl][::-1]],image_mat('jl'+brand,LAB+f'{brand}_jar.png',.33,.3),False,[((a-x0)/(x1-x0),(b-z0)/(z1-z0)) for a,b in q])
    cx=fl*-2.3; cm=pbr('capmaroon',LIN('5c0d0b'),.35,0,.2,.2) if brand=='s' else pbr('capred',RED,.32,0,.25,.25)
    parts=[ridged('jc',.93,10.62,11.32,36,cm,.06),lathe('jr',[(0,10.2),(1.0,10.2),(1.03,10.24),(1.0,10.58),(.95,10.62),(0,10.62)],cm),lathe('jn',[(0,9.8),(.95,9.8),(.86,10.1),(.8,10.3),(0,10.3)],m)]
    for o in parts: o.location.x=cx
    g=group('jar'+brand,[body,l]+parts); g.scale=(h/11.37,)*3; return g
def rbox(w,d,h,r,mat,z=0,bev=.03,name='rb'):
    o=obj(name,[(x*w/2,y*d/2,zz) for zz in(z,z+h) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
    if r:
        bm=bmesh.new(); bm.from_mesh(o.data); es=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)>h*.5]; bmesh.ops.bevel(bm,geom=es,offset=r,segments=8,affect='EDGES',profile=.5); bm.to_mesh(o.data); bm.free(); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3; b.limit_method='ANGLE'; b.angle_limit=.6; b.harden_normals=True
    return o
def steel(name='steel',rough=.24,bump=.05,color=(.62,.61,.59)): return pbr(name,color,rough,1)
def card(path,w,h,mat,loc,name='card'):
    x,y,z=loc; return obj(name,[(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)],[(0,1,2,3)],mat,False,[(0,0),(1,0),(1,1),(0,1)])
def tin(brand='f',h=4.4):
    W,H=2.75,4.0; st=steel('tinplate',.27,.004,(.72,.71,.69)); red=pbr('capred',RED,.32,0,.25,.25); y=-W/2
    P=[rbox(W,W,H,.26,st,0,.02),rbox(W+.07,W+.07,.09,.29,st,0,.03),rbox(W+.12,W+.12,.44,.31,red,H-.06,.05)]
    for w,hh,dp in((W*.87,H*.87,.05),(W*.79,H*.8,-.02)): # pressed panel
        f=rbox(w,.05,hh,0,st,H*.475-hh/2,.024); f.location.y=y-(.01 if dp>0 else .022); P.append(f)
    P.append(card('',W*.755,W*.755*4/3,image_mat('tl'+brand,LAB+f'{brand}_tin.png',.3,.4),(0,y-.052,H*.475))); P.append(card('',2.3,.2875,image_mat('lid',LAB+'lid.png',.32,.3),(0,-(W+.12)/2-.004,H+.16)))
    g=group('tin',P); g.scale=(h/4.4,)*3; return g
def carton(w=2.6,d=1.9,h=1.75):
    m=scan('kraft','cardboard_box_01x',1) if 0 else pbr('kraft',(.42,.245,.12),.82,bump=.12,scale=60); b=rbox(w,d,h,0,m,0,.03)
    p,t,s=node_mat('print')
    if t:
        i=t.nodes.new('ShaderNodeTexImage'); i.image=D.images.load(LAB+'cartonprint.png'); x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(.42,.245,.12,1); t.links.new(i.outputs[0],x.inputs[6]); t.links.new(x.outputs[2],s.inputs['Base Color']); s.inputs['Roughness'].default_value=.82
    c=card('',w*.94,h*.94,p,(0,-d/2-.004,h/2)); tp=rbox(w+.01,.3,.008,0,pbr('tape',(.5,.33,.17),.22,0,.6),h,0); return group('carton',[b,c,tp])
def stream(pts,r,mat,t=0,waves=5,amp=.13,name='stream',seg=20):
    """a falling thread of oil; the ripple travels one whole wave per loop, so films repeat without a jump"""
    P=[Vector(p) for p in spline(pts,14)]; V=[];F=[]; n=len(P)
    for i,p in enumerate(P):
        d=(P[min(n-1,i+1)]-P[max(0,i-1)]).normalized(); x=d.orthogonal().normalized(); y=d.cross(x); u=i/(n-1); rr=r*(1.25-.5*u**.5)*(1+amp*math.sin(2*math.pi*(waves*u-t))+amp*.5*math.sin(2*math.pi*(waves*2.3*u-2*t)+1)); 
        if u>.96: rr*=1+3*(u-.96)/.04
        off=x*math.sin(2*math.pi*(1.5*u-t))*r*.18*u
        for k in range(seg): a=k/seg*2*math.pi; V.append(p+off+x*math.cos(a)*rr+y*math.sin(a)*rr)
    for i in range(n-1):
        for k in range(seg): F.append((i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k))
    F+= [tuple(range(seg))[::-1],tuple(range((n-1)*seg,n*seg))]
    o=D.objects.get(name)
    if o: o.data.vertices.foreach_set('co',[c for v in V for c in v]); o.data.update(); return o
    return obj(name,V,F,mat)
def oil_pool(r,z,mat,centre,t=0,name='pool',depth=.3,amp=.012,n=90,seg=140,foot=.8):
    """open oil with rings spreading from where the stream lands"""
    V=[];F=[]; cx,cy=centre
    for j in range(n+1):
        q=r*(j/n)
        for k in range(seg):
            a=2*math.pi*k/seg; x,y=q*math.cos(a),q*math.sin(a); d=math.hypot(x-cx,y-cy); V.append((x,y,z+amp*math.sin(2*math.pi*(d*3.2-2*t))*math.exp(-d*1.7)*(1-(q/r)**6)))
    for j in range(n):
        for k in range(seg): F.append((j*seg+k,(j+1)*seg+k,(j+1)*seg+(k+1)%seg,j*seg+(k+1)%seg))
    b=len(V)
    for k in range(seg): a=2*math.pi*k/seg; V.append((r*foot*math.cos(a),r*foot*math.sin(a),z-depth))
    for k in range(seg): F.append((n*seg+k,b+k,b+(k+1)%seg,n*seg+(k+1)%seg))
    F.append(tuple(range(b,b+seg))[::-1]); o=D.objects.get(name)
    if o: o.data.vertices.foreach_set('co',[c for v in V for c in v]); o.data.update(); return o
    return obj(name,V,F,mat)
def cam_reset():
    for o in [o for o in D.objects if o.type=='CAMERA']: D.objects.remove(o)
def shot(variant,target,H,az=0,el=6,lens=82,f=.32,focus=None,up=.13,side=.30,Hl=None):
    """same set, two cameras: p = phone (subject in the upper part), l = desktop (subject on the right)"""
    cam_reset()
    if variant=='l': H=Hl or H*.66
    d=H*lens/24; a,e=math.radians(az),math.radians(el); T=Vector(target); loc=T+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*d
    return camera(loc,T,lens,f,focus or target,(0,-up) if variant=='p' else (-side*9/16*1.0,0))

def marble(name='slab'):
    """polished white marble slab with thin honey veins"""
    m,t,b=node_mat(name)
    if t is None: return m
    N,L=t.nodes,t.links; tc=N.new('ShaderNodeTexCoord'); col=None
    def vein(sc,seed,w,c,prev):
        n=N.new('ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['W'].default_value=seed; n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.55; n.inputs['Distortion'].default_value=.7; L.new(tc.outputs['Object'],n.inputs['Vector'])
        a=N.new('ShaderNodeMath'); a.operation='SUBTRACT'; a.inputs[1].default_value=.5; L.new(n.outputs[0],a.inputs[0]); q=N.new('ShaderNodeMath'); q.operation='ABSOLUTE'; L.new(a.outputs[0],q.inputs[0]); r=N.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value=0; r.inputs[2].default_value=w; r.inputs[3].default_value=.75; r.inputs[4].default_value=0; L.new(q.outputs[0],r.inputs[0])
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[7].default_value=(*c,1); L.new(r.outputs[0],x.inputs[0]); 
        if prev: L.new(prev,x.inputs[6])
        else: x.inputs[6].default_value=(.84,.80,.745,1)
        return x.outputs[2]
    col=vein(.35,1,.10,(.74,.67,.58),None); col=vein(.55,4,.012,(.55,.38,.22),col); col=vein(1.3,9,.008,(.68,.55,.42),col)
    L.new(col,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.13; b.inputs['Coat Weight'].default_value=.4; return m
