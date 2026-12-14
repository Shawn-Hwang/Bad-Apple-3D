"""Compose independent orbital studies as soon as each HD passage is ready."""
import ast,concurrent.futures as cf,subprocess,sys,time
from pathlib import Path
segments=next(ast.literal_eval(s.value) for s in ast.parse(Path('src/proof.py').read_text()).body if isinstance(s,ast.Assign) and getattr(s.targets[0],'id','')=='segments')
def task(i):
    dest=Path(f'.cache/proof-{i:02d}.mp4')
    if dest.is_file() and '--skip' in sys.argv:return
    with open(f'.cache/log/orbit-{i}.log','w') as file:
        subprocess.run(['./proof.sh','--group',str(i)],stdout=file,stderr=subprocess.STDOUT,check=True)
    print('Complete',i,flush=True)
queue=list(range(len(segments)))
with cf.ThreadPoolExecutor(max_workers=2) as ex:
    todo=[]
    while queue:
        before=len(queue)
        for i in list(queue):
            a,b=segments[i][2:4]
            if all(Path(f'.cache/hd/{d:05d}.png').is_file() for d in range(round(a*60)+1,round(b*60)+2)):
                todo.append(ex.submit(task,i));queue.remove(i)
        if queue and len(queue)==before:
            if '--wait' not in sys.argv:raise ValueError(f'Please render the master film first. Missing segments {queue}')
            time.sleep(5)
    for f in todo:f.result()
p=Path('.cache/studies.txt')
p.write_text(''.join(f"file 'proof-{i:02d}.mp4'\n" for i in range(len(segments))))
subprocess.run(['.tools/ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(p),'-c','copy','-movflags','+faststart','output/3D_Verification.mp4'],check=True)
