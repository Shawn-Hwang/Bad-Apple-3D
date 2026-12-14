"""Build the seven-second scene, retime transforms to native 60 Hz and pack music."""
import os,sys,json
from pathlib import Path
sys.path.insert(0,os.path.abspath("src"))
import stage as S
import bpy
import reimu
import numpy as np
S.seq="reimu"
reimu.build()
sc=S.scene
S.file='Reimu_v5_1.blend'
sc.name='Reimu • 2 × 2'
sc['shot_file']=S.file
sc['display_rate']=60
sc['tempo_bpm']=138
sc.render.resolution_x=1440
sc.render.resolution_y=1080
sc.render.fps=60
sc.render.fps_base=1
sc.frame_end=420
sc.render.filepath='//../renders/reimu_'
sc.render.image_settings.file_format='PNG'
sc.render.use_sequencer=False
sc.render.use_motion_blur=True
sc.render.motion_blur_shutter=.32
sc.render.film_transparent=False
sc.cycles.samples=16
sc.sync_mode='AUDIO_SYNC'
# Every Action slot, including shape keys, lens and object transforms.
for action in bpy.data.actions:
    for curve in (fc for layer in action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves):
        k=curve.keyframe_points
        if not k:continue
        buf={}
        for field in ('co','handle_left','handle_right'):
            v=np.empty(len(k)*2,dtype=np.float32)
            k.foreach_get(field,v)
            v[::2]=2*v[::2]-1
            buf[field]=v
        for field,v in buf.items():k.foreach_set(field,v)
        if k[-1].co.x>420:
            # Keep evaluation up to the last exposure, discard continuation keys.
            edge=420.
            last=curve.evaluate(edge)
            before=curve.evaluate(edge-.5)
            while len(k) and k[-1].co.x>edge:k.remove(k[-1],fast=True)
            if not k or k[-1].co.x<edge:
                if k and k[-1].co.x<edge-.5:k.insert(edge-.5,before,options={'FAST'})
                k.insert(edge,last,options={'FAST'})
            curve.update()
    action.update_tag()
sc.timeline_markers.clear()
for n in range(-5,3):
    first=reimu.COUNT+n*reimu.T
    side='L' if n%2==0 else 'R'
    for pos,label in [(0,'1'),(8.45,'↑'),(reimu.B,'2'),(18.5,'→' if side=='L' else '←')]:
        fr=round(2*(first+pos)-1)
        if 1<=fr<=420:sc.timeline_markers.new(side+' '+label,frame=fr)
music=Path('media/Seven.wav').resolve()
audio=sc.sequence_editor_create().strips.new_sound('Bad Apple!! • 7 s',str(music),1,1)
audio.sound.pack()
assert audio.sound.packed_file.size==music.stat().st_size
audio.sound.filepath='//../media/Seven.wav'
audio.sound.use_memory_cache=True
audio.show_waveform=True
notes=bpy.data.texts.new('START • 说明')
notes.write('灵梦 · 换重心    v5.1\n60 fps   1—420   1440 × 1080\nL、R 为画面方向。1 和 2 为同侧两次下沉，↑ 为回升，横箭头为换边。\n小键盘 0 切换镜头，空格播放。时间轴已对齐内嵌七秒音乐。\nRoot 控制骨盆，Spine 控制躯干，Head 与两肩独立。踝关节由支撑点反解烘焙。\nF12 直接渲染几何剪影。发行片另用 src/render.py 做空间与时间采样和柔焦。\n')
S.finish()
# The external sampler expresses time in 30 Hz reference-frame coordinates.
S.takes[0].update(end=210,scene_fps=60,scene_end=420)
Path('project/reimu.json').write_text(json.dumps(S.takes,indent=2,ensure_ascii=False))
