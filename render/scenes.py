import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from kit import *
R=random
def marble_room(bars=True):
    world('brown_photostudio_02',.38,1.2); plane(24,50,marble()); plane(34,16,pbr('wall',(.80,.765,.71),.9,bump=.15,scale=6),(0,8,0),(math.pi/2,0,0)); sun((.75,.62,-.62),4.4)
    dark=pbr('gobo',(.02,.02,.02),1)
    for i in range(5): o=plane(.34,14,dark,(-9.5+i*2.7,-4.5,8.5-i*.4),(0,.8,.5)); o.visible_camera=False
    area((-5,-3,6),(0,0,1.6),3,120,(1,.95,.88)); area((4.5,2.5,3.2),(0,0,1.8),1.4,150,(1,.85,.62),4)
def flowers(places):
    fl=[mustard(k,3.0,3,16) for k in(1,2)]
    for i,(x,y,r,s) in enumerate(places): put(fl[i%2],(x,y,-.6),(0,r,i),s)
def spill(x,y,n,z=.042):
    out=[]
    while len(out)<n:
        r=abs(R.gauss(0,1))**1.5*.75; a=R.random()*6.283; p=(x+math.cos(a)*r*1.25,y+math.sin(a)*r)
        if p[1]<-1.0 and all((p[0]-q[0])**2+(p[1]-q[1])**2>(z*1.9)**2 for q in out): out.append((*p,z,1))
    return out
def hero(v):
    marble_room()
    for b,x,y,h in(('f',-1.18,.55,3.1),('k',0,0,3.65),('s',1.18,.55,3.1)): g=bottle(b,h); g.location=(x,y,0); g.rotation_euler.z=x*.1
    scatter(seed_mesh(),spill(-.85,-1.75,150))
    sp=[mustard(k,2.6,3,15) for k in(9,11,12)]
    for i,(x,y,z,a) in enumerate([(-4.3,.9,.25,-1.35),(-4.2,1.9,.6,-1.6),(-4.6,.2,.2,-1.75),(-4.4,2.6,1.0,-1.45),(4.3,.9,.25,1.35),(4.2,1.9,.6,1.6),(4.6,.2,.2,1.75),(4.4,2.6,1.0,1.45)]): put(sp[i%3],(x,y,z),(-1.42,0,a),.95)
    put(sp[1],(3.6,-1.5,.14),(-1.5,0,1.9),.6)
    
    def step(t): k=ss(t,0,1); shot(v,(0,0,1.72),9.9-.6*k,-11+22*k,7+2*k,f=.34,focus=(0,-.4,1.7),Hl=5.4-.4*k)
    return step
def field(v):
    world(sys.argv[7] if len(sys.argv)>7 else 'bloem_field_sunrise',1.1,float(sys.argv[8]) if len(sys.argv)>8 else 0); plane(60,60,scan('soil','farm_soil',.25,1,0,tint=(.9,.72,.55)),(0,40,0)); sun((-.35,-.75,-.42),4.2,(1,.88,.68),1.5)
    P=[mustard(k,4.3,4,20) for k in range(5)]
    for i in range(900):
        y=-1.5+58*(i/900)**1.6; w=4+y*.42; x=R.uniform(-w,w)
        if y<.8 and abs(x-(0 if v=='p' else .2))<.9: continue
        put(P[i%5],(x,y,0),(R.gauss(0,.05),R.gauss(0,.05),R.random()*6.3),R.uniform(.78,1.06))
    put(P[1],(-.15,-3.0,0),(0,.05,.6),1.04); put(P[3],(1.15,-2.2,0),(0,-.06,2.2),.96); put(P[4],(-1.5,-2.1,0),(0,-.02,4),.92)
    pl=[(o,tuple(o.rotation_euler),o.location.copy()) for o in D.objects if o.name.startswith('mustard')]
    def step(t):
        k=ss(t,0,1)
        for o,r,l in pl: w=.055*math.sin(math.pi*(k-.5)+l.y*.12+l.x*.25); o.rotation_euler=(r[0],r[1]+w,r[2]); o.rotation_mode='ZXY' if 0 else 'XYZ'
        shot(v,(-.22+.44*k,-2.8,4.0),4.9,-3+6*k,-1.5,70,.16,up=.04,Hl=3.6)
    return step
