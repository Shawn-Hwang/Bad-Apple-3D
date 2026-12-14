"""Distance from the actual edited face to the incompletely eaten fruit in flight."""
from pathlib import Path
import bpy,csv
from mathutils.bvhtree import BVHTree
s=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
a=s.objects['Pome • continuous skirt lining']
profile=next(o for o in s.objects['Head.001'].children_recursive if o.name.startswith('Profile • lips'))
n=profile['profile_u']
rows=[profile.data.vertices[k].co.z for k in range(0,len(profile.data.vertices),n)]
bands={key:[i*n+(j%n)for i,z in enumerate(rows) if low<=z<high for j in range(-11,12)]
 for key,low,high in [('nose',-.08,-.025),('upper',-.1028,-.080),('lower',-.117,-.1028),('chin',-.17,-.117)]}
def distance(p):
    y,no,_,dist=tree.find_nearest(p)
    return (-1 if (p-y).dot(no)<0 else 1)*dist
data=[]
for d in range(1063,1333):
    f=(d+1)/2
    s.frame_set(int(f),subframe=f-int(f))
    face=profile.evaluated_get(dg)
    fruit=a.evaluated_get(dg)
    mesh=fruit.data
    tree=BVHTree.FromPolygons([fruit.matrix_world@v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons])
    geo=face.data.vertices
    mat=face.matrix_world
    data.append(dict(d=d,F=f,**{key:round(1000*min(distance(mat@geo[i].co) for i in region),3)for key,region in bands.items()}))
with Path('review/flight_contacts.csv').open('w') as fp:
    writer=csv.DictWriter(fp,fieldnames=list(data[0]))
    writer.writeheader()
    writer.writerows(data)
for l,r in [(532,560),(561,600),(601,666.5)]:
    print(l,r,[(k,min((o[k],o['F'])for o in data if l<=o['F']<=r))for k in bands])
