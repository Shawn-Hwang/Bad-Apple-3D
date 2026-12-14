"""Offline clay view for the 4:5 screening version. Uses the original .blend files."""
import os,sys
sys.path[:0]=[os.path.abspath('showcase'),os.path.abspath('src'),os.path.abspath('.tools/lib')]
from render import Model,bpy,np,Image,ImageDraw
from math import *
from mathutils import Euler,Matrix,Vector
from pathlib import Path
import json
from functools import lru_cache
from PIL import ImageOps, ImageFont
import argparse,importlib,time
base=Path('.cache/studio')
groups={'apple':[(1,1090)],'cherry':[(1091,1740),(1741,2355)],'moon':[(2356,4200)],'amber':[(4201,6105)],'printcam':[(6106,6573)]}

def smooth(x):
    return 0 if x<0 else 1 if x>1 else x*x*(3-2*x)
def ease(f,start,end):
    return smooth((f-start)/(end-start))
def lerp(a,b,t):
    return a+(b-a)*t
def view(center,yaw,pitch,distance=20):
    mat=Euler((radians(90-pitch),0,radians(yaw))).to_matrix().to_4x4()
    mat.translation=Vector(center)+mat.to_3x3()@Vector((0,0,distance))
    return mat.inverted()
def obj(m,name):
    return m.s.objects[name] if isinstance(name,str) else name
def pos(m,name,point=(0,0,0)):
    return obj(m,name).matrix_world@Vector(point) if name else Vector(point)
def ancestors(o):
    while o:
        yield o.name
        o=o.parent
def keep(m,predicate):
    m.show=np.array([bool(predicate(o)) for o in m.obs])
def subtree(m,select):
    if isinstance(select,str) or hasattr(select,'name'):select=[select]
    names=frozenset(s if isinstance(s,str) else s.name for s in select)
    if names not in m.sels:
        m.sels[names]=np.array([not names.isdisjoint(g) for g in m.parents])
    return m.sels[names]
def look(m,anchor,xyz,span,yaw,pitch,include=None,exclude=None,local=False):
    if include is not None:m.show &= subtree(m,include)
    if exclude is not None:m.show &= ~subtree(m,exclude)
    if anchor:
        mat=obj(m,anchor).matrix_world.copy()
        if local:
            return view(xyz,yaw,pitch,max(20,span*2.8))@mat.inverted_safe(),span
        xyz=mat@Vector(xyz)
        span*=abs(mat.to_scale().x)
    return view(xyz,yaw,pitch,max(20,span*2.8)),span
@lru_cache(None)
def backdrop(w,h):
    y,x=np.ogrid[:h,:w]
    b=1-np.clip(((x-w*.5)/w)**2*1.15+((y-h*.34)/h)**2*.73,0,1)
    rgb=np.stack([35+23*b,41+24*b,51+27*b],axis=-1).astype('uint8')
    return Image.fromarray(rgb)
@lru_cache(None)
def palette():
    s=Image.fromarray(np.arange(256,dtype=np.uint8).reshape((1,256)))
    return np.asarray(ImageOps.colorize(s,'#232839','#fffbed',mid='#a2acc1',midpoint=112))[0]
import ctypes as ct
from render import ptr
from dyes import rampcol,color
from chapters import frames as selected
paint=ct.CDLL(os.path.abspath('.cache/studio/surface.so'))
from render import lib
lib.perspective=paint.studio_perspective
@lru_cache(None)
def arrays(w,h,primary):
    if not primary:
        return np.array(backdrop(w,h)),np.ascontiguousarray(palette())
    y,x=np.ogrid[:h,:w]
    v=np.clip(((x-w*.56)/w)**2*.92+((y-h*.32)/h)**2*.84,0,1)
    return np.stack([238-49*v,241-45*v,245-38*v],axis=-1).astype('uint8'),rampcol
