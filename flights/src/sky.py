"""Move the rider sculpt from the portrait onto the long, continuous night rig.
Camera and articulated pose controls are written to the 30 Hz scene and are
evaluated on half frames. Geometry-only. No video or external pose library."""
import os,sys
sys.path.insert(0,os.path.abspath('src'))
from stage import *
from weather import night,silks
from inertia import track,ramp
import stage as S
from types import SimpleNamespace
R=lambda a:Matrix.Rotation(radians(a),3,'X')
def eul(*r):return Euler(ang(r)).to_matrix()
def scene_at(f):
    i=int(f)
    sc.frame_set(i,subframe=f-i)
def drop(obj):
    for child in list(obj.children):drop(child)
    bpy.data.objects.remove(obj,do_unlink=True)
def pose(obj,f,mat):
    obj.rotation_mode='QUATERNION'
    p,q,s=mat.decompose()
    if obj.rotation_quaternion.dot(q)<0:q.negate()
    obj.location=p;obj.rotation_quaternion=q;obj.scale=s
    for attr in ['location','rotation_quaternion','scale']:obj.keyframe_insert(attr,frame=f)
def at(p,r,s=(1,1,1)):
    return Matrix.Translation(p)@r.to_4x4()@Matrix.Diagonal(tuple(s)+(1.,))
def handbasis(direction):
    z=-direction.normalized()
    y=z.cross(Vector((1,0,0))).normalized()
    x=y.cross(z).normalized()
    return Matrix((x,y,z)).transposed()
def solve(p,goal,pole):
    line=goal-p
    d=max(.04,min(line.length,.62999));u=line.normalized()
    mid=(d*d+.33**2-.30**2)/(2*d)
    elbow=p+mid*u+(pole-u*pole.dot(u)).normalized()*sqrt(max(0,.33**2-mid*mid))
    hi=handbasis(elbow-p)
    lo=handbasis(p+u*d-elbow)
    return hi,lo
def freeze(o):
    if o.animation_data:o.animation_data_clear()
    if o.type=='MESH' and o.data.shape_keys and o.data.shape_keys.animation_data:
        o.data.shape_keys.animation_data_clear()

source=Path('originals/0445_overture_03_Night_flight.blend').resolve()
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False)
bpy.context.preferences.filepaths.save_version=0
sc=S.scene=bpy.context.scene;S.ink=1;S.materials.clear()
camera=S.camera=sc.camera;dolly=S.pivot=camera.parent
point=sc.objects
main=point['Marisa • Root'];carrier=point['Flight rig'];sky=point['Parallax • night']
stage=point['Night • approach'];shaft=point['Birch • flight']
castle=point['Scarlet mansion']
# Save original camera handles and the final handoff to the falling fruit.
names=['Spine','Hip.L','Hip.R','Knee.L','Knee.R','Ankle.L','Ankle.R','Shoulder.L','Shoulder.R','Elbow.L','Elbow.R','Wrist.L','Wrist.R']
bones={n:point[n+'.001'] for n in names}
bones.update(shaft=shaft,root=main,rig=carrier,receiver=point['Catch • hold • drop'])
data={}
frames=[531.5]+list(range(532,810))
for f in frames:
    scene_at(f)
    data[f]=({n:o.matrix_basis.copy() for n,o in bones.items()},dolly.location.copy(),camera.data.ortho_scale)
scene_at(560)
offset=stage.location.copy()
oldhead=point['Head.001']
drop(oldhead)
for o in list(bones['Wrist.L'].children):drop(o)
for o in list(bones['Spine'].children):
    if o.name.startswith('Silk • wind'):drop(o)
for o in list(shaft.children):
    if o.name.startswith('Spur'):drop(o)
# Freeze the last high-resolution pose of the portrait. The imported objects
# are local IDs, with fresh flight actions and independent wind shape keys.
with bpy.data.libraries.load(str(Path('../apple/project/02_Marisa.blend').resolve()),link=False) as (src,tgt):
    labels=list(src.objects)
    tgt.objects=list(labels)
