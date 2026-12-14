"""Apply the final costume and contact keys to a previously built 30 Hz scene library.
Normal fresh builds call fit_pass.apply and contact_pass.apply automatically. Only needed to
upgrade local pre-fit working drafts. Existing files are backed up in
.cache/before_contacts before a verified save is put into place.
"""
from pathlib import Path
import os,sys,json
sys.path.insert(0,os.path.abspath('src'))
import bpy
from fit_pass import apply
from contact_pass import apply as contacts
root=Path('project').resolve()
tmp=Path('.cache/after_contacts').resolve();tmp.mkdir(parents=True,exist_ok=True)
bak=Path('.cache/before_contacts').resolve();bak.mkdir(parents=True,exist_ok=True)
jobs=sum([json.loads((root/(name+'.json')).read_text())
          for name in ('autumn','finale')],[])
plan=solved=None
for row in jobs:
    src=root/row['file']
    dst=tmp/src.name
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False)
    sc=bpy.context.scene
    if sc.get('closing_fit') and sc.get('closing_contacts'):continue
    if not (bak/src.name).exists():os.link(src,bak/src.name)
    assert (sc.frame_start,sc.frame_end)==(row['start'],row['end'])
    assert len(sc.objects)==row['objects']
    prior={o.name:(len(o.data.vertices),tuple(k.name for k in o.data.shape_keys.key_blocks))
             for o in sc.objects if o.type=='MESH' and o.data.shape_keys}
    if not sc.get('closing_fit'):plan=apply(sc,plan)
    solved=contacts(sc,solved)
    assert sc.get('closing_contacts')
    for name,(nv,keys) in prior.items():
        mesh=sc.objects[name].data
        now=tuple(k.name for k in mesh.shape_keys.key_blocks)
        assert len(mesh.vertices)==nv and now[:len(keys)]==keys,name
    assert sc.objects['Fold'].get('hem_fold_v6')==1
    for name,tracks in (plan or {}).items():
        keys=sc.objects[name].data.shape_keys.key_blocks
        assert all('Clearance • %04d'%f in keys for f,_ in tracks)
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False,copy=True)
    assert dst.stat().st_size>src.stat().st_size*.86
    os.replace(dst,src)
    print('Patched',src.name,len(prior),'original keyed meshes retained',flush=True)
