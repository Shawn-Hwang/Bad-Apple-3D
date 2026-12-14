"""Shot authoring and procedural geometry for Blender 4.5. Units in m, seconds, degrees."""
import bpy, random, json, os, re, sys
from math import *
from mathutils import Vector, Quaternion, Matrix, Euler
from pathlib import Path
BASE=Path.cwd()
FPS=30
seq=''
active=False
takes=[]
materials={}
def frame(t):return 1+round(t*FPS)
def vec(v):return (v,)*3 if isinstance(v,(int,float)) else v
def ang(v):return tuple(map(radians,v))
def mat(c):
    if c is None:c=ink
    if c in materials:return materials[c]
    m=bpy.data.materials.new('Ink' if c==0 else 'Paper' if c==1 else f'Wash {c:.3f}')
    m.diffuse_color=(c,c,c,1);m.use_nodes=True
    nt=m.node_tree;nt.nodes.clear()
    e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(c,c,c,1)
    out=nt.nodes.new('ShaderNodeOutputMaterial');out.location.x=280
    nt.links.new(e.outputs[0],out.inputs[0]);materials[c]=m
    return m
def node(name,parent=None,p=(0,0,0),r=(0,0,0),s=1,_data=None):
    o=bpy.data.objects.new(name,_data)
    scene.collection.objects.link(o)
    if parent is not None:o.parent=parent
    o.location=p;o.rotation_euler=ang(r);o.scale=vec(s)
    if _data is None:o.empty_display_size=.055
    return o
def keys(o,attr,t,linear=False):
    f=frame(t)
    o.keyframe_insert(data_path=attr,frame=f)
    if linear:
        for curve in o.id_data.animation_data.action.fcurves:
            if curve.data_path==attr:
                for k in reversed(curve.keyframe_points):
                    if abs(k.co.x-f)<.01:k.interpolation='LINEAR';break
def key(obj,t,p=None,r=None,s=None,linear=False):
    if p is not None:obj.location=p;keys(obj,'location',t,linear)
    if r is not None:obj.rotation_euler=ang(r);keys(obj,'rotation_euler',t,linear)
    if s is not None:obj.scale=vec(s);keys(obj,'scale',t,linear)
    return obj
def cam(t,x,z,h,yaw=0,pitch=0,roll=0,linear=False):
    key(pivot,t,(x,0,z),r=(-pitch,0,yaw),linear=linear)
    key(camera,t,r=(90,-roll,0),linear=linear)
    camera.data.ortho_scale=h*4/3;keys(camera.data,'ortho_scale',t,linear)
def _param(name,t,val):
    post[name]=float(val);keys(post,f'["{name}"]',t,True)
def invert(t,x):_param('split',t,x)
def fx(t,blur=0,glow=0):_param('blur',t,blur);_param('glow',t,glow)
def bg(t,c):
    _param('background',t,c)
    world.color=(c,c,c);keys(world,'color',t,True)
def shot(start,end,title,background=1):
    global active,scene,pivot,camera,ink,post,world,file
    finish()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.edit.keyframe_new_interpolation_type='BEZIER'
    materials.clear()
    ink=1-background
    scene=bpy.context.scene
    scene.name=title
    scene.frame_start=frame(start);scene.frame_end=frame(end)-1
    scene.frame_set(frame(start))
    scene.render.fps=30;scene.render.resolution_percentage=100
    scene.render.resolution_x=512;scene.render.resolution_y=384
    scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=False
    scene.cycles.max_bounces=0;scene.cycles.filter_width=1.25
    scene.view_settings.view_transform='Raw';scene.view_settings.look='None'
    scene.world=world=bpy.data.worlds.new('Paper')
    world.color=(background,)*3
    pivot=node('Dolly • aim')
    camera=node('Lens',pivot,(0,-20,0),(90,0,0),_data=bpy.data.cameras.new('Orthographic'))
    camera.data.type='ORTHO';camera.data.ortho_scale=4;camera.data.clip_start=.001;camera.data.clip_end=200
    scene.camera=camera
    post=node('Composite')
    for n,v in [('split',1.),('background',background),('glow',0.),('blur',0.)]:post[n]=float(v)
    slug=re.sub('[^A-Za-z0-9_-]+','_',title).strip('_')[:36]
    file='%04d_%s_%s.blend'%(frame(start),seq,slug)
    scene.render.filepath='//../renders/'+file[:-6]+'/'
    scene.timeline_markers.new(title,frame=frame(start))
    scene['chapter']=seq
    active=True
    return scene
