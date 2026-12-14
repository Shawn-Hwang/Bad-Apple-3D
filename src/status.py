"""Project state, measured from files on disk. Run from the v8 root."""
from pathlib import Path
from itertools import groupby
import json
def gaps(ids):
 return [[g[0],g[-1]]for _,z in groupby(enumerate(ids),lambda i:i[1]-i[0])for g in [[x[1]for x in z]]]
def status():
 scenes=json.loads(Path('notes/edit.json').read_text())
 reels=json.loads(Path('notes/proof.json').read_text())
 data={}
 for grp in ['apple','flights','scarlet','middle','closing','reprise']:
    group=[x for x in scenes if x['folder'].split('/')[0]==grp]
    needed={'hd':[d for s in group for d in range(2*s['first']-1,2*s['last']+1)],'lab':[d for s in reels if s['source']==grp for d in range(s['first'],s['last']+1)]}
    for kind,wanted in needed.items():
        if not wanted:continue
        folder=Path('renders/master')
        missing=[d for d in wanted if not (folder/f'{d:05}.png').exists() or (folder/f'{d:05}.png').stat().st_size<500]
        data[grp+'/'+kind]={'total':len(wanted),'done':len(wanted)-len(missing),'missing':gaps(missing)}
 for kind,wanted in [('frames',range(1,13147)),('orbit',[d for s in reels for d in range(s['first'],s['last']+1)])]:
    missing=[d for d in wanted if not (Path('.cache/studio',kind)/f'{d:05}.png').is_file()]
    data['studio/'+kind]={'total':len(wanted),'done':len(wanted)-len(missing),'missing':gaps(missing)}
 return data
if __name__=='__main__':
 data=status()
 for k,v in data.items():print(f"{k:13s} {v['done']:5d}/{v['total']:5d}    {str(v['missing'])[:85]}")
 for kind in ('hd','frames','orbit'):
    print(kind,*[sum(v[attr] for k,v in data.items() if k.endswith(kind)) for attr in ('done','total')])
 Path('notes/state.json').write_text(json.dumps(data,indent=2))
