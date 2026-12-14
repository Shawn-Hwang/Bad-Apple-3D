"""Pose-space pleat clearance pass on the 30 Hz authoring model.

All samples come from the 3-D actor's own joint positions and simulated
garment. The result is additive sections in ordinary Blender shape keys.
Incoming spring, gust and stride controls remain editable. This module does
not access images, the render camera, material IDs or the reference movie.
"""
import sys,os
sys.path.insert(0,os.path.abspath('.tools/lib'))
from mathutils import Matrix,Vector
import numpy as np
import bpy
from overlap import smooth

def cuts(*sections):
    return sorted(set(f for sec in sections for f in sec))
def mesh_points(mesh):
    arr=np.empty((len(mesh.vertices),3),'f')
    mesh.vertices.foreach_get('co',arr.ravel())
    return arr
def markers(root):
    parts=[]
    for side in ('.R','.L'):
        for label,stations in (
                ('Hip',[(0,.088),(.064,.102),(.138,.112),(.216,.108),(.299,.096),
                       (.382,.084),(.447,.075)]),
                ('Knee',[(0,.077),(.08,.082),(.165,.085),(.245,.073),(.32,.061),
                         (.40,.055),(.437,.052)]),
                ('Ankle',[(.018,.073)])):
            o=next(ob for ob in root.children_recursive if ob.name.startswith(label+side))
            for z,r in stations:parts.append((o,Vector((0.,-.024 if label=='Ankle' else 0.,-z)),r))
    return parts

def offset(pts,joints,cloth_to_root,name,inner):
    # A smooth convex clearance envelope with a wider allowance below a
    # moving knee. Solve each angular sector independently. No other view
    # or actor participates in this local operation.
    fast=name.startswith('Shanghai')
    # Angular sectors use the yaw of the waist. A gust may tilt the
    # dressing control, but the downstage panel need not follow the
    # entire tilt into the legs, or plunge beneath the floor.
    m=np.asarray(cloth_to_root,dtype='f')
    old=pts@m[:3,:3].T+m[:3,3]
    yaw=cloth_to_root.to_euler().z
    d=np.asarray(Matrix.Rotation(yaw,3,'Z'),dtype='f')
    ref=(pts*np.asarray(cloth_to_root.to_scale(),dtype='f'))@d.T
    x,y,z=ref.T
    rho=np.maximum(np.hypot(x,y),1e-6)
    dx=x/rho;dy=y/rho
    radial=old[:,0]*dx+old[:,1]*dy
    cx,cy,cz,rr=joints.T
    reach=(dx[:,None]*cx+dy[:,None]*cy+rr)
    dz=z[:,None]+m[2,3]-cz
    below=np.maximum(0,-dz)
    above=np.maximum(0,dz)
    reach-=(.196 if fast else .169)*above+.049*below
    target=reach.max(axis=1)
    # Preserve the waist and the pleat rhythm on the expanded rings.
    bias=.008 if inner else .028
    target+=bias+.007*np.cos(21*np.arctan2(dy,dx)+.51)
    if name=='Yuuka':target+=.049*np.maximum(0,-z)
    width=.228+(2.42 if fast else 1.43)*np.maximum(0,-z)
    gap=np.minimum(target,width)-radial
    amount=.5*(gap+np.sqrt(gap*gap+.000105))
    u=np.clip((.14-z)/.156,0.,1.)
    amount*=u*u*(3.-2.*u)
    change=np.zeros_like(pts)
    change[:,0]=dx*amount
    change[:,1]=dy*amount
    change[:,2]=.645*np.maximum(0,z+m[2,3]-old[:,2])
    if name=='Yuuka':
        floor=np.maximum(.016,z*.953+m[2,3])
        change[:,2]=np.maximum(0.,floor-old[:,2])
    change=change@np.asarray(cloth_to_root.inverted().to_3x3(),dtype='f').T
    return change

