"""Re-evaluate the packed rig alone. Export timing and pose data for subsequent editing."""
from pathlib import Path
import sys,csv,math
import bpy
from mathutils import Vector
s=bpy.context.scene
assert s.render.fps==60 and s.frame_start==1 and s.frame_end==420
assert s.sequence_editor.strips[0].sound.packed_file
assert all(i.source not in ('MOVIE','SEQUENCE','FILE') for i in bpy.data.images)
labels={m.frame:m.name for m in s.timeline_markers}
def xyz(obj,offset=(0,0,0)):
    return s.objects[obj].matrix_world@Vector(offset)
with Path('review/poses.csv').open('w') as stream:
    writer=csv.writer(stream)
    writer.writerow(['frame60','seconds','marker','waist_x_mm','waist_z_mm','head_x_mm','head_z_mm','head_tilt_deg','shoulder_R_z_mm','shoulder_L_z_mm','toe_R_z_mm','toe_L_z_mm','heel_R_z_mm','heel_L_z_mm','ortho_width_m'])
    for d in range(1,421):
        s.frame_set(d)
        waist=xyz('Spine')
        head=xyz('Head')
        row=[waist.x,waist.z,head.x,head.z]+[xyz('Shoulder.'+side).z for side in 'RL']
        for y in (-.206,.07):
            for side in 'RL':
                row.append(xyz('Ankle.'+side,(0,y,-.088)).z)
        row=[round(x*1000,3) for x in row]
        row.insert(4,round(math.degrees(s.objects['Head'].matrix_world.to_euler().y),3))
        writer.writerow([d,round((d-1)/60,5),labels.get(d,'')]+row+[round(s.camera.data.ortho_scale,5)])
