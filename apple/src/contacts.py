"""Geometric QA. Distances in mm from deformed skin vertices to the fruit.
Negative = overlap, not an image-space threshold. Records one row per frame."""
import csv,sys,os
sys.path.insert(0,os.path.abspath('src'))
from render import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
out=[]
for part in ('offer','bite'):
    shot=shots([part])[0]
    m=load_shot(shot)
    dg=bpy.context.evaluated_depsgraph_get()
    def joint(name):return m.s.objects[name].evaluated_get(dg)
    for d in range(shot['start']*2-1,shot['end']*2+1):
        if "--sample" in sys.argv and (d<995 or d>1048 or d%2==0):continue
        f=(d+1)/2;m.clock(f)
        fruit=joint('Apple • flesh')
        co=fruit.matrix_world.inverted()
        tree=BVHTree.FromPolygons([v.co for v in fruit.data.vertices],[p.vertices[:] for p in fruit.data.polygons])
        def distance(p):
            x,n,_,dist=tree.find_nearest(p)
            # At concave edges the face normal is not a reliable sign.
            # Check parity along a skew ray before reporting an overlap.
            sign=1
            if (p-x).dot(n)<0:
                direction=Vector((.0339,1,.1254))
                point=p
                for trial in range(18):
                    hit=tree.ray_cast(point,direction)[0]
                    if hit is None:break
                    sign=-sign;point=hit+direction*.000001
            return sign*dist*1000
        def measure(o,selection=None):
            tr=co@o.matrix_world
            verts=o.data.vertices
            if selection is None: return round(min(distance(tr@v.co) for v in verts),3)
            return round(min(distance(tr@verts[j].co) for j in selection),3)
        row=dict(shot=part,d=d,F=f)
        skin=joint('Profile • lips, bridge and jaw')
        n=skin['profile_u']
        bands=[m.s.objects[skin.name].data.vertices[k].co.z for k in range(0,len(skin.data.vertices),n)]
        for name,lower,upper in [('nose',-.08,-.022),('upper',-.1028,-.080),('lower',-.117,-.1028),('chin',-.17,-.117)]:
            row[name]=measure(skin,[i*n+(j%n) for i,z in enumerate(bands) if lower<=z<upper for j in range(-10,11)])
        for name in ('Index','Middle','Ring','Little','Thumb'):
            row[name]=measure(joint(name+' • grip'))
        row['socket']=round((joint('Palm • fruit socket').matrix_world.translation-fruit.matrix_world.translation).length*1000,4)
        row['jaw']=round(skin.data.shape_keys.key_blocks['Hinge • open'].value,4)
        row['cut']=round(fruit.data.shape_keys.key_blocks['Bite • incisor arc'].value,4)
        out.append(row)
    print(part,len(out),flush=True)
with open('review/contacts.csv','w') as text:
    table=csv.DictWriter(text,fieldnames=list(out[0]));table.writeheader();table.writerows(out)
