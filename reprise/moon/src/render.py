"""Read *only* saved Blender geometry and keyframes, rasterise in camera space."""
from pathlib import Path
import sys,os,json,importlib,ctypes as ct,argparse,time
sys.path[:0]=[os.path.abspath('src'),os.path.abspath('.tools/lib')]
import bpy
from mathutils import Matrix
from PIL import Image,ImageFilter,ImageDraw,ImageChops
import numpy as np
lib=ct.CDLL(os.path.abspath('.cache/depth.so'))
def ptr(a):return ct.c_void_p(a.ctypes.data)
class Model:
 def __init__(self,w,h,aa):
    self.w,self.h,self.aa=w,h,aa
    self.color=np.empty((h*aa,w*aa),np.uint8)
    self.depth=np.empty_like(self.color,dtype=np.float32)
    self.output=np.empty((h,w),np.uint8)
    self.s=bpy.context.scene;self.post=next(o for o in self.s.objects if 'split' in o.keys() and 'blur' in o.keys())
    self.dynamic=[];self.obs=[];counts=[];verts=[];indices=[]
    for o in self.s.objects:
        if o.type!='MESH' or o.hide_render:continue
        d=o.data
        nv=len(d.vertices);nf=len(d.loop_triangles)
        if not nv or not nf:continue
        self.obs.append(o)
        tone=int(255*max(0,min(1,o.active_material.diffuse_color[0]))+.5) if o.active_material else 0
        counts.append([nv,nf,tone])
        v=np.empty(nv*3,np.float32);d.vertices.foreach_get('co',v)
        ind=np.empty(nf*3,np.int32);d.loop_triangles.foreach_get('vertices',ind)
        if d.shape_keys or o.modifiers:self.dynamic.append((o,sum(map(len,verts)),nv*3))
        verts.append(v);indices.append(ind)
    self.count=np.array(counts,np.int32);self.xyz=np.concatenate(verts) if verts else np.empty(1)
    self.idx=np.concatenate(indices) if indices else np.empty(1)
    self.work=np.empty(max([len(v) for v in verts]+[1]),np.float32)
 def draw(self,view=None,scale=None,mode=0):
    aa=self.aa;w=self.w*aa;h=self.h*aa
    dg=bpy.context.evaluated_depsgraph_get()
    cam=self.s.camera.evaluated_get(dg)
    res=w/(scale if scale else cam.data.ortho_scale)
    m=Matrix(((res,0,0,w*.5-.5),(0,-res,0,h*.5-.5),(0,0,res,0),(0,0,0,1))) @ (view if view is not None else cam.matrix_world.inverted())
    persp=cam.data.type=='PERSP' and view is None
    if persp:
        m=cam.matrix_world.normalized().inverted()
        c=cam.data
        span=h if c.sensor_fit=='VERTICAL' else w
        focal=span*c.lens/(c.sensor_height if c.sensor_fit=='VERTICAL' else c.sensor_width)
        params=[ct.c_float(x) for x in (focal,w*.5-.5-c.shift_x*span,h*.5-.5+c.shift_y*span,c.clip_start,c.clip_end)]
    if self.dynamic:
        for o,k,n in self.dynamic:
            evaluated=o.evaluated_get(dg).data
            if len(evaluated.vertices)*3!=n:raise ValueError('Topology-changing modifier detected on '+o.name+'. Apply it to a copy before export.')
            evaluated.vertices.foreach_get('co',self.xyz[k:k+n])
    transforms=np.asarray([(m@o.evaluated_get(dg).matrix_world)[:3] for o in self.obs],np.float32)
    self.color.fill(235 if mode else round(255*min(1,max(0,self.post.evaluated_get(dg)['background']))));self.depth.fill(-200*res)
    if len(self.obs):
        args=(w,h,ptr(self.color),ptr(self.depth),len(self.obs),ptr(self.count),ptr(transforms),ptr(self.xyz),ptr(self.idx),ptr(self.work),mode)
        if persp:
            self.depth.fill(-1e12)
            lib.perspective(*args,*params)
        else:lib.draw(*args)
    if aa==1:self.output[:]=self.color
    else:lib.filter(self.w,self.h,aa,ptr(self.color),ptr(self.output))
    return self.output.copy()
 def clock(self,f):
    # The shot library is authored in 30 Hz units, the native HD master in 60 Hz.
    if self.s.get('display_rate')==60:f=2*f-1
    base=int(f)
    self.s.frame_set(base,subframe=f-base)
 def frame(self,f,mode=0,shutter=0,twice=False):
    self.clock(f);t=(f-1)/30
    mag=self.w/512.
    a=self.draw(mode=mode)
    if mode:return Image.fromarray(a)
    long_take=any(lo<=f<=hi for lo,hi in ((1,1090),(1091,1740),(1741,2355),(2356,4200),(4201,6573)))
    if shutter>0 and long_take:
        n=15 if 1880<=f<=1915 or 843<=f<=859 or 1318<=f<=1372 or 1472<=f<=1483 or 1503<=f<=1522 else 7 if shutter>=.64 else 5
        if twice:
            shutter*=.56
            n=7 if n==15 else 5 if shutter>.40 else 3
        if 3263<=f<=3289 or 3296<=f<=3300:n=11
        acc=a.astype(np.uint16)
        for k in range(-n//2+1,n//2+1):
            if k:
                dt=k*shutter/n
                self.clock(f+dt)
                acc+=self.draw()
        a=((acc+n//2)//n).astype(np.uint8)
        self.clock(f)
    post=self.post.evaluated_get(bpy.context.evaluated_depsgraph_get())
    split=round(self.w*max(0,post['split']))
    a[:,split:]=255-a[:,split:]
    if 'diagonal' in post.keys():
        pos=post['diagonal']
        if pos>=1.01:a=255-a
        elif pos>-.83:
            yy,xx=np.ogrid[:self.h,:self.w]
            mix=np.clip((yy+.5-pos*self.h-.535*(xx+.5))/(34*mag)+.5,0,1)
            a=np.rint(a*mix+(255-a)*(1-mix)).astype('uint8')
    img=Image.fromarray(a)
    glow=post['glow'];blur=post['blur']
    if glow>.001:
        b=img.filter(ImageFilter.GaussianBlur(6*mag))
        img=ImageChops.screen(img,b.point(lambda p:p*glow))
    if blur>.03:img=img.filter(ImageFilter.GaussianBlur(min(50,blur)*mag))
    if self.s['chapter']=='lunar':
        import lunar_fx
        img=Image.fromarray(lunar_fx.composite(t,np.array(img)))
    return img

def load_shot(d,aa=2,w=512,h=384):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath('project/'+d['file']),load_ui=False)
    return Model(w,h,aa)
def shots(names):
    takes=[]
    for n in names:takes+=json.loads(Path('project/'+n+'.json').read_text())
    return sorted(takes,key=lambda d:d['start'])
def main():
    p=argparse.ArgumentParser()
    p.add_argument('chapters',nargs='+');p.add_argument('--aa',type=int,default=2)
    p.add_argument('--half',action='store_true',help='60 fps, file index = 2 * source frame - 1, five digits')
    p.add_argument('--width',type=int,default=512)
    p.add_argument('--step',type=int,default=1);p.add_argument('--start',type=float,default=0);p.add_argument('--end',type=float,default=300)
    p.add_argument('--times',type=float,nargs='+');p.add_argument('--sheet');p.add_argument('--out',default='.cache/frames')
    p.add_argument('--motion',action='store_true')
    p.add_argument('--master',help='Load shot geometry from an edited master file instead of the per-shot files')
    p.add_argument('--mode',type=int,default=0);p.add_argument('--skip',action='store_true')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    st=time.time();Path(a.out).mkdir(exist_ok=True,parents=True)
    if a.sheet:
        page=0;count=0
    times=[round(t*30)+1 for t in a.times] if a.times else range(round(a.start*30)+1,round(a.end*30)+1,a.step)
    rate=2 if a.half else 1
    assert a.width%4==0
    def dest(f):return Path(a.out)/(f'{round((f-1)*2)+1:05d}.png' if a.half else f'{int(f):04d}.png')
    if a.half:
        times=[round(t*60)/2+1 for t in a.times] if a.times else [i*.5+1 for i in range(round(a.start*60),round(a.end*60),a.step)]
    if a.master:
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.master),load_ui=False)
        scenes={s['shot_file']:s for s in bpy.data.scenes if 'shot_file' in s.keys()}
    if a.aa<1 or a.aa>8:raise ValueError('Use --aa 1..8')
    for d in shots(a.chapters):
        frames=[f for f in times if d['start']<=f<d['end']+1 and not(a.skip and dest(f).exists())]
        if not frames:continue
        if a.master:
            bpy.context.window.scene=scenes[d['file']]
            model=Model(a.width,a.width*3//4,a.aa)
        else:model=load_shot(d,a.aa,a.width,a.width*3//4)
        windows=getattr(importlib.import_module(model.s['chapter']),'motion',[]) if a.motion else []
        for f in frames:
            shutter=max([v for l,r,v in windows if l<=(f-1)/30<=r]+[0])
            im=model.frame(f,a.mode,shutter,a.half)
            if not a.sheet:
                im.save(dest(f),compress_level=1)
            else:
                i=count%25
                if i==0:
                    sheet=Image.new('RGB',(258*5,212*5),'#262836')
                    draw=ImageDraw.Draw(sheet);page+=1
                x=i%5*258;y=i//5*212
                sheet.paste(im.resize((256,192),Image.Resampling.LANCZOS),(x,y))
                draw.text((x+5,y+193),'%.3fs  F%.1f  %s'%((f-1)/30,f,d['title']),fill='#a4e8d6')
                count+=1
                if i==24:sheet.save(f'review/{a.sheet}{page}.jpg',quality=94)
        print('%s  %d frames  %.2fs elapsed'%(d['file'],len(frames),time.time()-st),flush=True)
    if a.sheet and count:sheet.save(f'review/{a.sheet}{page}.jpg',quality=94)
if __name__=='__main__':main()
