"""Render a sample per embedded shot and compare with the independent render."""
from pathlib import Path
import subprocess,json
import sys
if sys.version_info[:2]==(3,11):sys.path.insert(0,'.tools/lib')
from PIL import Image,ImageChops,ImageStat
sections=['overture','scarlet','lunar','autumn','finale']
takes=sum([json.loads(Path('project/'+n+'.json').read_text()) for n in sections],[])
path=Path('.cache/embedded')
frames=[(d['start']+d['end'])//2 for d in takes]+[271,1141,1847,2731,3274,3325,4207,5476,6284,6398,790,801,802,820,847,855,856,861,1090,1091,1230,1231,1883,1884,1898,1916,1917,3593,3594,3752,3753,3825,3826,4831,4832,5417,5418,6285,6465,6466]
frames=sorted(set(frames+[f for d in takes[1:] for f in (d['start']-1,d['start'])]+[88,146,209,359,508,511,529,813,1027,1134,1162,1931,1956,1982,2009,3607,3637,3672,3826,3851,3852,4401,4411,4592,4620,4625,4633,4644,4986,5221,5265,5963,5975,5999,6104,6151,6215,6241,6279,6283,6287,6295,6303,6469,6484,6502,1322,1328,1364,1474,1506,1514,1843,1851,2136,2143,2175,2214,2938,2966,6408,6419]))
frames=sorted(set([2*f-1 for f in frames]+[2*f for f in frames]))
def rerender(subset):
    times=[str((i-1)/60) for i in subset]
    subprocess.run(['./render.sh',*sections,'--master','project/Bad_Apple_Master.blend','--times',*times,'--motion','--half','--width','1440','--aa','2','--out',str(path)],check=True)
if "--compare-only" not in sys.argv:
    import concurrent.futures
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        list(ex.map(rerender,[frames[i::4] for i in range(4)]))
results={}
for f in frames:
    name=f'{f:05d}.png'
    delta=ImageChops.difference(Image.open(path/name),Image.open(Path('.cache/hd')/name))
    results[name]={'max':delta.getextrema()[1],'mean':ImageStat.Stat(delta).mean[0]}
print('Maximum sample mean',max(v['mean'] for v in results.values()))
Path('review/master_validation.json').write_text(json.dumps(results,indent=2))

assert len(results)==len(frames) and all(v['max']==0 for v in results.values())
