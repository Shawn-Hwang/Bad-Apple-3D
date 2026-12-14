"""Match the post-bite pullback onto the existing night flight, in 3D.
All distances in metres; relative transforms sampled from our authored rigs."""
import sys,os,json,bpy,math
from pathlib import Path
from mathutils import Matrix,Vector,Euler
sys.path.insert(0,os.path.abspath('src'))
import stage as S
from inertia import ramp
from performance import rx,rz
old=Path(os.environ.get('FLIGHT','../../v5/project/0445_overture_03_Night_flight.blend'))
bpy.ops.wm.open_mainfile(filepath=str(old.resolve()),load_ui=False)
sc=bpy.context.scene
root=sc.objects['Marisa • Root']
frames=range(1061,1124)
poses={}
world={}
keys=['Spine','Head','Hip.L','Knee.L','Ankle.L','Hip.R','Knee.R','Ankle.R','Shoulder.L','Elbow.L','Wrist.L','Shoulder.R','Elbow.R','Wrist.R','Headwear','Occipital • swing']
for d in frames:
    f=(d+1)/2;sc.frame_set(int(f),subframe=f-int(f))
    ref=root.matrix_world.inverted()
    poses[d]={k:sc.objects[k+'.001'].matrix_local.copy() for k in keys}
    lens=ref@sc.camera.matrix_world
    world[d]=(lens@Vector((0,0,-20)),lens.to_quaternion(),sc.camera.data.ortho_scale,ref@sc.objects['Parallax • night'].matrix_world,ref@sc.objects['Orchard apple'].matrix_world)
stars=[(ob.location.copy(),ob.scale.copy(),ob.active_material.diffuse_color[0]) for ob in sc.objects['Parallax • night'].children]
bpy.ops.wm.open_mainfile(filepath=str(Path('project/02_Marisa.blend').resolve()),load_ui=False)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene
s.frame_set(1062)
s.frame_end=1120;s.frame_start=1063;s.name='Marisa • Pull back'
s['shot_file']='03_Pullback.blend'
s['chapter']='bridge'
S.scene=s;S.ink=1
s.sequence_editor_clear()
pivot=s.camera.parent
p0=pivot.location.copy();q0=s.camera.matrix_world.to_quaternion();h0=s.camera.data.ortho_scale
print(p0,h0,world[1062][:3])
post=s.objects['Composite']
# Preserve the full 60 Hz pose at the join and remove keys outside it.
for act in bpy.data.actions:
    for fc in (c for lay in act.layers for strip in lay.strips for bag in strip.channelbags for c in bag.fcurves):
        pts=fc.keyframe_points
        while len(pts)>1 and pts[-1].co.x>1062:pts.remove(pts[-1],fast=True)
        fc.update()
s.frame_set(1062)
sky=S.node('Distant stars')
for pos,scale,tone in stars:
    spark=S.ball('Star • night',sky,pos,scale,tone,n=6)
    for frame,gain in ((1062,0),(1093,1)):
        spark.scale=scale*gain;spark.keyframe_insert('scale',frame=frame)
for layer in s.objects['Stars'].children:
    k=layer.data.shape_keys.key_blocks['Emerge'];k.value=0;k.keyframe_insert('value',frame=1093)
initial={k:s.objects[k].matrix_local.copy() for k in keys}
initial['apple']=s.objects['Apple • centre'].matrix_world.copy()
scale0={}
def L(o,attr,x,d):
    setattr(o,attr,x);o.keyframe_insert(attr,frame=d)
def pose(o,M,d):
    p,q,sc=M.decompose()
    L(o,'location',p,d)
    if o.rotation_mode=='QUATERNION':
        if o.rotation_quaternion.dot(q)<0:q.negate()
        L(o,'rotation_quaternion',q,d)
    else:
        L(o,'rotation_euler',q.to_euler('XYZ',o.rotation_euler),d)
    L(o,'scale',sc,d)
# Match the full bristle spread on the forward dolly.
for o in s.objects['Birch • flight'].children:
    if not o.name.startswith(('Binding','Twine','Birch switch')):continue
    o.shape_key_add(name='Close')
    k=o.shape_key_add(name='Pull back')
    for v in k.data:
        v.co.y=.51+(v.co.y-.51)/.82
        v.co.z/=.914
    L(k,'value',0,1062);L(k,'value',1,1105)
