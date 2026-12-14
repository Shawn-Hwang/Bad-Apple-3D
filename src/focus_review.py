"""Query original animation channels, evaluated exposure controls and the actual post schedule."""
import json,bpy,os,sys
from pathlib import Path
sys.path[:0]=[os.path.abspath('src'),os.path.abspath('.tools/lib')]
import exposure
from itertools import groupby
from collections import Counter
def spans(frames):
 return [(s[0],s[-1]) for _,g in groupby(enumerate(frames),lambda t:t[1]-t[0])for s in [[v for _,v in g]]]
dest=Path(sys.argv[sys.argv.index('--')+1])
movie=bpy.context.scene
shutters=json.loads(Path('project/shutter.json').read_text())
report=[]
for cut in sorted([s for s in movie.sequence_editor.strips if s.type=='SCENE'],key=lambda k:k.frame_final_start):
 s=cut.scene
 c=next(o for o in s.objects if 'split' in o.keys() and 'blur' in o.keys())
 blur=next((f for f in c.animation_data.action.fcurves if f.data_path=='["blur"]'),None) if c.animation_data and c.animation_data.action else None
 l=[];e=[];steps=Counter()
 for d in range(cut.frame_final_start,cut.frame_final_end):
    f=(d+1)/2
    v=blur.evaluate(d) if blur else c["blur"]
    l.append((d,round(v,5)))
    e.append((d,round(exposure.defocus(f,v),5)))
    if 'exposure_table' in s.keys():
        shutter=max([v for a,b,v in shutters[s['exposure_table']] if a<=(d-1)/60<=b]+[0.])
        n=exposure.trace(f,shutter,exposure.engine(f))
        steps[len(n)-1]+=1
 report.append(dict(name=cut.name,first=cut.frame_final_start,last=cut.frame_final_end-1,old=max(v for _,v in l),final=max(v for _,v in e),
       full=[d for d,v in e if v>1.1],samples=dict(steps)))
print('Defocus >1.1px (512px gate)',spans([d for el in report for d in el['full']]),flush=True)
print('Exposures',sum((Counter(el['samples']) for el in report),Counter()),flush=True)
dest.write_text(json.dumps(report,indent=2))