imported=dict(zip(labels,tgt.objects))
head=imported['Head'];hair=imported['Occipital • swing'];hat=imported['Headwear']
bow=imported['Grosgrain • knot']
aprons=[imported['Apron • rear bow'],imported['Apron • rear bow.001']]
for o in imported.values():sc.collection.objects.link(o)
scene_at(1062)
start={n:imported[n].matrix_basis.copy() for n in names+['Head','Headwear','Occipital • swing','Grosgrain • knot']}
startaim=imported['Dolly • aim'].location.copy();span0=imported['Lens'].data.ortho_scale
seed=imported['Apple • centre'].matrix_world.copy()
grip_local=imported['Wrist.R'].matrix_world.inverted()@seed
wrist_pose=(imported['Wrist.R'].matrix_world.to_3x3().normalized())
keep=set()
def graft(o,parent):
    o.parent=parent
    for p in [o]+list(o.children_recursive):
        keep.add(p);freeze(p)
early=node('Gathered pinch',bones['Wrist.R'])
late=node('Loose pinch',bones['Wrist.R'])
for child in list(bones['Wrist.R'].children):
    if child!=early and child!=late:child.parent=late
for part in list(imported['Wrist.R'].children):graft(part,early)
for f,v in [(531,0),(744,0),(752,.78),(756,1)]:
    key(early,(f-1)/30,s=max(.00001,1-v**3))
    key(late,(f-1)/30,s=max(.00001,1-(1-v)**3))
graft(head,bones['Spine'])
for part in list(imported['Wrist.L'].children):graft(part,bones['Wrist.L'])
for o in aprons:graft(o,main)
for o in imported.values():
    if o not in keep:bpy.data.objects.remove(o,do_unlink=True)
for lib in list(bpy.data.libraries):
    if not lib.users_id:bpy.data.libraries.remove(lib)
assert not bpy.data.libraries
for n,o in bones.items():
    # Rebuild the rig's FK channels with an explicit return to the
    # original pinch. Preserve old keys after the handoff.
    freeze(o)
for side in ('L','R'):
    ankle=bones['Ankle.'+side]
    for o in list(ankle.children):drop(o)
    lathe('Riding shoe',ankle,[(-.081,.024,.054,0,-.04),(-.073,.057,.094,0,-.036),(-.056,.07,.106,0,-.039),(-.029,.075,.112,0,-.046),(.006,.067,.106,0,-.042),(.019,.061,.093,0,-.036),(.036,.057,.066,0,-.012),(.076,.054,.06),(.099,.059,.06)],1,36)
    lathe('Ribbon • ankle',ankle,[(.041,.058,.061),(.07,.069,.064),(.079,.064,.065)],1,30)
scene_at(531)
# Expose radius and curvature of the felt, weighted from the crown outward.
for o in hat.children:
    if o.name.startswith(('Felt • curling','Felt • box')):
        o.shape_key_add(name='Close')
        k=o.shape_key_add(name='Windward brim')
        for p in k.data:
            x,y,z=p.co
            p.co.z=.67*z+.099*max(0,-y/.53)**3+.018
        for f,v in ((531,0),(545,.75),(566,.79),(638,.96),(650,.48),(666,.27),(712,.53),(747,.65)):
            k.value=v;k.keyframe_insert('value',frame=f)
silks(main,shaft,bones['Spine'],hat,hair,aprons)
night(sky)
# The four palace towers enter from the lower left on a slower plane.
freeze(castle)
box('Mansion • west wing',castle,(-1.29,.16,-.622),(.71,.253,.92),1)
# The carriage banks. A single bristle rig deforms under the drag of air.
for o in shaft.children:
    if not o.name.startswith(('Binding','Birch switch')):continue
    if o.data.shape_keys is None:o.shape_key_add(name='Rest')
    keytip=o.shape_key_add(name='Pressure')
    for vert in keytip.data:
        t=ramp(vert.co.y,.59,1.68)
        vert.co.z-=t*.195
        vert.co.x*=1+.19*t
        vert.co.y+=.035*t
    for f,v in ((554,0),(636,.12),(653,.32),(665,.87),(684,.92),(702,.83),(731,1),(750,.79),(758,1),(771,.94)):
        keytip.value=v;keytip.keyframe_insert('value',frame=f)