def bowl(name,R0,mat):
    s=R0/1.95; return lathe(name,[(r*s,z*s) for r,z in spline([(.01,.05),(.72,0),(.9,.05),(1.45,.48),(1.82,1.06),(1.92,1.24),(1.88,1.3),(1.78,1.24),(1.38,.7),(.7,.33),(.01,.26)],8)],mat,160)
def seedscene(v):
    world('photo_studio_loft_hall',1.1,2.4); plane(14,12,scan('table','wood_table_001',.17,.8,.05)); sun((.8,-.25,-.6),4,(1,.82,.6),1.5); area((-4,-4,5),(0,0,1),2,110)
    wd=scan('bowlwood','kitchen_wood',.35,.6,.0,tint=(1.25,.66,.36),box=True); bowl('bowl',1.95,wd)
    top=lambda r:1.12+.62*max(0,math.cos(min(1,r/1.72)*math.pi/2))**1.15; pl=[]
    for l,(n,o) in enumerate(((3000,0),(1500,.05))):
        for i in range(n): r=1.68*math.sqrt(R.random()); a=R.random()*6.283; pl.append((math.cos(a)*r,math.sin(a)*r,top(r)-.02+o*R.random()+R.uniform(-.02,.02),R.uniform(.85,1.1)))
    sm=seed_mesh(r=.05); scatter(sm,pl); lathe('fillr',[(0,1.68),(.6,1.52),(1.2,1.22),(1.66,1.02)],pbr('under',(.01,.005,.004),1))
    scatter(sm,spill(-1.2,-2.5,130,.05)+spill(1.8,-2.2,50,.05),'floor')
    sc=bowl('scoop',1.0,wd); sc.location=(-1.02,.1,4.0); sc.rotation_euler=(0,1.72,0); scatter(sm,[(-.5+R.uniform(-.22,.12),.1+R.gauss(0,.22),3.42+R.uniform(-.06,.16),1) for _ in range(260)],'lip')
    n=230; q=[(R.random(),R.gauss(0,.11),R.gauss(0,.12),R.random()*6) for _ in range(n)]; fall=scatter(sm,[(0,0,0,1)]*n,'fall')
    put(mustard(9,2.2,2,15,False),(2.3,-1.5,.15),(1.4,0,.9),.85)
    def step(t):
        for o,(p,x,y,a) in zip(fall,q): u=(p+t)%1; o.location=(-.42+.55*u+x*(.5+u),.1+y*(.5+u),3.45-1.85*u*u-.1*u); o.rotation_euler=(a+u*6.283,a,0)
    shot(v,(-.05,0,2.15),7.6,8,13,f=.26,focus=(0,-.5,1.7)); return step
def bolts(places,r,axis,mat):
    for p in places:
        o=lathe('bolt',[(0,0),(r,0),(r,.09),(r*.85,.11),(0,.11)],mat,6); o.data.polygons.foreach_set('use_smooth',[False]*len(o.data.polygons)); o.location=p; o.rotation_euler=axis; b=o.modifiers.new('b','BEVEL'); b.width=.008; b.segments=2
def cyl(r,p,q,mat,name='cyl',seg=96,bev=.015):
    p,q=Vector(p),Vector(q); L=(q-p).length; o=lathe(name,[(0,0),(r-bev,0),(r,bev),(r,L-bev),(r-bev,L),(0,L)],mat,seg); o.location=p; o.rotation_euler=(q-p).to_track_quat('Z','Y').to_euler(); return o
