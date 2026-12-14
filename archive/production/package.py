"""Ship the editable master and its local sources with the five reviewed encodes.
Run from the root of v8. A base installation of Blender can open the master alone.
"""
from pathlib import Path
import hashlib,zipfile,json
here=Path.cwd()
root=here.parent
out=here/'output'
assert here.name=='v8'
assets=['Bad_Apple_3D_v8.mp4','Compare_v8_ZH.mp4','3D_Verification_v8_ZH.mp4','Compare_v8_EN.mp4','3D_Verification_v8_EN.mp4','Review.html','Poster.png']
master='project/Bad_Apple_Master.blend'
selected=set()
def digest(file):
    h=hashlib.sha256()
    for block in iter(lambda:file.read(4*1024*1024),b''):h.update(block)
    return h.hexdigest()
def sha(p):
    with p.open('rb') as src:return digest(src)
def names(paths,base):
    return ''.join(f'{sha(p)}  {p.relative_to(base).as_posix()}\n' for p in paths)
def collect(folder,patterns):
    for pattern in patterns.split():
        for file in (here/folder).glob(pattern):
            if file.is_file() and not file.is_symlink() and '__pycache__' not in file.parts:
                selected.add(file)
def ship():
    common='*.sh README.md src/*.py src/*.c project/*.json project/*.blend media/*'
    collect('showcase','*.py *.c *.sh')
    collect('.',common+' src/*.html TODO.md notes/* review/*.txt review/*.csv review/*.jpg review/Native_*.png review/Detail_*.png review/Contact_*.png review/*.json review/*.md')
    for old in ['install_renderer','assemble','pixel_check','recheck','panels','check_geometry']:
        selected.discard(here/'src'/(old+'.py'))
    selected.discard(here/'project/v7_fingerprint.json')
    for report in ('audit_05081.json','audit_07187.json'):
        selected.discard(here/'review'/report)
    for file in assets:selected.add(out/file)
    for folder in ('apple','flights','scarlet','middle','closing','reprise/reimu','reprise/book','reprise/ember','reprise/moon','reprise/trio'):
        collect(folder,common)
        # Old automation for publishing a prior release is not part of these shots.
        for script in ('package','verify_master','verify_movies','verify_native','compare','verify_clean','master','realtime'):
            selected.discard(here/folder/'src'/(script+'.py'))
    for file in ['bridge.sh','src/bridge.py','encode.sh','src/review.py']:
        selected.discard(here/'apple'/file)
    collect('flights','originals/*.blend originals/*.json review/flight_contacts.csv')
    collect('apple','review/contacts.csv review/scenes.json')
    collect('scarlet','review/*.txt review/Turn.jpg review/qProof*.jpg review/Wrist.jpg review/Fingers.jpg review/Pendants.jpg')
    for folder in ('middle','closing'):
        collect(folder,'review/*.txt review/*.json review/*.csv review/*.md review/*.jpg')
    paths=sorted(selected)
    cuts=json.loads((here/'notes/edit.json').read_text())
    assert len(cuts)==42
    for cut in cuts:
        folder=here/cut['folder']/'project'
        table=folder/(cut['chapter']+'.json')
        assert table in selected,table
        entry=next(d for d in json.loads(table.read_text()) if d['start']==cut['first'])
        assert folder/entry['file'] in selected,entry
    assert sum(p.suffix=='.mp4' for p in paths)==5
    for file in ('README.md','TODO.md',master,'review/master.json','review/movies.json','review/focus.json','review/ranges8.json','review/languages_compare.json','review/languages_proof.json','review/geometry.json','review/cues.json','review/angles.json','review/playback_00001.json','review/audit_00001.json'):
        assert here/file in selected,file
    result=json.loads((here/'review/movies.json').read_text())
    assert all(result['output/'+f]['sha256']==sha(out/f) for f in assets[:3])
    assert all((here/'review'/('Detail_'+f+'.png')) in selected for f in ['01_gourd','02_bead','03_hands','04_seal'])
    assert len(list((here/'review').glob('Studio_*.jpg')))==4
    for file in paths:assert file.stat().st_size>0 or file.suffix=='.py',file
    print('archive entries',len(paths),'bytes',sum(p.stat().st_size for p in paths),flush=True)
    path=out/'Bad_Apple_v8_Project.zip'
    temp=path.with_suffix('.partial')
    with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as archive:
        archive.writestr('SHA256SUMS',names(paths,root))
        for p in paths:
            archive.write(p,p.relative_to(root).as_posix(),compress_type=zipfile.ZIP_STORED if p.suffix in {'.blend','.mp4','.jpg','.m4a','.png'} else zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(temp) as archive:
        assert archive.testzip() is None
        assert len(archive.namelist())==len(paths)+1
        with archive.open('v8/'+master) as saved:assert digest(saved)==sha(here/master)
        for f in assets:
            with archive.open('v8/output/'+f) as saved:assert digest(saved)==sha(out/f)
    temp.replace(path)
    (out/'checksums.sha256').write_text(names([out/f for f in assets]+[path],out))
    print('readback passed',path.name,path.stat().st_size,flush=True)
if __name__=='__main__':ship()
