"""Conservative geometric clearance for the released bead, in actor metres.
The centre-to-triangle distance minus the farthest bead vertex is a lower
bound on the actual clearance, including for every intervening triangle.
Stand-alone: PROBE=src/check_lastdrop.py ./study.sh disk verify 320
"""
import bpy
from math import degrees
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def check(model):
    obs=model.s.objects
    suika=obs['Suika • Root']
    lip=obs['Landing point • lower lip']
    liquid=obs['Nectar']
    g=obs['Hyotan']
    wet=next(o for o in g.children if o.name.startswith('Meniscus'))
    assert model.s.get('single_last_drop')
    assert not any(o.name.startswith(('Falling sip','Final drop','Last drop')) and o.type=='MESH' for o in obs)
    assert liquid.data.shape_keys.key_blocks.get('Recoil • freed crown')
    parts=[o for o in suika.children_recursive if o.type=='MESH' and not o.hide_render and o not in g.children_recursive]
    wall=[]; gap=[]; air=[]; release=[]; drift=[]; tilts=[]
    for i in range(9992,10105):
        f=i/2
        model.clock(f)
        scale=suika.matrix_world.to_scale().x
        centre=liquid.matrix_world@Vector((0,0,.026))
        axis=(liquid.matrix_world.to_3x3()@Vector((0.,0.,1.))).normalized()
        tilts.append((degrees(axis.angle(Vector((0.,0.,-1.)))),f))
        if f>5049:continue
        if f<=5030:
            # Film and crown never lose their shared point on the rim.
            d=(wet.matrix_world.translation-liquid.matrix_world.translation).length/scale
            wall.append((d,f))
            error=(liquid.matrix_world.translation-wet.matrix_world.translation)/scale-Vector((0,0,.00030))
            drift.append((error.length,f))
        if f<5025:continue
        dg=bpy.context.evaluated_depsgraph_get()
        verts=[liquid.matrix_world@v.co for v in liquid.evaluated_get(dg).data.vertices]
        radius=max((v-centre).length for v in verts)
        air.append(((min(v.z for v in verts)-lip.matrix_world.translation.z)/scale,f))
        if f>=5031:
            cap=[wet.matrix_world@v.co for v in wet.evaluated_get(dg).data.vertices]
            release.append(((min(v.z for v in cap)-max(v.z for v in verts))/scale,f))
        best=999
        for o in parts:
            eo=o.evaluated_get(dg)
            origin=eo.matrix_world.inverted_safe()@centre
            low=Vector(eo.bound_box[0]);high=Vector(eo.bound_box[6])
            delta=Vector([max(low[k]-origin[k],origin[k]-high[k],0) for k in range(3)])
            sizes=eo.matrix_world.to_scale()
            if delta.length*min(sizes)>best:continue
            # Non-uniform scales are retained in the triangle soup.
            pts=[eo.matrix_world@v.co for v in eo.data.vertices]
            faces=[t.vertices[:] for t in eo.data.loop_triangles]
            tree=BVHTree.FromPolygons(pts,faces,all_triangles=True)
            _,_,_,d=tree.find_nearest(centre)
            if d is not None and d<best:best=d;name=eo.name
        gap.append(((best-radius)/scale,f,name))
    print('Wet edge / crown overlap target .0003000 m, maximum %.7f m at F%g'%max(wall))
    print('Wet edge / crown lock max drift %.7f m at F%g'%max(drift))
    print('Liquid / lowest film position minimum air %.7f m at F%g'%min(release))
    print('Liquid / lip minimum height %.7f m at F%g'%min(air))
    print('Liquid / actor conservative surface clearance %.7f m at F%g near %s'%min(gap))
    print('Bead axis / vertical max %.4f degrees at F%g'%max(tilts))
    assert max(tilts)[0]<9.01
    assert max(drift)[0]<.000005 and min(release)[0]>0 and min(air)[0]>.012 and min(gap)[0]>.003
if __name__=='__main__':check(model)