for f,x,z,k in ((532,-6.2,-2.2,.49),(632,-5.87,-1.905,.53),(651,-4.22,-1.348,.66),(657,-3.231,-.812,.774),(660,-2.819,-.713,.83),(664,-2.243,-.508,.93),(670,-1.91,-.467,1.009),(680,-1.792,-.495,1.039),(716,-1.682,-.559,1.103),(743,-1.295,-.658,1.221),(750,-1.313,-.892,1.27),(754,-1.587,-1.262,1.368),(760,-2.54,-1.875,1.409),(770,-2.54,-1.88,1.417),(780,-2.54,-1.88,.0001)):
    key(castle,(f-1)/30,p=(x,4,z),s=k)
seed_skin=point['Pome • continuous skirt lining'].data.shape_keys.key_blocks['First mouthful']
for f,v in ((540,1),(550,1),(566,1),(593,.99),(614,.96),(641,.95),(649,.85),(654,.64),(661,.14),(668,0)):
    seed_skin.value=v;seed_skin.keyframe_insert('value',frame=f)
skirt=next(o for o in main.children if o.name.startswith('Skirt'))
for f,r,s in [(531,12,(1.17,1.36,.678)),(547,3,(1.15,1.37,.52)),(652,8,(1.11,1.33,.524)),(662,11,(1.09,1.21,.644)),(754,8,(1.11,1.13,.57)),(766,12,(1.17,1.36,.678))]:
    key(skirt,(f-1)/30,r=(r,0,0),s=s)

# Airborne pose. Pitch and height share a period but have different lead.
# z below is relative to the flight stage, independent of the lens.
def pump(f):return sin((f-573.5)*tau/52.67)
def local_pose(n,M,F):
    return at(M.translation,F,M.to_scale())