def paint(name,c): return pbr(name,c,.36,0,.35,bump=.10,scale=7)
def press(v):
    world('industrial_workshop_foundry',.55,2.6); st=steel(rough=.24,bump=.012); dk=steel('darksteel',.38,.15,(.22,.21,.2)); gr=paint('machine',LIN('0e5a3c')); yl=paint('machy',LIN('e0a80c'))
    plane(20,20,scan('conc','concrete_floor_02',.16,.8,-.12),(0,0,-1.2)); area((-4,-5,7),(0,0,2),2.5,420,(1,.93,.84)); area((5,2,4),(0,0,2),1.5,260,(1,.8,.55),4)
    # gearbox, bearing block, bed
    a=rbox(1.5,2.0,2.7,.12,gr,1.0,.06); a.location.x=-2.75; b=rbox(.7,1.8,2.3,.12,gr,1.0,.06); b.location.x=2.25; rbox(7.2,2.3,.34,.05,gr,.72,.05); rbox(3.9,1.5,.1,.04,st,1.3,.02).location.x=-.05
    for x in(-3.0,3.0): rbox(.42,1.9,1.94,.04,gr,-1.2,.03).location.x=x
    rbox(5.8,.12,1.5,0,gr,-.9,.02).location.y=.75
    bolts([(-3.3+i*1.1,-1.02,1.3+k*2.0) for i in(0,1) for k in(0,1)]+[(2.0+i*.5,-.92,1.3+k*1.7) for i in(0,1) for k in(0,1)],.12,(math.pi/2,0,0),st); cyl(.62,(-2.0,0,2.5),(-1.8,0,2.5),st)
    # barrel: steel bars with fine slits, clamped by heavy rings
    for i in range(30):
        an=i/30*2*math.pi; o=rbox(3.8,.128,.12,0,st,-.06,.014); o.rotation_euler.x=an; o.location=(.05,-math.sin(an)*.66,2.5+math.cos(an)*.66)
    cyl(.6,(-1.85,0,2.5),(1.95,0,2.5),liquid('film',dens=30)) 
    for x in(-1.35,-.45,.45,1.35):
        o=lathe('ring',spline([(.75,-.13),(.96,-.13),(1.0,-.09),(1.0,.09),(.96,.13),(.75,.13)],2)+[(.75,-.13)],gr,96); o.location=(x,0,2.5); o.rotation_euler.y=math.pi/2
        bolts([(x-.0,-1.0,2.5)],.13,(math.pi/2,0,0),st); rbox(.3,.34,.34,0,gr,2.33,.03).location=(x,-.93,0)
    # hopper full of seed
    hp=lathe('hop',[(.34,0),(1.15,1.15),(1.2,1.5),(1.17,1.5),(1.12,1.17),(.31,.02),(.34,0)],st,4); hp.rotation_euler.z=math.pi/4; hp.location=(-1.0,0,3.3); hp.data.polygons.foreach_set('use_smooth',[False]*len(hp.data.polygons)); hp.modifiers.new('b','BEVEL').width=.02; rbox(.6,.6,.5,.04,gr,3.05,.03).location.x=-1.0
    sm=seed_mesh(r=.05); scatter(sm,[(-1.0+R.uniform(-.73,.73),R.uniform(-.73,.73),4.62+R.uniform(-.05,.1),1) for _ in range(1500)]); rbox(1.5,1.5,.05,0,pbr('under',(.01,.005,.004),1),4.55,0).location.x=-1.0
    # beads and threads of fresh oil under the barrel, collecting tray, spout, steel pail
    oil=liquid(); thr=liquid('thread',(.90,.70,.02),26); xs=[-1.0+i*.29 for i in range(9)]
    tr=rbox(3.7,1.45,.04,0,oil,1.45,.01); tr.location.x=-.05
    for y in(-.74,.74): rbox(3.9,.05,.3,0,st,1.36,.015).location.y=y
    rbox(.62,.9,.05,0,st,1.3,.015).location=(.55,-1.05,0)
    pail=lathe('pail',spline([(.01,.02),(.95,.02),(1.0,.08),(1.12,1.0),(1.18,1.05),(1.13,1.08),(1.08,1.0),(.95,.12),(.01,.08)],6),st,140); pail.location=(.55,-1.75,-1.1); rbox(3.2,2.2,.1,0,gr,-1.22,.02).location=(.55,-1.75,0)
    def step(t):
        for i,x in enumerate(xs): 
            if i!=5: stream([(x,-.2-.1*(i%3),1.86),(x,-.2-.1*(i%3),1.65),(x,-.2-.1*(i%3),1.47)],.026+.01*(i%2),thr,(t+i*.37)%1,2,.18,f'th{i}',12)
        stream([(.55,-1.42,1.36),(.55,-1.6,1.3),(.55,-1.72,.95),(.55,-1.75,.2),(.55,-1.75,-.42)],.11,oil,t,5,.12)
        p=oil_pool(1.03,-.40,oil,(0,0),t,depth=.5); p.location=(.55,-1.75,0)
    shot(v,(.12,-.6,1.75),9.0,16,14,f=.4,focus=(.4,-1.2,1.6),up=.12,Hl=6.6); return step
