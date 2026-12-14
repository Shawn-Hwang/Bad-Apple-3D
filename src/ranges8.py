"""Compare stored masters. Run in the production workspace, with v7 next to v8."""
from pathlib import Path
from itertools import groupby
from PIL import Image
import json,hashlib
def ranges(L):
    return [[s[0],s[-1]] for _,g in groupby(enumerate(L),lambda i:i[0]-i[1]) for s in [[j for _,j in g]]]
spans=[[9897,10041],[11661,11831],[12533,12793]]
active={n for a,b in spans for n in range(a,b+1)}
left=Path('../v7/renders/master');right=Path('renders/master')
deltas=[]
outside=0
prior=hashlib.sha256()
for n in range(1,13147):
    p=f'{n:05}.png'
    a=left/p;b=right/p
    assert not b.is_symlink() and not b.samefile(a)
    if a.read_bytes()!=b.read_bytes() and Image.open(a).tobytes()!=Image.open(b).tobytes():
        deltas.append(n)
        assert n in active,n
    if n not in active:outside+=1;prior.update(b.read_bytes())
report=dict(examined=13146,printed=spans,changed=len(deltas),different_ranges=ranges(deltas),untouched=outside,untouched_sha256=prior.hexdigest())
Path('review/ranges8.json').write_text(json.dumps(report,indent=2))
print(report)
