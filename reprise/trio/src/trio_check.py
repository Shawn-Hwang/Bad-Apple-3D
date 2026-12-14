"""Validate the saved Blender scene, including both intermediate 60 Hz poses.
Distances are measured in the coordinate system of each unscaled instrument.
"""
import bpy, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sc=bpy.context.scene
def pick(name,par=None):
    return next(o for o in (par.children_recursive if par else sc.objects) if o.name.split('.')[0]==name)
def root(name):return pick(name+' • Root')
def wrist(actor,side):
    return next(o for o in actor.children_recursive if o.name.startswith('Wrist.'+side))
mer=root('Merlin');lun=root('Lunasa')
violin=pick('Violin',lun);bow=pick('Bow',lun);horn=pick('Trumpet',mer)
head=pick('Head',lun)
center=Vector((0,0,-.016)); dist=[]
monitors={}
def tree(o,mat,side=False):
    return BVHTree.FromPolygons([mat@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons if not side or len(p.vertices)==4])
cloth=[]
for artist in (mer,lun,root('Lyrica')):
    dress=pick('Dress • pleats',artist)
    # The cap across the hem is an internal closing face, not cloth.
    A=tree(dress,dress.matrix_world.inverted()@dress.matrix_world,side=True)
    thighs=[ob for ob in artist.children_recursive if ob.name.startswith('Thigh')]
    cloth.append((artist,dress,A,thighs,[]))
for f in range(2*3348,3579*2+1):
    sc.frame_set(f//2,subframe=.5*(f%2))
    t=(f-2)/60
    for name,obj,hand,goal in [('bow',bow,wrist(lun,'R'),(-.033,-.022,-.018)),
                     ('neck',violin,wrist(lun,'L'),(.455+.012*math.sin(7*t),-.05,-.062)),
                     ('buttons',horn,wrist(mer,'R'),(-.071,-.237,-.026)),('brace',horn,wrist(mer,'L'),(.058,-.249,-.067))]:
        pos=obj.matrix_world.inverted()@hand.matrix_world.translation
        error=(pos-Vector(goal)).length
        monitors.setdefault(name,[]).append((1000*error,.5*f))
    p=bow.matrix_world.inverted()@violin.matrix_world@Vector((.018,0,.078))
    assert .004<p.x<.94
    monitors.setdefault('bridge',[]).append((1000*math.hypot(p.y,p.z),.5*f))
    m=head.matrix_world.inverted()@bow.matrix_world
    x=m.inverted()@center
    delta=(center - m@Vector((min(.94,max(.004,x.x)),0,0))).length
    dist.append((round(delta,4),f/2))
    for artist,dress,A,thighs,hits in cloth:
        m=dress.matrix_world.inverted()
        if any(A.overlap(tree(ob,m@ob.matrix_world)) for ob in thighs):hits.append(f*.5)
    if f%2==0 and f//2 in [3366,3379,3396,3409,3421,3433,3448,3460,3524,3535,3552]:
        e=(horn.matrix_world.to_3x3()@Vector((0,-1,0))).normalized()
        print('Bell',f//2,'pitch',round(math.degrees(math.asin(e.z)),1),'yaw',round(math.degrees(math.atan2(e.x,-e.y)),1))
for k,values in monitors.items():
    mm,f=max(values)
    print(k,len(values),'samples; max deviation (mm)',round(mm,5),'at',f,'over 1 mm',sum(q[0]>1 for q in values))
print('Bow to head centre (m)',min(dist))
for artist,_,_,_,hits in cloth:
    print(artist.name,'thigh vs lateral cloth crossing frames',len(hits),'samples',hits[:5])
