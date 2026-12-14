"""Low priority parallel native animation render. Input bounds are inclusive authoring frames."""
from pathlib import Path
import argparse, concurrent.futures as cf, json, subprocess, time
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("chapters",nargs="*",default="overture scarlet lunar autumn finale".split())
p.add_argument("--lo",type=int,default=1);p.add_argument("--hi",type=int,default=6573)
p.add_argument("-j",type=int,default=6);p.add_argument("--skip",action="store_true");p.add_argument("--master")
p.add_argument("--chunk",type=int,default=94)
a=p.parse_args()
jobs=[]
for part in dict.fromkeys(a.chapters):
    for obj in json.loads(Path('project/'+part+'.json').read_text()):
        l,r=max(a.lo,obj['start']),min(a.hi,obj['end'])
        if r<l:continue
        step=(r-l)//((r-l)//a.chunk+1)+1
        for first in range(l,r+1,step):
            last=min(first+step-1,r)
            weight=(last-first+1)*(3 if obj["start"] in (3594,3753,2773,6285,4629,5985,4201) else 1)
            jobs.append((weight,part,first,last))
def task(job):
    _,part,lo,hi=job
    log=Path(f'.cache/log/{lo:04}-{hi:04}.log')
    cmd=['./render.sh',part,'--start',str((lo-1)/30),'--end',str(hi/30),'--aa','2','--width','1440','--half','--motion','--out','.cache/hd']
    if a.skip:cmd+=['--skip']
    if a.master:cmd+=['--master',a.master]
    with log.open('w') as out:
        status=subprocess.run(cmd,stdout=out,stderr=subprocess.STDOUT)
    if status.returncode:raise RuntimeError(log.read_text()[-1400:])
    for i in range(lo*2-1,hi*2+1):
        assert Path(f'.cache/hd/{i:05}.png').stat().st_size>500,i
    return part,lo,hi
start=time.time()
with cf.ThreadPoolExecutor(max_workers=a.j) as ex:
    for n,r in enumerate(cf.as_completed([ex.submit(task,t) for t in sorted(jobs,reverse=True)]),1):
        print(n,len(jobs),*r.result(),round(time.time()-start,1),flush=True)
