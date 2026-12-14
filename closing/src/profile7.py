"""Elly in profile. Design sections in mm, with a shared skin at the nose.
Only the central portion of each section carries the lip or nose relief.
"""
import bpy, bmesh
from math import exp,cos,sin,tau
from finish_mesh import inbetweens
# height, cheek half-width, base depth, rear, centre relief, half-width of relief
sections=[
(-175, 10,115,-95,0,36),(-173,33,129,-74,0,34),
(-169,54,138,-42,1,32),(-160,74,144,-23,1,32),
(-150,91,146,4,1,32),(-142,105,147,25,1,34),(-135,113,149,39,2,34),
(-129,118,151,50,5,33),(-125,121,152,56,7.6,32),(-120,125,153,66,3,32),
(-117,126,154,71,4,33),(-114,128,154,77,8.8,33),(-111,130,155,82,7.4,32),
(-106,134,156,89,4,31),(-99,138,157,99,2,27),
(-90,142,158,111,2.5,23),(-84,145,159,118,5,22),
(-80,147,160,122,11,22),(-76,149,161,125,19,22),
(-71,151,162,129,29,21),(-67,153,162,132,31,21),
(-62,154,162,135,27,20),(-55,156,162,139,18,19),
(-45,159,162,145,12,19),(-32,161,162,151,7,21),
(-17,163,164,160,3,24),(.0,164,169,167,1,27),
(21,164,174,174,0,28),(86,158,166,166,0,28),(139,126,140,140,0,28),
(180,61,84,84,0,30),(188,26,38,38,0,32)]
def apply(s):
    a=s.objects.get('Elly • Root')
    if a is None:return
    h=next(o for o in a.children_recursive if o.name.startswith('Head.'))
    jaw=next(o for o in h.children if o.name.startswith('Cheek • lips'))
    if jaw.get('continuous_profile'):return
    nose=next(o for o in h.children if o.name.startswith('Nasal bridge'))
    n=144
    verts=[];faces=[]
    rows=inbetweens(sections,4)
    for j,(z,rx,f,b,rel,rad) in enumerate(rows):
        for i in range(n):
            t=tau*i/n
            x=rx*sin(t);u=cos(t)
            y=(b-f-(b+f)*u)*.5
            v=max(0.,u)
            y-=rel*exp(-(x/rad)**2)*v**2
            # round out the alae on each side, with a shallow inset under the tip
            y-=4.2*exp(-((abs(x)-16)/9)**2-((z+73)/7.1)**2)*v
            y-=1.6*exp(-((abs(x)-8)/8)**2-((z+112)/4.8)**2)*v
            y+=15.0*min(1,max(0,(-z-102)/70))**1.35*v
            zz=z+min(1,max(0,(-70-z)/90))*min(53,max(0,(y+103)*.273))
            verts.append((x*.001,y*.001,zz*.001))
            if j:
                p=n*(j-1);q=(i+1)%n
                faces.append((p+i,p+q,p+q+n,p+i+n))
    b=len(verts);verts.extend([(0,-.105,-.1754),(0,0,.191)])
    for i in range(n):
        q=(i+1)%n
        faces.extend([(b,q,i),(b+1,b-n+i,b-n+q)])
    src=jaw.data
    mesh=bpy.data.meshes.new('Elly • continuous malar and nasal surface')
    mesh.from_pydata(verts,[],faces);mesh.update()
    for mat in src.materials:mesh.materials.append(mat)
    bm=bmesh.new();bm.from_mesh(mesh)
    assert all(e.is_contiguous for e in bm.edges)
    assert len(bm.verts)-len(bm.edges)+len(bm.faces)==2 and bm.calc_volume(signed=True)>0
    bm.free()
    for poly in mesh.polygons:poly.use_smooth=True
    jaw.data=mesh
    if not src.users:bpy.data.meshes.remove(src)
    bpy.data.objects.remove(nose,do_unlink=True)
    jaw['continuous_profile']='v7 • one closed surface from chin to brow'
    print('profile',len(verts),'vertices',len(faces),'faces',flush=True)
    # Lift the wisps where they would otherwise touch the tip in side view.
    for ob in h.children:
        if ob.name.startswith(('Forelock • wind','Bangs.')):
            for v in ob.data.vertices:
                x,y,z=v.co
                t=min(1,max(0,(.095-z)/.131))**1.7*min(1,max(0,(-y-.117)/.082))
                v.co.z+=t*.037
                v.co.y+=t*.011
