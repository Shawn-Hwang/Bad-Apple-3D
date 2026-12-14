"""Small F12 renders through the edited scene strips, independent of the CPU silhouette renderer."""
import bpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
m=bpy.context.scene
assert m.sequence_editor
for scene in bpy.data.scenes:
    scene.render.resolution_percentage=25
    scene.render.threads_mode='FIXED';scene.render.threads=2
    scene.cycles.samples=4
    scene.cycles.device='CPU'
for n in (587,1009,1223,1314,1765,2333,2647,2949,3328,3442,3540,4052,4517,4772,6041,6979,7458,7505,7525,7539,7553,8050,8858,9050,9570,9912,9974,10012,10051,10060,10066,10087,10262,10478,10647,10676,10708,10720,11228,11440,11521,11574,11617,12402,13105):
    if 'partial' in bpy.data.filepath and n not in (587,1009,1223,1314,2333,2647,2949,3540,4052,4517,7458,7539):continue
    m.frame_set(n)
    m.render.filepath=str(root/('.cache/preflight' if 'partial' in bpy.data.filepath else 'review')/f'Native_{n:05d}.png')
    m.render.image_settings.file_format='PNG'
    bpy.ops.render.render(write_still=True)
    print('Tested',n,flush=True)