for f in frames:
    old,aim,lens=data[f]
    T=(f-1)/30
    c=ramp(f,531.5,546);w=ramp(f,531.5,548)
    back=ramp(f,752,767)
    turn=ramp(f,642,673)
    k=1-back
    force=pump(f)
    flutter=sin(.378*(f-532)+.56*cos(f*.187))
    h=.163*force+.021*sin(.45*f)
    p=Vector((0,0,h*c))
    transforms={'rig':at(p,eul(c*1.23*flutter,c*1.2*sin(f*.22),0)).lerp(old['rig'],back)}
    # Marisa banks very late, as the pan reaches its fastest point.
    yaw,x=track(f,[(531,-90,0),(615,-90,0),(634,-91,.016),(642,-94,.16),(648,-99,.57),(653,-111,1.16),(657,-126,1.33),(663,-149,1.29),(671,-161.4,1.145),(691,-164,1.124),(739,-161,1.16),(748,-149,1.25),(754,-121,1.30),(758,-91,1.38),(762,-85,1.47)])
    transforms['root']=at((x,0,0),eul(0,0,yaw)).lerp(old['root'],back)
    release=ramp(f,743,759)
    twist=track(f,[(735,0),(744,3),(751,17),(757,47),(761,53),(765,45),(767,0)])[0]
    lean=27.6-19.6*turn+1.52*sin(f*.232)
    sp=R(lean)
    transforms['Spine']=at((0,0,1),sp)
    pitch=3.08+3.4*sin(.22*f)+2.6*turn
    headspin=(23*ramp(f,639,657)-30*ramp(f,657,682))
    rot=eul(pitch,0,headspin)
    pose(head,f,start['Head'].lerp(at((0,0,.815),sp.transposed()@rot),c))
    pose(hat,f,start['Headwear'].lerp(at((.0,.008,.077),rot.transposed()@eul(-11+8*turn+1.13*flutter,.75*force-8.4*turn,-4+3.7*flutter),(1.07+.084*turn,1.04,.87+.058*turn)),c))
    pose(bow,f,start['Grosgrain • knot'].lerp(at((.049,-.341,.099-.088*turn),eul(-9+10*flutter,8,10*sin(.42*f)),(.93-.42*turn,.96-.33*turn,.91-.21*turn)),c))
    pose(hair,f,start['Occipital • swing'].lerp(at((0,0,0),eul(32.3-6.4*turn+4.9*flutter,3*force,5.1*sin(f*.38)),(1.14,1.084,1.034)),c))
    transforms['shaft']=at((0,0,.888),eul(-4.9+9.3*turn+.83*force,0,2*turn-twist)).lerp(old['shaft'],ramp(f,766,773))
    # The ankles tuck behind the shaft, close but distinctly separated.
    for side,i in (('L',1),('R',-1)):
        transforms['Hip.'+side]=at((.103*i,.045-.026*turn,1.),eul(-56-7*i,-7*i,-1*i))
        transforms['Knee.'+side]=at((0,0,-.47),eul(111-2*i+2.9*sin(f*.263+.64*i),0,0))
        transforms['Ankle.'+side]=at((0,0,-.44),eul(32+5*flutter,0,7*i))
    # Slide the near hand up the handle until the shoulder can reach,
    # including the interval in which seat and shaft yaw independently.
    vt=transforms['shaft']
    start_l=Vector((0,0,1))+sp@Vector((.193,-.057,.507))
    reach_s=.726-.381*turn
    grip=vt@Vector((.056,-reach_s,.119))
    while (grip-start_l).length>.622 and reach_s>.052:
        reach_s-=.003
        grip=vt@Vector((.056,-reach_s,.119))

    # Bring the carrying wrist up for two small bites. Interpolate the
    # end effector in head space, then solve the elbow away from the cheek.
    to_lips=track(f,[(560,0),(564,.08),(568,.68),(573,1),(582,1),(587,.63),(593,0),(630,0),(635,.08),(641,.92),(644,1),(650,.95),(655,.72),(662,0)])[0]
    pivot=Vector((0,0,1))+sp@Vector((0,0,.815))
    carry=wrist_pose.to_quaternion().slerp(eul(-198,0,0).to_quaternion(),turn*(1-.95*to_lips)).to_matrix()
    close=pivot+rot@Vector((-.014,-.24832+.00346*ramp(f,599,639),-.1365))-carry@grip_local.translation
    for side,i in (('L',1),('R',-1)):
        shoulder=Vector((0,0,1))+sp@Vector(((.193 if i==1 else .17)*i,-.057 if i==1 else 0,.507 if i==1 else .522))
        dest=grip if i==1 else Vector((-.050+.093*turn,-.553+.069*turn,1.394+.009*flutter-.103*turn)).lerp(close,to_lips)
        hi,lo=solve(shoulder,dest,(Vector((.58,-.50,.052)) if i==1 else Vector((-.51,-.53,-1))))
        transforms['Shoulder.'+side]=at(((.193 if i==1 else .17)*i,-.057 if i==1 else 0,.507 if i==1 else .522),sp.transposed()@hi)
        transforms['Elbow.'+side]=at((0,0,-.33),hi.transposed()@lo)
        transforms['Wrist.'+side]=at((0,0,-.3),lo.transposed()@(vt.to_3x3().normalized() if i==1 else carry))
    lead=ramp(f,742,758)
    # Bring the pinch around the far shoulder, in a controlled handover
    # from the carrying hand to the final open forearm and thumb.
    for n in ['Shoulder.R','Elbow.R','Wrist.R','receiver']:
        if 742<=f<766:
            old=old.copy()
            g=min(765.99,758+(f-742)/3)
            old[n]=data[int(g)][0][n].lerp(data[int(g)+1][0][n],g-int(g))
    for n in names:
        ease=ramp(f,531.5,544 if n.endswith('R') else 548)
        transforms[n]=start[n].lerp(transforms[n],ease).lerp(old[n],lead if n.endswith(".R") and not n.startswith(("Knee","Hip","Ankle")) else ramp(f,765,773) if n.endswith('.L') and n.startswith(('Shoulder','Elbow','Wrist')) else back)
    reach=track(f,[(744,0),(748,1),(755,9),(759,13),(763,10),(767,0)])[0]
    transforms['Shoulder.R']=transforms['Shoulder.R']@R(-reach*1.42).to_4x4()
    transforms['Elbow.R']=transforms['Elbow.R']@R(reach*1.61).to_4x4()
    transforms['Wrist.R']=transforms['Wrist.R']@R(-.19*reach).to_4x4()
    # Old core and stalk follow the hand. Restore the pinch transform before
    # the original independent mesh tumbles.
    fore=transforms['Spine']@transforms['Shoulder.R']@transforms['Elbow.R']
    palm=transforms['Wrist.R']
    socket=fore@palm@grip_local.translation
    marker=point['Night flight • palm']
    r=R(track(f,[(531,38),(545,17),(644,11),(695,24),(745,35)])[0])
    anchor=at(socket,r,(1.001+.065*c,)*3)
    scene_at(f)
    transforms['receiver']=((fore@marker.matrix_basis).inverted()@anchor).lerp(old['receiver'],lead)
    for n,m in transforms.items():pose(bones[n],f,m)
    # Dolly distance in the world of the rider. Vertical framing is keyed
    # independently, leaving real vertical travel visible at the bow.
    px,pz,width=track(f,[(531.5,-startaim.y,startaim.z,span0),(535,.451,1.438,2.99),(540,.34,1.274,4.018),(546,.393,1.038,5.11),(553,.381,.783,6.66),(562,.405,.524,7.36),(573,.381,.543,7.46),(589,.345,.648,7.45),(616,.364,.647,7.46),(634,.37,.625,7.28),(642,.682,.73,6.63),(649,1.054,.748,5.43),(654,1.07,.791,4.92),(660,1.014,.83,5.05),(670,1.065,.906,6.008),(691,1.027,.918,6.22),(719,.978,.95,6.03),(744,1.02,.966,5.963),(751,1.12,1.067,5.06),(757,.979,1.118,3.62),(760,.87,1.168,2.989),(764,.678,1.334,1.906),(768,.67,1.41,1.34),(771,.67,1.448,1.013)])
    world=offset+Vector((transforms['root'].translation.x-px,0,pz))
    merge=ramp(f,765,771)
    target=world.lerp(aim,merge)
    if f>771:continue
    key(dolly,T,p=target,linear=True) if f!=531.5 else None
    if f!=531.5:
        camera.data.ortho_scale=width+(lens-width)*merge
        keys(camera.data,'ortho_scale',T,True)
    if f==531.5:
        dolly.location=target;dolly.keyframe_insert('location',frame=f)
        camera.data.ortho_scale=width;camera.data.keyframe_insert('ortho_scale',frame=f)
from pinch import palm_release
palm_release(sc,late,camera)
# Preserve the rider leaving the frame and the monolithic skirt transfer
# by restoring saved actions above the landing of the extended controls.
sc.frame_start=532;sc.frame_end=801
sc.name='03   Night flight';sc['chapter']='overture'
sc['shot_file']='0532_overture_03_Night_flight.blend'
sc.timeline_markers.clear()
for f,name in ((532,'Lift'),(560,'Coast'),(636,'Streaks'),(655,'Bank'),(692,'Drift'),(749,'Approach'),(766,'Pinch')):
    sc.timeline_markers.new(name,frame=f)
sc.frame_set(648)
sc.render.resolution_x=1440;sc.render.resolution_y=1080
bpy.ops.wm.save_as_mainfile(filepath=str(Path('project',sc['shot_file']).resolve()),compress=True)
info=json.loads(Path('originals/overture.json').read_text())
info=[o for o in info if o['start'] in (367,445,802)]
info[1].update(start=532,objects=len(sc.objects),file=sc['shot_file'])
Path('project/overture.json').write_text(json.dumps(info,indent=2))
