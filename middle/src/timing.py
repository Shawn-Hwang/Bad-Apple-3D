"""Timing measurements only. The animation and mixdown need no source movie."""
import subprocess,json,sys
from pathlib import Path
table=Path('media/presentation.json')
if '--measure' in sys.argv:
    crc=subprocess.check_output(['.tools/ffmpeg','-v','error','-i','bad_apple_original.mp4','-map','0:v','-c','copy','-f','framecrc','-']).decode().splitlines()
    pts=sorted(int(l.split(',')[2]) for l in crc if l.startswith('0,'))
    assert len(pts)==6573
    residual=[v//16-round((i+1)*100/3) for i,v in enumerate(pts)]
    assert set(residual)=={-1,0}
    tail=len(pts)-2
    while tail>=3 and residual[tail-3]==-1:tail-=3
    exceptions=[i for i,v in enumerate(residual) if v==-1 and not(i>=tail and (i-tail)%3==0)]
    table.write_text(json.dumps({'count':len(pts),'tail':tail,'early_ms':exceptions},indent=2)+'\n')
data=json.loads(table.read_text())
fixes='+'.join(f'eq(N,{n})' for n in data['early_ms'])
t=data['tail']
print(f"settb=1/16000,setpts='16*(round((N+1)*100/3)-gte(N,{t})*eq(mod(N-{t},3),0)-({fixes}))'")