# The front ruffle peels up with the oncoming wind. Match the smaller
# upturned brim of the distant take by lifting the same local loops.
for o in s.objects['Headwear'].children:
    if o.name.startswith(('Felt • curling','Felt • box')):
        o.shape_key_add(name='Windward')
        k=o.shape_key_add(name='Lift')
        for v in k.data:
            x,y,z=v.co
            v.co.z=z*.28+.126*max(0,-y/.53)**3+.055
        L(k,'value',0,1062);L(k,'value',1,1113)
    if o.name.startswith('Grosgrain'):
        L(o,'location',o.location,1062)
        L(o,'location',(.076,-.412,.103),1112)
    if o.name.startswith(('Felt • slouch','Felt • bent')):
        L(o,'scale',o.scale,1062);L(o,'scale',(1,.917,.833),1112)
# Dress streamers, the apron bow and two separate shells of floating hair.
extras=[o for o in s.objects if o.name.startswith(('Apron • rear','Silk • wind','Butterfly','Wind • loose strand','Loop • linen'))]
for o in extras:scale0[o]=o.matrix_local.copy()
for d in range(1062,1124):
    f=(d+1)/2
    t=ramp(d,1062,1112)
    a,b,h,night,fruit=world[d]
    # Keep the frame velocity coming out of the moving camera.
    C=ramp(d,1062,1094)
    aim=p0.lerp(a,C)+Vector((0,.012,-.022))*(d-1062)*(1-C)
    Q=q0.slerp(b,C)@rx(-90).to_quaternion()
    L(pivot,'location',aim,d);L(pivot,'rotation_euler',Q.to_euler('XYZ',pivot.rotation_euler),d)
    delta=(d-1062)
    span=h0+.09*delta-.0001*delta**2
    L(s.camera.data,'ortho_scale',span+(h-span)*C,d)
    post['blur']=.51-.20*C;post.keyframe_insert('["blur"]',frame=d)
    for k in keys:
        M=poses[d][k].copy()
        if k=='Headwear':
            M.translation.z=.114
            M=M@Matrix.Diagonal((.976,1.005,.94,1))
        if k=='Occipital • swing':
            M=M@Matrix.Diagonal((.98,.94,.84,1))
        if k=='Wrist.R':
            M=Matrix.Translation((0,0,-.3))@rx(121).to_4x4()
        if k=='Wrist.L':
            M=Matrix.Translation((0,0,-.3))@rx(37).to_4x4()
        pose(s.objects[k],initial[k].lerp(M,t),d)
    # Attach the held apple to the solved distal segment during the reach.
    wrist=Matrix.Identity(4)
    for k in ('Spine','Shoulder.R','Elbow.R','Wrist.R'):wrist=wrist@s.objects[k].matrix_basis
    fruit.translation=wrist@Vector((0,-.083,.086))
    pose(s.objects['Apple • centre'],Matrix.Translation(fruit.translation)@rx(38-25*t).to_4x4()@Matrix.Diagonal((1-.14*t,)*3+(1,)),d)
    pose(sky,night,d)

    for o,m in scale0.items():
        if o.name.startswith('Silk'):
            q=m.lerp(Matrix.Translation(m.translation)@rx(-14 if m.translation.x<0 else 0).to_4x4()@Matrix.Diagonal((1,.79,1,1)),t)
        elif o.name.startswith('Butterfly') and m.translation.y>.15:
            q=m.lerp(Matrix.Translation((0,.135,.135))@Matrix.Diagonal((.64,.64,.64,1)),t)
        elif o.name.startswith('Apron') or o.name.startswith('Wind'):
            q=m@Matrix.Diagonal((1-.999*t,)*3+(1,))
        else:continue
        pose(o,q,d)
s.timeline_markers.clear()
s.timeline_markers.new('First pullback frame',frame=1063)
s.timeline_markers.new('Ride',frame=1112)
s.frame_set(1086)
s.render.filepath='//../renders/03_Pullback/'
bpy.ops.wm.save_as_mainfile(filepath=str(Path('project/03_Pullback.blend').resolve()),compress=True)
Path('project/bridge.json').write_text(json.dumps([dict(start=532,end=560,display_rate=60,file='03_Pullback.blend',objects=len(s.objects),title='Night • pull back')]))
motion=[(17.7,18.667,.34)]
