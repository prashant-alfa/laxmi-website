"""python3 film.py SCENE VARIANT  -> frames/<scene>_<variant>/0000.jpg …  Safe to stop and restart: finished frames are kept."""
import sys,os,time; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); i,v=int(sys.argv[1]),sys.argv[2]; LIM=int(sys.argv[3]) if len(sys.argv)>3 else 999
sys.argv=sys.argv[:1]
from factory import *
from bpy_extras.object_utils import world_to_camera_view as wcv
from PIL import Image, ImageFilter
SW=i in(0,1,6); N=24 if SW else 30; MILL=i in(3,4,5,8); W,H=((576,1024) if v=='p' else (1152,648)) if SW else ((720,1280) if v=='p' else (1280,720))
out=HERE+f'/frames/{i}_{v}'; os.makedirs(out,exist_ok=True); tmp=S+f'/tmp_{i}{v}.png'
s=reset(W,H,{0:18,6:18,1:12}.get(i,22)); s.cycles.adaptive_threshold=.05 if SW else .04; s.render.image_settings.file_format='PNG'; random.seed(7); step=SC[i](v); step(0); C.view_layer.update()
def go(p): s.render.filepath=p; bpy.ops.render.render(write_still=True); return Image.open(p).convert('RGB')
n=0
def save(im,k): im.save(f'{out}/t.jpg',quality=95,subsampling=0); os.replace(f'{out}/t.jpg',f'{out}/{k:04d}.jpg')
if SW:
    for k in range(N):
        if os.path.exists(f'{out}/{k:04d}.jpg') or n>=LIM: continue
        t0=time.time(); step(k/(N-1)); save(go(tmp),k); n+=1; print(i,v,k,round(time.time()-t0,1),flush=True)
else:
    mv=[o for o in D.objects if o.type=='MESH' and (o.name.startswith('mv') or any(c.name=='fall' for c in o.users_collection))] if MILL else [o for o in D.objects if o.type=='MESH' and (o.name.startswith(('stream','th','pool','in','fl')) and not o.name.startswith(('thread','film','flange','inner')) or o.name.startswith(('s0_','s1_')) or any(c.name in('pop','fall') for c in o.users_collection))]
    xs,ys=[],[]
    for t in(0,.25,.5,.75):
        step(t); C.view_layer.update()
        for o in mv:
            for q in list(o.data.vertices)[::7 if len(o.data.vertices)>700 else 3]: c=wcv(s,s.camera,o.matrix_world@q.co); xs.append(min(1,max(0,c.x))); ys.append(min(1,max(0,c.y)))
    m=.03; x0,x1,y0,y1=max(0,min(xs)-m),min(1,max(xs)+m),max(0,min(ys)-m),min(1,max(ys)+m); print(i,v,'moving area %.2f-%.2f %.2f-%.2f'%(x0,x1,y0,y1),flush=True)
    bp=f'{out}/base.png'
    if not os.path.exists(bp): t0=time.time(); step(0); s.cycles.samples=40 if MILL else 48; go(tmp).save(bp); s.cycles.samples=22; print('base',round(time.time()-t0,1),flush=True)
    base=Image.open(bp); s.render.use_border=True; s.render.use_crop_to_border=True; s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=x0,x1,y0,y1
    for k in range(N):
        if os.path.exists(f'{out}/{k:04d}.jpg') or n>=LIM: continue
        t0=time.time(); step(k/N); im=go(tmp); w,h=im.size; px,py=round(x0*W),H-round(y0*H)-h
        a=Image.new('L',(w,h),0); e=9; L=0 if px<=1 else e; T=0 if py<=1 else e; Rr=w if px+w>=W-1 else w-e; B=h if py+h>=H-1 else h-e
        big=Image.new('L',(w+60,h+60),0); big.paste(255,(30+L-(30 if not L else 0),30+T-(30 if not T else 0),30+Rr+(30 if Rr==w else 0),30+B+(30 if B==h else 0))); a=big.filter(ImageFilter.GaussianBlur(4)).crop((30,30,30+w,30+h))
        f=base.copy(); f.paste(im,(px,py),a); save(f,k); n+=1; print(i,v,k,round(time.time()-t0,1),flush=True)