def shade(m,mat=None,span=None,primary=False):
    if not primary or mat is not None or getattr(m,'studio_view',None) is not None:
        for j in np.where(~m.show)[0]:
            m.idx[m.offsets[j]:m.offsets[j+1]]=0
    if primary:
        m.draw(view=mat,scale=span,mode=0)
        tags=m.color.copy()
    m.draw(view=mat,scale=span,mode=1)
    if not primary or mat is not None or getattr(m,'studio_view',None) is not None:m.idx[:]=m.pristine
    w,h,a=m.w,m.h,m.aa
    if primary:
        cam=m.s.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
        far=(-199.999*w*a/span if span else -9.e11 if cam.data.type=='PERSP' else -199.999*w*a/cam.data.ortho_scale)
    else:far=-199.999*w*a/span
    back,ramp=arrays(w,h,primary);used=ct.c_int()
    rgb=np.empty((h,w,3),np.uint8)
    paint.studio(w,h,a,ptr(m.depth),ptr(m.color),ptr(tags) if primary else None,
      ptr(ramp),ptr(back),ptr(rgb),ct.c_float(far),ct.byref(used))
    return Image.fromarray(rgb),used.value/(a*a*w*h)

def first_camera(m,d):
    # Several cuts cross the film gate at extreme magnification. Keep the
    # actors visible with a wider secondary gate on those inspection takes.
    if 656<=d<=732:
        u=ease(d,677,731)
        a=pos(m,'Apple • centre')
        p=pos(m,'Head').lerp(a,.51+u*.49)
        p.z-=.125*(1-u)
        return look(m,None,p,1.375-.994*u,-74+22*u,6)
    if 4711<=d<=4800:
        return look(m,'Court of judgement',(0,0,1.09),3.64,-26,13,include='Court of judgement')
    m.studio_view=None
    if 6649<=d<=6941:
        from moon import TRIO,CAST
        # A camera offset in the local stage. Hold the real lens, then
        # join the unmodified film camera before the quick move inwards.
        c=m.s.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
        stage=obj(m,TRIO).matrix_world
        q=ease(d,6730,6882)
        aim=Vector((0,.16,1.08))
        initial=stage@view(aim,-8,6,5.46*c.data.lens/c.data.sensor_width).inverted()
        m.studio_view=initial.normalized().lerp(c.matrix_world.normalized(),q).inverted()
        m.show &= subtree(m,CAST)
        return None,None
    if 9101<=d<=9241:
        from amber import path,TT
        # Pull back before translating. Both marks remain visible in the
        # otherwise blank space between the original camera's whip pans.
        x,z,l,yaw=path(d,(9058,0,1.46,1.95,5),(9116,.03,1.44,2.14,0),
                       (9130,.39,1.37,3.93,-4),(9142,2.02,1.16,6.33,-7),
                       (9157,3.95,1.39,2.51,0),(9179,4.026,1.39,2.42,2),
                       (9194,6.2,1.12,6.34,9),(9213,8.42,1.41,2.78,3),
                       (9250,8.55,1.594,1.92,2),(9296,8.55,1.72,1.49,0))
        aux,span=look(m,TT,(x,0,z),l,yaw,6,local=True)
        gate=aux.inverted_safe()
        c=m.s.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
        q=ease(d,9101,9124)*(1-ease(d,9216,9241))
        physical=gate.to_scale().x
        base=c.matrix_world.normalized()
        dest=gate.normalized()
        aim=pos(m,TT,(x,0,z))
        axis=base.to_3x3()@Vector((0,0,1))
        base.translation+=axis*(aim-base.translation).dot(axis)
        dest.translation=aim
        blended=base.lerp(dest,q)
        blended.translation+=blended.to_3x3()@Vector((0,0,20))
        return blended.inverted_safe(),lerp(c.data.ortho_scale,span*physical,q)
    if 9985<=d<=10099:
        # The secondary gate is close to the bead. Keep the shoulder,
        # face and neck of the flask in the same geometry view for scale.
        who='Suika • Root'
        rim=pos(m,'Pour line • lip')
        lip=pos(m,'Landing point • lower lip')
        bead=pos(m,'Nectar',(0,0,.026))
        rel=obj(m,who).matrix_world.inverted_safe()
        # Take over from the animated gate and give it back on the bead.
        # Keep the performer present until magnification has carried the
        # entire face and hand past the edge of the frame.
        c=m.s.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
        gate=rel@c.matrix_world
        u=ease(d,9985,10024)
        q=u*(1-ease(d,10066,10096))
        aim=rim.lerp(lip,.49).lerp(bead,ease(d,10061,10084))
        p=gate.translation
        p.x=0.
        p=p.lerp(rel@aim,q)
        w=lerp(c.data.ortho_scale*abs(rel.to_scale().x),1.09-.38*ease(d,10040,10080),q)
        return look(m,who,p,w,90-16*q,7*q,include=([who,'Nectar'] if d<10097 else ['Nectar']),local=True)
    if 7187<=d<=7392:
        starts=(7187,7236,7287,7340,7393)
        j=next(i for i,e in enumerate(starts[1:]) if d<e)
        u=ease(d,starts[j],starts[j+1])
        who=('Chen','Ran','Tewi','Reisen')[j]+' • Root'
        return look(m,'Relay',(0,10.08-3.36*j,1.62+.255*u),1.72+.65*u if j<3 else 2.1-.55*u,12-6*u,1,include=who,local=True)
    return None
