from pathlib import Path
import json,hashlib
from PIL import Image,ImageStat,ImageChops
base=Path('.cache/probe8')
report=json.loads(Path('review/master.json').read_text())
matched={}
for file in sorted(base.glob('*.png')):
    d=int(file.stem)
    actual=Image.open(file)
    reference=Image.open('renders/master/'+file.name)
    report['samples'][str(d)]=round(ImageStat.Stat(ImageChops.difference(actual,reference)).mean[0],7)
    if not report['samples'][str(d)]:matched[str(d)]=hashlib.sha256(actual.tobytes()).hexdigest()
report['expected']=len(report['samples']);report['comparable']=len(report['samples'])
report['hash_diff']=[int(i) for i,v in report['samples'].items()if v]
print('checked',len(report['samples']),'raw max error',max(report['samples'].values()),'different',report['hash_diff'])
Path('project/v8_fingerprint.json').write_text(json.dumps(matched,indent=2))
Path('review/master.json').write_text(json.dumps(report,indent=2))
