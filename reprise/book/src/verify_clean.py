"""Rebuild and render independently of any footage, prepared scene or frame."""
import hashlib, tempfile,json,subprocess,shutil,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    (root/'.cache').mkdir(exist_ok=True)
    test=Path(tempfile.mkdtemp(prefix='rebuild-',dir=root/'.cache'))
    print('Independent build:',test,flush=True)
    (test/'.tools').symlink_to(root/'.tools',target_is_directory=True)
    # Only runtime code, audio and presentation clock. No reference, no Blender assets.
    for p in [*root.glob('*.sh'),*root.glob('src/*.py'),*root.glob('src/*.c'),root/'media/music.m4a',root/'media/presentation.json']:
        to=test/p.relative_to(root)
        to.parent.mkdir(exist_ok=True)
        shutil.copy2(p,to)
    stages=['build','master','film','encode'] if '--full' in sys.argv else ['compile','build']
    for script in stages:
        print('Independent stage',script,flush=True)
        subprocess.run(['./'+script+'.sh'],cwd=test,check=True)
    if '--full' not in sys.argv:
        print('Rendering 80 independent sample poses without reference or prepared files',flush=True)
        shots='overture scarlet lunar autumn finale'.split()
        numbers=samples(test)
        subprocess.run(['./render.sh',*shots,'--half','--width','1440','--motion','--times',*[str((i-1)/60) for i in numbers],'--out','.cache/hd'],cwd=test,check=True)
    compare(test)
def samples(root):
    numbers=[]
    for name in 'overture scarlet lunar autumn finale'.split():
        for t in json.loads((root/f'project/{name}.json').read_text()):
            i=(t['start']+t['end'])//2
            numbers.extend([2*i-1,2*i])
    return numbers
def compare(test):
    differences=[]
    full=(test/'output/Bad_Apple_3D.mp4').exists()
    files=[f'{i:05d}.png' for i in (range(1,13147) if full else samples(test))]
    for name in files:
        if digest(test/'.cache/hd'/name)!=digest(root/'.cache/hd'/name):
            differences.append(name)
    files2=sorted(p.name for p in (root/'project').glob('*.json'))
    changed=[n for n in files2 if digest(root/'project'/n)!=digest(test/'project'/n)]
    info=dict(rebuild_inputs=['src','*.sh','media/music.m4a','media/presentation.json','local toolchain'],reference_video_present=(test/'bad_apple_original.mp4').exists(),chapter_metadata=files2,metadata_differences=changed,number_of_shots=len(list((test/'project').glob('[0-9]*.blend'))),master_built=(test/'project/Bad_Apple_Master.blend').is_file(),frames_tested=len(files),png_sha256_identical=len(files)-len(differences),png_differences=differences)
    output='output/Bad_Apple_3D.mp4'
    if (test/output).exists() and (root/output).exists():
        info.update(rebuilt_mp4_sha256=digest(test/output),mp4_identical=digest(test/output)==digest(root/output))
    print(json.dumps(info,indent=2))
    (root/'review/clean_build.json').write_text(json.dumps(info,indent=2)+'\n')
    assert not differences and not changed and info['number_of_shots']==40 and (not full or info['master_built'])
if __name__=='__main__':
    if len(sys.argv)==2 and sys.argv[1]!='--full':compare(Path(sys.argv[1]))
    else:main()