def filt(v):
    world('industrial_workshop_foundry',.8,4.4); st=steel(rough=.24,bump=.008); plane(20,20,scan('conc','concrete_floor_02',.16,.8,-.12),(0,0,-.35)); area((-4,-4,7),(0,0,3),2.2,420,(1,.95,.88)); area((3.5,4.5,4.5),(0,0,2.5),2.6,900,(1,.88,.68),5); area((-3.5,4,2),(0,0,1.5),2,420,(1,.95,.85),4)
    gl=liquid('glass',dens=0,ior=1.5); raw=liquid('raw',(.62,.36,.02),7); mid=liquid('mid',(.87,.62,.02),5.5); fine=liquid('fine',(.955,.835,.02),2.6); t1=liquid('t1',(.80,.55,.02),24); t2=liquid('t2',(.90,.72,.02),20); cloth=scan('cloth','hessian_230',1.1,1,0,tint=(2.6,2.35,2.0),box=True)
    slab=scan('bench','kitchen_wood',.35,.6,0,tint=(1.15,.68,.40),box=True); rbox(5.2,3.4,.35,.1,slab,-.35,.04)
    lathe('jarglass',spline([(.01,.0),(1.0,.0),(1.12,.05),(1.16,.2),(1.16,1.75),(1.19,1.82),(1.16,1.87),(1.10,1.82),(1.09,1.7),(1.09,.24),(1.03,.12),(.01,.1)],7),gl,180)
    for zz in(2.62,4.15):
        lathe('sieve',spline([(1.22,0),(1.27,0),(1.28,.04),(1.28,.62),(1.33,.66),(1.30,.71),(1.24,.69),(1.23,.6),(1.22,.04)],5)+[(1.22,0)],st,180).location.z=zz
        lathe('clothb',spline([(.01,-.17),(.5,-.14),(1.0,-.03),(1.24,.06)],8),cloth,120).location.z=zz; lathe('band',[(1.285,.16),(1.31,.17),(1.31,.29),(1.285,.30)],cloth,120).location.z=zz
        cyl(.05,(1.27,.35,zz+.3),(1.8,.75,zz+.3),st); rbox(.24,.24,.3,.03,st,zz+.15,.02).location=(1.8,.75,0)
    cyl(.075,(1.8,.75,0),(1.8,.75,6.0),st); cyl(.3,(1.8,.75,0),(1.8,.75,.09),st)
    cyl(.17,(0,0,5.55),(0,0,6.1),st); lathe('elb',spline([(0,-.22),(.22,-.2),(.25,0),(.22,.2),(0,.22)],5),st).location=(0,0,6.2); cyl(.17,(0,0,6.2),(-3.4,.8,6.2),st)
    lathe('rawfill',[(0,-.12),(.5,-.1),(1.0,.0),(1.215,.08),(1.215,.1),(0,.1)],raw,140).location.z=4.15; lathe('midfill',[(0,-.12),(.5,-.1),(1.0,.0),(1.215,.08),(1.215,.1),(0,.1)],mid,140).location.z=2.62
    pts=[(math.cos(a)*r,math.sin(a)*r,-.17+.14*r*r) for r,n in((.0,1),(.34,5),(.68,9)) for a in [k/n*6.283+.3 for k in range(n)]]
    def step(t):
        stream([(0,0,5.55),(0,0,5.2),(0,0,4.68)],.12,raw,t,3,.12,'in'); p=oil_pool(1.215,4.66,raw,(0,0),t,'poolA',.4,.012,60,foot=1); oil_pool(1.215,3.1,mid,pts[3][:2],t,'poolB',.37,.008,60,foot=1); oil_pool(1.10,1.3,fine,pts[8][:2],t,'poolC',1.19,.010,60,foot=1)
        for i,(top,bot,m) in enumerate(((4.15,3.1,t1),(2.62,1.3,t2))):
            for j,(x,y,z) in enumerate(pts): stream([(x,y,top+z),(x*.98,y*.98,top+z-.3),(x*.96,y*.96,bot)],.032,m,(t+j*.31)%1,2,.10,f's{i}_{j}',12)
    shot(v,(.1,0,2.95),10.4,8,11,f=.36,up=.11,Hl=7.2); return step