def compute(sc):
    if sc.get('display_rate')==60:raise RuntimeError('Apply to the 30 Hz source scene.')
    result={}
    profiles=[
        ('Suika',cuts(range(4900,5047,3))),
        ('Alice',cuts(range(5066,5119,5),range(5119,5222,14),[5223])),
        ('Shanghai • Nitori',cuts(range(5069,5198,21),range(5198,5215,4),
                                 range(5215,5338,2),range(5338,5423,7))),
        ('Yuuka',cuts(range(5430,5580,7),range(5580,5662,4),[5664,5673,5682])),
        ('Elly',cuts(range(5651,5728,3),range(5728,5842,12),[5843])),
        ('Marisa',cuts(range(6099,6157,5),range(6157,6256,4),[6257,6265,6270])),
    ]
    original=sc.frame_current
    for name,frames in profiles:
        a=sc.objects.get(name+' • Root')
        if not a:continue
        skirt=next(o for o in a.children if o.name.startswith('Skirt • pivot'))
        cloth=[o for o in skirt.children if o.name.startswith(('Dress','Petticoat'))]
        guide=markers(a)
        for o in cloth:result[o.name]=[]
        for f in frames:
            sc.frame_set(f)
            deps=bpy.context.evaluated_depsgraph_get()
            for o in cloth:
                now=o.evaluated_get(deps)
                pts=mesh_points(now.data)
                matrix=a.matrix_world.inverted_safe()
                to_root=a.matrix_world.inverted_safe()@now.matrix_world
                joints=np.asarray([(*((matrix@bone.matrix_world)@p),r)
                                   for bone,p,r in guide],dtype='f')
                extra=offset(pts,joints,to_root,name,o.name.startswith('Petticoat'))
                result[o.name].append((f,extra))
        print('Fit',name,len(frames),flush=True)
    # A bow along the side of the folded prop keeps its free end clear
    # of Elly's hips as she bends across it. Both hand seats are fixed.
    folded=sc.objects.get('Fold');arc=sc.objects.get('Long arc')
    if arc and folded and sc.objects.get('Elly • Root'):
        actor=sc.objects['Elly • Root']
        palms=[next(o for o in actor.children_recursive if o.name.startswith('Wrist.'+side)) for side in ('L','R')]
        for o in folded.children:result[o.name]=[]
        for f in [5650,5656,5662,5667,5670,5675,5683,5687,5690,5692,5694,5696,5698,5701,5705]:
            sc.frame_set(f)
            deps=bpy.context.evaluated_depsgraph_get()
            inv=arc.matrix_world.inverted_safe()
            start=max((inv@p.matrix_world@Vector((0,0,-.087))).x for p in palms)+.047
            if f<5667:start=-.389
            amount=.361*smooth((f-5650)/14)*(1-smooth((f-5689)/13))
            for o in folded.children:
                R=inv@o.matrix_world
                m=np.asarray(R,dtype='f')
                pts=mesh_points(o.evaluated_get(deps).data)
                x=pts@m[0,:3]+m[0,3]
                w=np.clip((x-start)/.389,0,1)
                q=np.clip((x-.42)/.457,0,1)
                mag=amount*w*w*(3-2*w)*(1-q*q*(3-2*q))
                slope=np.asarray(R.inverted_safe().to_3x3()@Vector((0,-1,0)),dtype='f')
                result[o.name].append((f,mag[:,None]*slope))
    sc.frame_set(original)
    return result

def apply(sc,plan=None):
    if sc.get('closing_fit'):return
    import parasol_hem
    parasol=next((o for o in sc.objects if o.name.startswith('Scalloped silk')),None)
    if parasol:parasol_hem.finish(parasol.parent)
    if plan is None:plan=compute(sc)
    for name,items in plan.items():
        o=sc.objects[name]
        if not o.data.shape_keys:o.shape_key_add(name='Base pleats')
        n=len(o.data.vertices)
        base=np.empty(n*3,'f')
        o.data.shape_keys.key_blocks[0].data.foreach_get('co',base)
        for j,(f,extra) in enumerate(items):
            k=o.shape_key_add(name='Clearance • %04d'%f,from_mix=False)
            k.data.foreach_set('co',base+extra.ravel())
            for index,value in ((j-1,0.),(j,1.),(j+1,0.)):
                if 0<=index<len(items):
                    k.value=value
                    k.keyframe_insert('value',frame=items[index][0])
    sc['closing_fit']=1
    sc.frame_set(sc.frame_current)
    return plan
