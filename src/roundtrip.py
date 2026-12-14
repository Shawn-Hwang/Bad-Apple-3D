"""Optional whole-film reprint and direct pixel checks from the portable v8 scene.
Do not rely on a department's local preview for an exposure comparison.
"""
import argparse,subprocess,sys,json,time,os,hashlib
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
import itertools
def progress(*args):
    print(*args,flush=True)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('-j',type=int,default=2)
    p.add_argument('--skip',action='store_true')
    p.add_argument('--verify',action='store_true')
    p.add_argument('--verify-only',action='store_true')
    p.add_argument('--out',type=Path,default=Path('renders/master'))
    p.add_argument('--master',type=Path,default=Path('project/Bad_Apple_Master.blend'))
    args=p.parse_args()
    if (args.verify or args.verify_only) and args.out.resolve()==Path('renders/master').resolve():
        args.out=Path('.cache/reprinted')
    if not 1<=args.j<=6:raise SystemExit('Choose 1 to 6 workers')
    directory=Path('.cache/log');directory.mkdir(exist_ok=True,parents=True)
    if not args.verify_only:
        if not Path('.cache/depth.so').is_file() or Path('src/depth.c').stat().st_mtime>Path('.cache/depth.so').stat().st_mtime:
            subprocess.run(['./compile.sh'],check=True)
        t=time.monotonic()
        # Balance by geometry load and temporal exposure count.
        bounds=[0,520,1062,2180,3480,4710,5544,5918,7186,7600,7980,8400,9586,10458,11310,11758,12474,13146]
        if args.j==1:bounds=[0,13146]
        def worker(a,b):
            log=directory/f'master_{a:05d}-{b:05d}.txt'
            cmd=['./print.sh','--master',str(args.master),'--start',str(a),'--end',str(b),'--out',str(args.out)]
            if args.skip:cmd.append('--skip')
            progress('start',a,b)
            with log.open('w') as fp:
                subprocess.run(cmd,stdout=fp,stderr=subprocess.STDOUT,check=True)
            assert all((args.out/f'{d:05d}.png').stat().st_size>500 for d in range(a,b+1))
            progress('done',a,b,int(time.monotonic()-t),'s')
        with ThreadPoolExecutor(max_workers=args.j) as pool:
            intervals=sorted(zip(bounds,bounds[1:]),key=lambda span: (not (7186<=span[0]<8400 or 9586<=span[0]<11758),span[0]))
            jobs=[pool.submit(worker,a+1,b) for a,b in intervals]
            for future in as_completed(jobs):future.result()
    if args.verify or args.verify_only:
        from PIL import Image,ImageChops,ImageStat
        summary=[];images=0;equal=0;maxerr=0;stale=[]
        def verify(d):
            name=f'{d:05d}.png'
            x=args.out/name
            y=Path('renders/master',name)
            if x.read_bytes()==y.read_bytes():return 0,0
            with Image.open(x) as i,Image.open(y) as j:
                assert i.size==j.size==(1440,1080) and i.mode==j.mode=='L'
                diff=ImageChops.difference(i,j)
                err=ImageStat.Stat(diff).mean[0]
                return err,diff.getextrema()[1]
        with ThreadPoolExecutor(max_workers=args.j) as pool:
            for shot in json.loads(Path('notes/edit.json').read_text()):
                a=2*shot['first']-1;b=2*shot['last']
                samples=list(pool.map(verify,range(a,b+1)))
                count=sum(1 for v,m in samples if m==0)
                err=max(samples)
                images+=len(samples);equal+=count;maxerr=max(maxerr,err[0])
                stale.extend([[a+i,v,m] for i,(v,m) in enumerate(samples) if v>.05])
                summary.append(dict(name=shot['name'],first=a,last=b,exact=count,max_mae=err[0],max_pixel=max(m for v,m in samples)))
                progress(shot['name'],count,len(samples),'peak',round(err[0],7))
        report=dict(images=images,exact=equal,peak=maxerr,shots=summary,flagged=stale)
        Path('review/roundtrip.json').write_text(json.dumps(report,indent=2))
        progress('frames',images,'exact',equal,'peak',maxerr,'flagged',len(stale))
        assert images==13146 and not stale
if __name__=='__main__':main()