def fillline(v):
    world('industrial_workshop_foundry',.75,.9); st=steel(rough=.24,bump=.012); area((-5,-5,8),(0,0,2),3,520,(1,.96,.9)); area((4,4,5),(0,0,2),2.5,420,(1,.88,.7),4); plane(20,20,scan('conc','concrete_floor_02',.16,.8,-.12),(0,0,-2.2))
    rbox(16,2.0,.5,0,st,-.62,.04); belt=pbr('belt',(.035,.037,.04),.42,bump=.1)
    for i in range(46): rbox(.315,1.56,.1,0,belt,-.1,.018).location.x=-7.3+i*.325
    for y in(-.88,.88):
        cyl(.045,(-8,y,.95),(8,y,.95),st); 
        for x in(-4.35,-1.45,1.45,4.35): cyl(.035,(x,y,-.4),(x,y,.95),st)
    S=1.45; f=1.0; g=bottle('k',3.4*f,cap=None,fill=40); g.location=(-2*S,0,0); a=bottle('k',3.4*f,cap=None,fill=560); a.location=(-S,0,0)
    for k in(0,1,2,3): b=bottle('k',3.4*f); b.location=(k*S,0,0); b.rotation_euler.z=.08*(k%2)
    for x in(-2.2,.72): rbox(.2,.2,6.2,.02,st,-.4,.02).location=(x,1.25,0)
    rbox(3.6,.75,.62,.05,paint('machr',LIN('b00a10')),5.0,.05).location=(-.74,1.0,0)
    for x in(-S,0): rbox(.42,1.3,.34,.03,st,4.72,.03).location=(x,.35,0)
    cyl(.17,(-S,0,3.95),(-S,0,4.8),st); lathe('noz',[(0,3.62),(.075,3.62),(.085,3.66),(.12,3.9),(.17,3.98),(0,4.0)],st).location.x=-S; cyl(.24,(0,0,3.62),(0,0,4.8),st); cyl(.05,(-S-.1,0,4.35),(-S-1.1,.8,5.0),pbr('hose',(.02,.02,.02),.4))
    oil=liquid('pourf',(.90,.70,.02),13)
    def step(t): stream([(-S,0,3.62),(-S,0,3.2),(-S,0,560*PX-.01)],.055,oil,t,6,.14)
    shot(v,(-.45,0,2.35),8.6,14,7,f=.3,focus=(-1.0,-.4,2),up=.13,Hl=6.4,side=.2); return step
def packs(v):
    marble_room()
    def at(o,x,y,z=0,r=0): o.location=(x,y,z); o.rotation_euler.z=r
    at(carton(),1.55,2.3,0,-.06); at(carton(),-1.35,2.6,0,.05); at(carton(),.3,2.5,1.76,.03); at(tin('f',3.6),-1.75,.55,0,.16); at(jar('k',3.3),1.75,.6,0,-.14); at(jar('f',2.55),.22,.15,0,.03)
    at(bottle('s',2.6),-.85,-.95); at(bottle('k',2.0,1.08),1.15,-1.0); at(bottle('f',1.55,1.28,'red',930),-1.65,-1.45); at(bottle('k',1.15,1.42,'red',900),.3,-1.55)
    scatter(seed_mesh(),spill(1.7,-2.3,120)); 
    def step(t): k=ss(t,0,1); shot(v,(0,0,1.75),13.0-.6*k,-7+14*k,9,f=.5,focus=(0,-.8,1.4),Hl=6.4-.3*k)
    return step
