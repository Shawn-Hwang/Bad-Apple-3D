from pathlib import Path
import json,bpy,sys,os
root=Path('project').absolute()
report={}
for name,frame in [('01_Reimu',587),('02_Marisa',1025)]:
    bpy.ops.wm.open_mainfile(filepath=str(root/(name+'.blend')),load_ui=False)
    s=bpy.context.scene;s.frame_set(frame)
    audio=s.sequence_editor.strips[0].sound
    assert audio.packed_file
    assert s.render.fps==60 and len(bpy.data.libraries)==0
    assert all(im.type not in {'IMAGE','MULTILAYER'} or im.source=='GENERATED' or im.packed_file for im in bpy.data.images)
    assert not bpy.data.movieclips
    assert 'Apple • centre' in s.objects and 'Profile • lips, bridge and jaw' in s.objects
    meshes=[ob.data for ob in s.objects if ob.type=='MESH']
    info={'objects':len(s.objects),'meshes':len(meshes),'vertices':sum(len(ob.vertices) for ob in meshes),'native_range':[s.frame_start,s.frame_end],'packed_wav':audio.packed_file.size,'libraries':len(bpy.data.libraries),'movie_clips':len(bpy.data.movieclips),'cameras':[o.name for o in s.objects if o.type=='CAMERA'],'shape_key_count':sum(len(x.shape_keys.key_blocks) for x in meshes if x.shape_keys)}
    report[name]=info
    print(name,info)
Path('review/scenes.json').write_text(json.dumps(report,indent=2))
