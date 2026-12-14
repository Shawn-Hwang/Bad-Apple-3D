import os,sys,json,importlib
from pathlib import Path
sys.path.insert(0,os.path.abspath('src'))
import bpy,stage as S
import numpy as np
choices={'offer':(211,366,'01_Reimu','Offer.wav',[(211,'Turn'),(232,'Rest'),(275,'Lift'),(294,'Hesitate'),(306,'Press'),(335,'Windup'),(357.5,'Release'),(361,'Sleeve')]),'bite':(445,531,'02_Marisa','Bite.wav',[(445,'Catch'),(459,'Sweep'),(471,'Tail'),(485,'Return'),(501,'Jaw'),(505,'Upper lip'),(511,'Bite'),(525,'Clear')])}
for name in sys.argv[sys.argv.index('--')+1:] or choices.keys():
    first,last,slug,wav,marks=choices[name]
    S.finish()
    S.takes=[];S.seq=name
    mod=importlib.import_module(name)
    mod.build()
    S.file=slug+'.blend'
    sc=S.scene
    sc['shot_file']=S.file;sc['display_rate']=60
    sc.render.resolution_x=1440;sc.render.resolution_y=1080
    sc.render.fps=60;sc.render.fps_base=1
    sc.frame_start=2*first-1;sc.frame_end=2*last
    sc.render.filepath='//../renders/'+slug+'/'
    sc.render.use_sequencer=False
    sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=.34
    sc.cycles.samples=16
    sc.sync_mode='AUDIO_SYNC'
    for action in bpy.data.actions:
        for curve in (fc for layer in action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves):
            k=curve.keyframe_points
            if not k:continue
            props={}
            for field in ('co','handle_left','handle_right'):
                v=np.empty(len(k)*2,dtype=np.float32);k.foreach_get(field,v)
                v[::2]=2*v[::2]-1;props[field]=v
            for field,v in props.items():k.foreach_set(field,v)
        action.update_tag()
    sc.timeline_markers.clear()
    for f,label in marks:sc.timeline_markers.new(label,frame=int(2*f-1))
    music=Path('media',wav).resolve()
    audio=sc.sequence_editor_create().strips.new_sound('Bad Apple!!',str(music),1,sc.frame_start)
    audio.sound.pack();audio.sound.filepath='//../media/'+wav
    audio.sound.use_memory_cache=True
    audio.show_waveform=True
    assert audio.sound.packed_file.size==music.stat().st_size
    S.finish()
    S.takes[0].update(start=first,end=last,display_rate=60)
    Path('project',name+'.json').write_text(json.dumps(S.takes,indent=2,ensure_ascii=False))
