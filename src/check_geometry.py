"""Inspect the released .blend in three dimensions, without loading any renders."""
import bpy, bmesh, json, sys, math, io, contextlib
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'closing/src'))
import check_lastdrop
def scene(number):
    s=next(sc for sc in bpy.data.scenes if sc.name.startswith(number+' '))
    bpy.context.window.scene=s
    s.frame_set(s.frame_start)
    bpy.context.evaluated_depsgraph_get()
    bpy.context.view_layer.update()
    assert s.render.fps==60
    return s
def find(family,label):
    return next(o for o in family if o.name.startswith(label))
def xyz(p):
    return [round(v,6) for v in p]
data={}
s=scene('21')
wind=find(s.objects,'Wind • Root')
palm=find(s.objects,'Stroke • palm centre')
body=find(wind.children_recursive,'Shoulder.').parent
print(body.name,palm.parent.name,flush=True)
beam=find(s.objects,'Stroke • illuminated trace')
positions={}
for d in range(7505,7569):
    s.frame_set(d)
    bpy.context.view_layer.update()
    loc=palm.matrix_world.translation
    reach=(loc-beam.matrix_world@Vector((0,0,-1))).length
    positions[d]=dict(palm=xyz(loc),lean=round(math.degrees(body.rotation_euler.x),4),heading=round(math.degrees(wind.rotation_euler.z),4),error=round(reach,8))
e=max(positions[d]['error'] for d in range(7535,7551))
assert e<.00001,e
assert positions[7549]['lean']>50
assert abs(positions[7537]['heading'])<3.
data['jump']=dict(max_error_m=e,samples=positions)
print('Jump',positions[7549],flush=True)
class Take:
    def __init__(self,s):
        self.s=s
    def clock(self,f):
        self.s.frame_set(round(2*f-1))
        bpy.context.view_layer.update()
s=scene('30')
log=io.StringIO()
try:
    with contextlib.redirect_stdout(log):check_lastdrop.check(Take(s))
except Exception:
    print(log.getvalue(),flush=True)
    raise
data['liquid']=log.getvalue().splitlines()
print(data['liquid'],flush=True)
s=scene('32')
person=find(s.objects,'Shanghai • Nitori • Root')
base=find(s.objects,'VI • Flight')
wr=find(person.children_recursive,'Wrist.L')
frames={}
for d in range(10623,10710):
    s.frame_set(d)
    bpy.context.view_layer.update()
    rel=base.matrix_world.inverted_safe()@wr.matrix_world
    normal=rel.to_3x3().normalized()@Vector((-1,0,0))
    frames[d]=dict(wrist=xyz(rel.translation),normal=xyz(normal))
low,high=[f(v['normal'][2] for v in frames.values())for f in (min,max)]
data['running_hand']=dict(min_z=low,max_z=high,samples=frames)
print('Palm Z',low,high,flush=True)
assert high<-.48 and low>-.82
s=scene('34')
elly=find(s.objects,'Elly • Root')
jaw=next(o for o in elly.children_recursive if o.get('continuous_profile'))
assert not any(o.name.startswith('Nasal bridge') for o in elly.children_recursive)
bm=bmesh.new();bm.from_mesh(jaw.data)
bm.verts.ensure_lookup_table()
todo=[bm.verts[0]]
seen=set()
while todo:
    v=todo.pop()
    if v in seen:continue
    seen.add(v)
    todo.extend(e.other_vert(v) for e in v.link_edges)
data['profile']=dict(vertices=len(bm.verts),faces=len(bm.faces),connected=len(seen),euler=len(bm.verts)-len(bm.edges)+len(bm.faces),volume=bm.calc_volume(signed=True))
assert all(e.is_contiguous for e in bm.edges)
assert data['profile']['euler']==2 and data['profile']['volume']>0 and len(seen)==len(bm.verts)
bm.free()
print('Cheek structure',data['profile'],flush=True)
(root/'review/geometry.json').write_text(json.dumps(data,indent=2))
