"""Cross the file boundaries with the time range extended on both sides."""
import sys,os,hashlib,json
from pathlib import Path
sys.path.insert(0,os.path.abspath('src'))
from render import load_shot,shots
import ast
sets=next(ast.literal_eval(s.value) for s in ast.parse(Path('src/master.py').read_text()).body
            if isinstance(s,ast.Assign) and getattr(s.targets[0],'id','')=='GROUPS')
groups=[]
for g in sets:
    for a,b in zip(g,g[1:]):
        groups.append(('F%04d'%b,[a,b],[b+dt for dt in (-5,-2,-1,-.5,0,.5,1,4)]))
assert len(groups)==35
takes=shots(['overture','scarlet','lunar','autumn','finale'])
report={}
for label,ids,frames in groups:
    by_frame={}
    for start in ids:
        d=next(x for x in takes if x['start']==start)
        model=load_shot(d,2)
        for f in frames:
            im=model.frame(f)
            digest=hashlib.sha256(im.tobytes()).hexdigest()
            by_frame.setdefault(f,{})[d['file']]=digest
    report[label]=dict(shots=ids,no_shutter=True,pixel_hashes=by_frame,identical=all(len(set(record.values()))==1 for record in by_frame.values()))
    print(label,report[label]['identical'])
Path('review/handles_validation.json').write_text(json.dumps(report,indent=2)+'\n')
assert all(q['identical'] for q in report.values())
