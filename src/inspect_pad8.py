"""Independent oblique views of the original palm, thumb and four phalange chains.
Run with Blender on the 30Hz closing take. Geometry is read, never written.
"""
from pathlib import Path
import sys,os
sys.path[:0]=[str(Path(p).resolve()) for p in ['showcase','src','.tools/lib']]
from studio import *
dest=Path('.cache/pad');dest.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
assert s.render.fps==30 and s.get('interlace8')
for ob in s.objects:
    if ob.type!='MESH':continue
    ob.hide_render=not ob.get('fold8') or ob['fold8']=='Forearm'
m=Model(512,384,2)
m.offsets=np.r_[0,np.cumsum(m.count[:,1]*3)]
m.pristine=m.idx.copy();m.sels={};m.show=np.ones(len(m.obs),dtype=bool)
for j,ob in enumerate(m.obs):
    m.count[j,2]=3 if ob['fold8'].startswith('Thumb') else 2 if ob['fold8'].startswith('Wrist') else 8
for f in (6275,6277,6278,6279,6281,6283,6284,6285,6286,6287,6288,6290):
    m.clock(f)
    dg=bpy.context.evaluated_depsgraph_get()
    ink=s.objects['XI • Ink'].matrix_world.inverted_safe()
    for side in (1,-1):
        m.show=np.array([o['fold_side']==side for o in m.obs])
        xyz=[]
        for ob in m.obs:
            if ob['fold_side']!=side:continue
            obj=ob.evaluated_get(dg)
            M=ink@obj.matrix_world
            xyz.extend([(M@v.co)[:] for v in obj.data.vertices])
        xyz=np.array(xyz);aim=(xyz.max(0)+xyz.min(0))/2
        for index,(yaw,pitch) in enumerate([(0,0),(154,16),(178,-6),(27,14)]):
            mat=view(Vector(aim),yaw,pitch)
            points=xyz @ np.array(mat.to_3x3()).T+np.array(mat.translation)
            dx,dy=(points.max(0)-points.min(0))[:2]
            center=(points.max(0)+points.min(0))/2
            mat.translation.x-=center[0];mat.translation.y-=center[1]
            out,z=shade(m,mat@ink,max(dx,dy*4/3)*1.19,True)
            out.save(dest/f'{f}-{side}-{index}.png',compress_level=1)
