"""Publish the two long takes with the finishing passes on the saved geometry.
Each take has shared animation. Only work range, output path and title vary.
Run inside the closing directory. Source builds apply the same modules directly.
"""
import os,sys,json,time,bpy
from pathlib import Path
sys.path.insert(0,str(Path('src').absolute()))
import profile7,stride7
def polish(s):
    assert s.render.fps==30
    stride7.apply(s)
    profile7.apply(s)
    s['v7_finishing']='V7 • reach and profile'
    return refine(s)
def refine(s):
    import gourd8,bead8,interlace8
    gourd8.apply(s)
    bead8.apply(s)
    interlace8.apply(s)
    import fold8
    fold8.apply(s)
    import seam8
    seam8.apply(s)
    assert s['calmer_flask_v8'] and s['bead8'] and s['interlace8']
    return s
def main():
    trial='--trial' in sys.argv
    start=time.time()
    for chapter in ('autumn','finale'):
        manifest=Path('project',chapter+'.json')
        entries=json.loads(manifest.read_text())
        source=Path('../../v7/closing/project') if '--from-previous' in sys.argv else manifest.parent
        bpy.ops.wm.open_mainfile(filepath=str((source/entries[0]['file']).absolute()),load_ui=False)
        bpy.context.preferences.filepaths.save_version=0
        s=refine(bpy.context.scene) if bpy.context.scene.get('v7_finishing') else polish(bpy.context.scene)
        assert s['chapter']==chapter
        dest=Path('.cache/finishing');dest.mkdir(parents=True,exist_ok=True)
        for entry in entries:
            s.name=entry['title']
            s.frame_start=1;s.frame_end=entry['end'];s.frame_start=entry['start']
            s.frame_set((s.frame_start+s.frame_end)//2)
            s.render.filepath='//../renders/'+entry['file'][:-6]+'/'
            entry['objects']=len(s.objects)
            target=dest/entry['file']
            bpy.ops.wm.save_as_mainfile(filepath=str(target.absolute()),compress=True,relative_remap=False,copy=True)
            print('saved',s.frame_start,s.frame_end,s['chapter'],entry['objects'],len(bpy.data.actions),round(time.time()-start,1),flush=True)
            if trial:return
        (dest/manifest.name).write_text(json.dumps(entries,ensure_ascii=False,indent=2))
    for chapter in ('autumn','finale'):
        manifest=Path('project',chapter+'.json')
        entries=json.loads((dest/manifest.name).read_text())
        for entry in entries:
            (dest/entry['file']).replace(manifest.parent/entry['file'])
        (dest/manifest.name).replace(manifest)
if __name__=='__main__':main()
