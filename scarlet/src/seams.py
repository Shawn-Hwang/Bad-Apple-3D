"""Compare the four continuations by independently extending each take.
Use the rendered volumes, including the black/white split, without shutter
or temporal blending. The only inputs are the editable Blender files."""
from pathlib import Path
import sys,json,os
sys.path.insert(0,os.path.abspath('src'))
from render import load_shot,shots,np
takes=shots(['overture','scarlet','lunar','autumn','finale'])
windows={1091:(1088,1092),1741:(1740,1741),2356:(2352,2357),4201:(4195,4217)}
report={}
for f,(a,b) in windows.items():
    at=next(j for j,t in enumerate(takes) if t['start']==f)
    pictures=[]
    for j in [at-1,at]:
        m=load_shot(takes[j],2)
        pictures.append(np.stack([np.array(m.frame(x/2),dtype=np.int16) for x in range(2*a,2*b+1)]))
    data=[]
    for j,z in enumerate(np.abs(pictures[0]-pictures[1])):
        data.append(dict(frame=a+j/2,changed_pixels=int(np.count_nonzero(z)),max_8bit=int(z.max()),mean_8bit=round(float(z.mean()),6)))
    report[f]=data
    print(f,'max frame mean difference',max(t['mean_8bit'] for t in data),flush=True)
Path('review/seams_validation.json').write_text(json.dumps(report,indent=2)+'\n')
