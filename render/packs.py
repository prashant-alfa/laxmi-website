"""Kesariveer pack stills, and the turning-bottle frames for all three oils, on the same sunlit marble as the product photos."""
import sys,os,time; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); what=sys.argv[1:]; sys.argv=sys.argv[:1]
from scenes import *
from PIL import Image
def studio():
    world('brown_photostudio_02',.38,1.2); plane(24,50,marble()); plane(34,16,pbr('wall',(.80,.765,.71),.9,bump=.15,scale=6),(0,8,0),(math.pi/2,0,0)); sun((.75,.62,-.62),4.4); dark=pbr('gobo',(.02,.02,.02),1)
    for i in range(5): o=plane(.34,14,dark,(-9.5+i*2.7,-4.5,8.5-i*.4),(0,.8,.5)); o.visible_camera=False
    area((-5,-3,6),(0,0,1.6),3,120,(1,.95,.88)); area((4.5,2.5,3.2),(0,0,1.8),1.4,150,(1,.85,.62),4)
    sp=[mustard(k,2.6,3,15) for k in(9,11,12)]
    for i,(x,y,z,a) in enumerate([(-4.4,2.2,.3,-1.35),(-4.5,3.2,.7,-1.6),(4.4,2.2,.3,1.35),(4.5,3.2,.7,1.6)]): put(sp[i%3],(x,y,z),(-1.42,0,a),.95)
    scatter(seed_mesh(),spill(-1.5,-1.3,90)+spill(1.7,-1.0,25))
def pack(brand,n):
    if n<2: return bottle(brand,(1.9,2.4)[n],(1.42,1.28)[n],'red',(900,930)[n]),(1.9,2.4)[n]
    if n<4: return bottle(brand,(3.0,3.7)[n-2],(1.06,1)[n-2]),(3.0,3.7)[n-2]
    if n<6: return jar(brand,(3.0,3.6)[n-4]),(3.0,3.6)[n-4]
    return tin(brand,(3.6,3.8)[n-6]),(3.6,3.8)[n-6]
W0=HERE+'/packs'; os.makedirs(W0,exist_ok=True)
for w in what:
    kind,b=w[0],w[1]; s=reset(720 if kind=='s' else 600,960 if kind=='s' else 800,30 if kind=='s' else 20); s.cycles.adaptive_threshold=.04; random.seed(5); studio()
    if kind=='s':
        n=int(w[2]); g,h=pack(b,n)
        if n>5: g.rotation_euler.z=.16
        cam_reset(); H=max(3.6,h*1.26); shot('p',(0,0,h*.5),H,0,7,f=.34,focus=(0,-.5,h*.5),up=.02); render(f'{W0}/{b}-{n}.jpg'); print(w,flush=True)
    else:
        g,h=pack(b,3); shot('p',(0,0,h*.5),h*1.26,0,7,f=.34,focus=(0,-.5,h*.5),up=.02); s.render.use_border=True; s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=.2,.8,0,1
        lab=[o for o in g.children if o.name.startswith('label')][0]; r0=lab.rotation_euler.z; s.render.use_crop_to_border=True; base=None; s.render.image_settings.file_format='PNG'
        s.render.use_border=False; s.cycles.samples=40; render(S+'/pk.png'); base=Image.open(S+'/pk.png').convert('RGB'); s.cycles.samples=20; s.render.use_border=True
        from PIL import ImageFilter
        for k in range(36):
            g.rotation_euler.z=k/36*2*math.pi; t=time.time(); render(S+'/pk.png'); im=Image.open(S+'/pk.png').convert('RGB'); m=Image.new('L',im.size,0); m.paste(255,(8,0,im.width-8,im.height)); m=m.filter(ImageFilter.GaussianBlur(4)); f=base.copy(); f.paste(im,(round(.2*600),0),m); f.save(f'{W0}/turn-{b}-{k:02d}.jpg',quality=95); print(w,k,round(time.time()-t,1),flush=True)
