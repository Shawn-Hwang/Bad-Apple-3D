"""Check the portable .blend in a separate directory with no project media."""
import hashlib, json, os, shutil, subprocess, tempfile, wave
from pathlib import Path
from array import array
root=Path(__file__).resolve().parents[1]
def check():
    import bpy
    s=bpy.context.scene
    a=bpy.data.sounds[0]
    assert s.name.startswith('00')
    assert s.frame_start==1 and s.frame_end==13146 and s.render.fps==60 and s.render.resolution_y==1080
    assert len(bpy.data.scenes)==41
    assert len(s.sequence_editor.strips)==41
    assert len(bpy.data.libraries)==0
    assert len(bpy.data.movieclips)==0
    assert all(im.source not in ('MOVIE','FILE','SEQUENCE') for im in bpy.data.images)
    assert all(st.scene.camera and st.scene_camera==st.scene.camera for st in s.sequence_editor.strips if st.type=='SCENE')
    for sub in bpy.data.scenes:
        if sub.use_nodes:
            for n in sub.node_tree.nodes:
                if n.type=='R_LAYERS':assert n.scene==sub,(sub,n.scene)
    assert a.packed_file and not Path(bpy.path.abspath(a.filepath)).is_file()
    frames=sorted((st.frame_final_start+st.frame_final_end-1)//2 for st in s.sequence_editor.strips if st.type=='SCENE')
    assert len(frames)==40
    for f in frames:
        s.frame_set(f)
        s.render.filepath=bpy.path.abspath('//F%04d.png'%f)
        bpy.ops.render.render(write_still=True)
        assert Path(s.render.filepath).stat().st_size>0
    s.frame_start=0
    s.frame_end=600
    path=bpy.path.abspath('//mixdown.wav')
    bpy.ops.sound.mixdown(filepath=path,container='WAV',codec='PCM',format='S16')
    with wave.open(path) as f:
        samples=array('h',f.readframes(f.getnframes()))
        assert max(samples)>500
        seconds=f.getnframes()/f.getframerate()
    stats=dict(blender=bpy.app.version_string,objects=len(bpy.data.objects),actions=len(bpy.data.actions),scenes=len(bpy.data.scenes),native_cycles_frames=frames,external_libraries=len(bpy.data.libraries),external_media_files=0,packed_m4a_sha256=hashlib.sha256(a.packed_file.data).hexdigest(),audio_preview_seconds=seconds,peak_sample=max(samples))
    Path(bpy.path.abspath('//results.json')).write_text(json.dumps(stats,indent=2)+'\n')
def run():
    (root/'.cache').mkdir(exist_ok=True)
    test=Path(tempfile.mkdtemp(prefix='native-',dir=root/'.cache'))
    print('Standalone file test',test,flush=True)
    work=test/'only';work.mkdir()
    blender=root/'.tools/blender'
    shutil.copy2(root/'project/Bad_Apple_Master.blend',work/'standalone.blend')
    env=dict(os.environ,PWD=str(work),BLENDER_USER_RESOURCES=str(root/'.cache/blender'),BLENDER_USER_EXTENSIONS=str(root/'.cache/blender/extensions'))
    subprocess.run(['nice','-n','12',str(blender),'--factory-startup','-b',str(work/'standalone.blend'),'-t','3','--python-exit-code','1','-P',str(Path(__file__).resolve())],cwd=work,check=True,env=env)
    result=json.loads((work/'results.json').read_text())
    assert result['packed_m4a_sha256']==hashlib.sha256((root/'media/music.m4a').read_bytes()).hexdigest()
    shutil.copy2(work/'results.json',root/'review/native_validation.json')
if __name__=='__main__':
    import sys
    if 'bpy' in sys.modules:check()
    else:run()
