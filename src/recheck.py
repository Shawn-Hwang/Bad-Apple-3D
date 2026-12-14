"""Compare master print tests to the finished shot exposures, including retimed subframes."""
import json,sys
from pathlib import Path
from PIL import Image,ImageStat,ImageChops
path=Path('review/master.json')
q=json.loads(path.read_text())
for fn in sorted(Path('.cache/testmaster').glob('*.png')):
    im=Image.open(Path('.cache/hd')/fn.name).convert('L')
    diff=ImageChops.difference(Image.open(fn).convert('L'),im)
    q['samples'][str(int(fn.stem))]=round(ImageStat.Stat(diff).mean[0],6)
print('master matched',len(q['samples']),'samples, peak MAE',max(q['samples'].values()))
print([(k,v) for k,v in q['samples'].items() if v>.05][:14])
assert len(q['samples'])==q['expected'] and max(q['samples'].values())<0.1
path.write_text(json.dumps(q,indent=2))