def load_segments():
    cuts=json.loads(Path("notes/edit.json").read_text())
    for k in cuts:
        if k['first']!=k['take']:continue
        root=Path(k['folder'])/'project'
        listing=json.loads((root/(k['chapter']+'.json')).read_text())
        name=next(j['file'] for j in listing if j['start']==k['take'])
        yield 2*k['first']-1,max(2*j['last'] for j in cuts if j['take']==k['take']),root/name
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--take',type=Path,help='Path to alternate closing take for camera tests')
    p.add_argument('--start',type=int,default=1);p.add_argument('--end',type=int,default=13146)
    p.add_argument('--step',type=int,default=1);p.add_argument('--frames',type=int,nargs='+')
    p.add_argument('--sheet',action='store_true');p.add_argument('--skip',action='store_true')
    p.add_argument('--aa',type=int,default=2);p.add_argument('--tag',default='');p.add_argument('--width',type=int,default=720)
    p.add_argument('--color-only',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    start=time.time();count=0
    dest=base/('preview' if args.sheet else 'frames')
    dest.mkdir(exist_ok=True,parents=True)
    colorpath=base/("orbit_preview" if args.sheet else "orbit")
    colorpath.mkdir(exist_ok=True,parents=True)
    width=208 if args.sheet else args.width
    for l,r,path in load_segments():
        nums=[j for j in (args.frames or range(max(l,args.start),min(r,args.end)+1,args.step)) if l<=j<=r and (not args.color_only or j in selected) and not (args.skip and (dest/f'{j:05}.png').is_file() and (j not in selected or (colorpath/f'{j:05}.png').is_file()))]
        if not nums:continue
        if l==8401 and args.take:path=args.take
        bpy.ops.wm.open_mainfile(filepath=str(path.absolute()),load_ui=False,use_scripts=False)
        m=Model(width,width*3//4,args.aa)
        print(path,l,r,m.s.render.fps,m.s.get('display_rate'),len(m.obs),flush=True)
        for j,ob in enumerate(m.obs):m.count[j,2]=color(ob)
        m.offsets=np.r_[0,np.cumsum(m.count[:,1]*3)]
        m.pristine=m.idx.copy();m.sels={}
        m.parents=[set(ancestors(o)) for o in m.obs]
        m.show=np.ones(len(m.obs),dtype=bool)
        for n in nums:
            f=(n+1)/2
            name=next(k for k,pairs in groups.items() if any(a<=f<b+1 for a,b in pairs))
            cam=importlib.import_module(name)
            if m.s.render.fps==60:m.s.frame_set(n)
            else:m.s.frame_set(int(f),subframe=f-int(f))
            m.show[:]=True
            try:mat,span=cam.shot(m,f)
            except Exception as error:
                if not args.sheet:raise
                print('ERR',n,error,flush=True)
                continue
            if n in selected:
                # One and the same spatial orbit as the clay view.
                # Render the material IDs with the alternate camera too.
                a,z=shade(m,mat,span,primary=True)
                if z<.001 or z>.999:print('keyview',n,round(z,6),flush=True)
                a.save(colorpath/f'{n:05}.png',compress_level=1)
            if args.color_only:
                if n in selected:count+=1
                continue
            im,z=shade(m,mat,span)
            if z<.001 or z>.999:print('empty',n,round(z,6),flush=True)
            im.save(dest/f'{n:05d}.png',compress_level=1)
            count+=1
            if not count%100:print('done',count,'d',n,'elapsed',round(time.time()-start,1),flush=True)
    print('Rendered',count,'in',round(time.time()-start,1),flush=True)
if __name__=='__main__':main()
