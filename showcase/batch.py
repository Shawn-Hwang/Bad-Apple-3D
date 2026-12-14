"""High definition turntable and colour views from the editable shot files.
The optional --skip switch resumes an interrupted run.
"""
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
import subprocess,time,sys,argparse
from chapters import frames
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('-j',default=2,type=int,choices=range(1,7))
p.add_argument('--skip',action='store_true')
p.add_argument('--start',type=int,default=1)
p.add_argument('--end',type=int,default=13146)
opts=p.parse_args()
root=Path('.cache/studio')
root.mkdir(parents=True,exist_ok=True)
if not Path('.cache/depth.so').exists():subprocess.run(['./compile.sh'],check=True)
subprocess.run(['./showcase/compile.sh'],check=True)
def generate(x):
    a,b=x
    log=root/('render_%05d-%05d.log'%(a,b))
    cmd=['./showcase/run.sh','--start',str(a),'--end',str(b)]
    if opts.skip:cmd.append('--skip')
    t=time.monotonic()
    print('Opening',a,b,flush=True)
    with log.open('w') as f:
        status=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
    if status.returncode:raise RuntimeError(log.read_text()[-1100:])
    for d in range(a,b+1):
        for k in ('frames','orbit') if d in frames else ('frames',):
            dest=root/k/f'{d:05d}.png'
            assert dest.stat().st_size>500,dest
    print('Printed',a,b,'in',round(time.monotonic()-t,2),'s',flush=True)
parts=[0,1062,2180,3480,4710,5544,5918,7186,7780,8400,8996,9586,10112,10834,11310,11758,12470,13146]
tasks=[(max(a+1,opts.start),min(b,opts.end)) for a,b in zip(parts,parts[1:]) if a<opts.end and b>=opts.start]
with ThreadPoolExecutor(max_workers=opts.j) as queue:
    for task in as_completed([queue.submit(generate,x) for x in tasks]):task.result()
