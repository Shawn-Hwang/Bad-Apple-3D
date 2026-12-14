"""Lock the drop's Euler branch and clear the last pre-lift elbow draft.
All rotations are XYZ. Suika faces -90° around Z, so the local droplet
is Rx(180°), then the rocking pitch, then Rz(+90°). Its world-space
copy under Alice's origin carries the same pitch without that final yaw.
"""
from math import radians,pi
import bpy,sys,os
sys.path.insert(0,os.path.abspath("src"))
from closing_motion import sample
def curves(o):
    ad=o.animation_data
    return [fc for layer in ad.action.layers for strip in layer.strips
            for bag in strip.channelbags if bag.slot_handle==ad.action_slot.handle for fc in bag.fcurves]
def pitch(f):
    return sample([(5030,0),(5033,-6),(5036,5),(5040,-3),(5043,9),(5046,4),(5050,-9),(5052,0)],f)[0]
def finish(s):
    if s.get('last_bead_axis')=='XYZ • vertical':return
    assert s.get('single_last_drop') and s.render.fps==30
    actor=s.objects['Suika • Root']
    tear=next(o for o in actor.children if o.name.startswith('Tear'))
    nectar=s.objects['Nectar']
    for ob,z in [(tear,pi/2),(nectar,0.)]:
        assert len([c for c in curves(ob) if c.data_path=='rotation_euler'])==3
        for fc in curves(ob):
            if fc.data_path!='rotation_euler':continue
            for point in fc.keyframe_points:
                f=point.co.x
                if 4985<=f<=5052:
                    point.co.y=(pi,radians(pitch(f)),z)[fc.array_index]
            fc.update()
    for prefix in ('Shoulder.R','Elbow.R','Wrist.R'):
        joint=next(o for o in actor.children_recursive if o.name.startswith(prefix))
        for fc in curves(joint):
            if fc.data_path!='rotation_euler':continue
            keys=fc.keyframe_points
            for j in reversed(range(len(keys))):
                if abs(keys[j].co.x-4975)<.01:keys.remove(keys[j],fast=True)
            fc.update()
    s['last_bead_axis']='XYZ • vertical'
    s.frame_set(s.frame_current)

def patch():
    import json
    from pathlib import Path
    base=Path('project')
    temp=Path('.cache/axial');temp.mkdir(exist_ok=True)
    paths=[]
    for part in ('autumn','finale'):
        for line in json.loads((base/(part+'.json')).read_text()):
            f=base/line['file'];src=f.stat().st_mtime_ns
            bpy.ops.wm.open_mainfile(filepath=str(f.absolute()),load_ui=False)
            bpy.context.preferences.filepaths.save_version=0
            s=bpy.context.scene
            assert s.get('stride7') and s.get('v7_finishing') and s['chapter']==part
            finish(s)
            for ob in (s.objects['Nectar'],):
                for c in curves(ob):
                    if c.data_path=='rotation_euler':
                        for k in c.keyframe_points:
                            assert abs(c.evaluate(k.co.x)-(pi,radians(pitch(k.co.x)),0.)[c.array_index])<.00001
            target=temp/f.name
            bpy.ops.wm.save_as_mainfile(filepath=str(target.absolute()),compress=True,relative_remap=False,copy=True)
            paths.append((f,target,src))
            print('axis',len(paths),s.name,s.get('v7_finishing'),flush=True)
    assert len(paths)==17 and all(f.stat().st_mtime_ns==src for f,_,src in paths)
    for f,source,_ in paths:source.replace(f)
if __name__=='__main__':patch()