def kitchen(v):
    world('photo_studio_loft_hall',.75,.35); iron=pbr('iron',(.022,.02,.019),.34,.85,bump=.22,scale=22); st=steel(rough=.26,bump=.05); blk=pbr('enamel',(.012,.012,.013),.12,0,1); plane(12,8,scan('counter','wood_table_001',.15,.8,.05),(0,0,-.55)); area((-4,-3,6),(0,0,1.5),2,260,(1,.93,.84)); area((3.5,3.5,4),(0,0,2),1.6,360,(1,.74,.45),4)
    rbox(5.4,4.2,.5,.12,st,-.55,.05); rbox(4.9,3.7,.05,.1,blk,-.05,.02); lathe('burner',spline([(0,.0),(.75,.0),(.8,.06),(.78,.2),(.6,.26),(0,.27)],4),iron,96); lathe('brass',[(.3,.26),(.74,.21),(.76,.25),(.7,.31),(.3,.33)],pbr('brass',(.7,.45,.16),.3,1))
    for i in range(4):
        a=i*math.pi/2+.5; o=rbox(1.25,.13,.13,0,iron,.62,.03); o.rotation_euler.z=a; o.location=(math.cos(a)*1.15,math.sin(a)*1.15,0); cyl(.075,(math.cos(a)*1.65,math.sin(a)*1.65,0),(math.cos(a)*1.65,math.sin(a)*1.65,.66),iron)
    lathe('kadhai',spline([(.01,.76),(.55,.78),(1.25,1.08),(1.75,1.68),(1.95,2.02),(2.0,2.07),(1.92,2.08),(1.67,1.7),(1.18,1.16),(.52,.87),(.01,.85)],8),iron,180)
    for s in(-1,1): V,F,M,U=[],[],[],[]; tube(V,F,M,U,[Vector(p) for p in spline([(s*1.85,-.42,1.95),(s*2.2,-.4,2.05),(s*2.38,-.2,2.12),(s*2.38,.2,2.12),(s*2.2,.4,2.05),(s*1.85,.42,1.95)],8)],.075,.075,0,16); obj('handle',V,F,iron)
    b=bottle('k',3.3,cap=None,fill=1118); th=1.98; mouth=Vector((-.38,0,4.55)); tip=Vector((math.sin(th)*3.09,0,math.cos(th)*3.09)); b.location=mouth-tip; b.rotation_euler=(0,th,0)
    for o in b.children:
        if o.name.startswith('label'): o.rotation_euler.z+=.95
    oil=liquid('pourk',(.90,.71,.02),10); hot=liquid('hot',(.93,.77,.02),3); sm=seed_mesh(r=.047); n=130; q=[(R.random()*6.28,.35+1.15*math.sqrt(R.random()),R.random(),(R.random()*.7+.2) if i%4==0 else 0) for i in range(n)]; sd=scatter(sm,[(0,0,0,1)]*n,'pop')
    fm=D.materials.new('flame'); fm.use_nodes=True; N,L=fm.node_tree.nodes,fm.node_tree.links; N.clear(); O=N.new('ShaderNodeOutputMaterial'); E=N.new('ShaderNodeEmission'); T=N.new('ShaderNodeBsdfTransparent'); X=N.new('ShaderNodeMixShader'); lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; g=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); cr=N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.02,.10,1,1); cr.color_ramp.elements[1].color=(.35,.5,1,1); y=cr.color_ramp.elements.new(.8); y.color=(.08,.25,1,1); L.new(g.outputs['Generated'],sx.inputs[0]); L.new(sx.outputs[2],cr.inputs[0]); L.new(cr.outputs[0],E.inputs[0]); E.inputs[1].default_value=9; mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=.75; L.new(lw.outputs[1],mu.inputs[0]); L.new(mu.outputs[0],X.inputs[0]); L.new(T.outputs[0],X.inputs[1]); L.new(E.outputs[0],X.inputs[2]); L.new(X.outputs[0],O.inputs[0])
    fl=[lathe(f'fl{i}',spline([(.012,0),(.055,.06),(.06,.16),(.035,.3),(.002,.44)],5),fm,20) for i in range(30)]
    def step(t):
        stream([(-.44,0,4.60),(-.16,0,4.44),(.02,0,3.7),(.06,0,2.7),(.07,0,1.72)],.085,oil,t,6,.12); oil_pool(1.66,1.72,hot,(.07,0),t,depth=.55,amp=.02)
        for o,(a,r,p,h) in zip(sd,q): u=(p+t)%1; o.location=(math.cos(a)*r,math.sin(a)*r,1.73+h*4*u*(1-u)); o.rotation_euler=(a+6.283*u*(h>0),a,0)
        for i,o in enumerate(fl): a=i/30*6.283; k=1+.22*math.sin(6.283*(2*t)+i*2.4)+.1*math.sin(6.283*3*t+i*1.7); o.location=(math.cos(a)*.76,math.sin(a)*.76,.24); o.rotation_euler=(0,.62,a); o.scale=(1,1,k)
    shot(v,(-.5,0,2.3),10.2,10,14,f=.3,focus=(0,-.8,1.9),up=.12,Hl=6.7); return step
SC=[hero,field,seedscene,press,filt,fillline,packs,kitchen]
if __name__=='__main__':
    i,v,w,h,sp,out=int(sys.argv[1]),sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
    s=reset(w,h,sp); random.seed(7); st=SC[i](v)
    st(float(os.environ.get('T','.5')))
    import time; t=time.time(); render(out); print(SC[i].__name__,v,'render sec',round(time.time()-t,1),flush=True)