def finish():
    global active
    if not active:return
    scene.frame_set((scene.frame_start+scene.frame_end)//2)
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.overlay.show_overlays=False
            space.region_3d.view_perspective='CAMERA'
            space.region_3d.view_camera_zoom=12
            space.shading.color_type='RANDOM'
            space.shading.show_cavity=True
            space.shading.cavity_type='BOTH'
            space.clip_start=.001
    if 'shared_limits' in scene:
        scene['long_take_start'],scene['long_take_end']=scene['shared_limits']
        if scene['long_take_end']==6573:
            import autumn,finale
            scene.timeline_markers.clear()
            for a,b,n in autumn.TAKE_A+autumn.TAKE_B+autumn.TAKE_C+finale.FINAL:
                scene.timeline_markers.new(n,frame=frame(a))
            for f,n in [(6283,'Interlock'),(6394,'Release the partition'),(6406,'Beads open'),(6466,'Reach')]:
                scene.timeline_markers.new(n,frame=f)
            scene['long_take_notes']='Continuous camera and geometry from the closing eye to the last apple.'
    path=BASE/'project'/file
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    takes.append(dict(file=file,title=scene.name,start=scene.frame_start,end=scene.frame_end,objects=len(scene.objects)))
    (BASE/'project'/(seq+'.json')).write_text(json.dumps(takes,indent=2,ensure_ascii=False))
    active=False
def mesh(name,parent,verts,faces,c=None):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    me.materials.append(mat(c))
    return node(name,parent,_data=me)
def bridge(name,parent,verts,n,c,cap=True):
    count=len(verts)//n
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(count-1) for i in range(n)]
    if cap:faces.extend([tuple(reversed(range(n))),tuple(range((count-1)*n,count*n))])
    return mesh(name,parent,verts,faces,c)
def lathe(name,parent,rings,c=None,n=32):
    verts=[]
    for z,rx,ry,*ctr in rings:
        x,y=ctr or (0,0)
        verts.extend((x+rx*cos(tau*i/n),y+ry*sin(tau*i/n),z) for i in range(n))
    return bridge(name,parent,verts,n,c)
def ball(name,parent,p,radii,c=None,r=(0,0,0),n=16):
    rings=[]
    for j in range(n//2+1):
        a=pi*(j/(n//2)-.5);rings.append((sin(a),max(.0001,cos(a)),max(.0001,cos(a))))
    o=lathe(name,parent,rings,c,n);o.location=p;o.scale=vec(radii);o.rotation_euler=ang(r)
    return o
def box(name,parent,p,radii,c=None,r=(0,0,0)):
    o=bridge(name,parent,[(x,y,z) for z in (-1,1) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]],4,c)
    o.location=p;o.scale=vec(radii);o.rotation_euler=ang(r)
    return o
def tube(name,parent,points,radii,c=None,n=10):
    vs=list(map(Vector,points));verts=[]
    if isinstance(radii,(int,float)):radii=[radii]*len(vs)
    for j,(p,rad) in enumerate(zip(vs,radii)):
        a=(vs[min(j+1,len(vs)-1)]-vs[max(0,j-1)]).normalized()
        if not a.length:a=Vector((0,0,1))
        if j==0:u=a.orthogonal().normalized()
        else:
            v=a.cross(u)
            if v.length<.0001:u=a.orthogonal().normalized()
            else:u=v.cross(a).normalized()
        v=a.cross(u)
        rx,ry=(rad,rad) if isinstance(rad,(float,int)) else rad
        verts.extend(tuple(p+u*(rx*cos(tau*i/n))+v*(ry*sin(tau*i/n))) for i in range(n))
    return bridge(name,parent,verts,n,c)
def rod(name,parent,a,b,ra,rb=None,c=None,n=12):
    return tube(name,parent,[a,b],[ra,ra if rb is None else rb],c,n)
