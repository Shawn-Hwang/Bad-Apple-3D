"""Check delivered H.264 against the camera PNGs across the complete hand closure."""
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
import subprocess,json,sys,hashlib
from validate import ff,mae,audio
def extract(p,t,w,h,n):
    bs=subprocess.check_output(ff+['-ss',str(t),'-i',str(p),'-frames:v',str(n),'-vf',f'scale={w}:{h}:flags=area','-threads','1','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-'])
    assert len(bs)==w*h*n,(len(bs),w*h*n)
    return [Image.frombytes('L',(w,h),bs[j:j+w*h])for j in range(0,len(bs),w*h)]
def check(path):
    a=12545;n=39
    proof='Verification' in path.name
    cmp='Compare' in path.name
    w,h=(360,168) if proof else (540,675) if cmp else (192,144)
    pictures=extract(path,((8945+a-12418) if proof else (a-1+1.98))/60,w,h,n)
    results=[]
    for d,img in enumerate(pictures,a):
        main=Image.open(f'renders/master/{d:05}.png').convert('L')
        match=img.crop((0,15,180,150)) if proof else img.crop((14,43,526,427))if cmp else img
        error=mae(match,main.resize(match.size,Image.Resampling.BOX))
        row=[d,error]
        if proof:
            alt=Image.open(f'.cache/studio/orbit/{d:05}.png').convert('L').resize((180,135),Image.Resampling.BOX)
            row.append(mae(img.crop((180,15,360,150)),alt))
        results.append(row)
    peak=max(max(v[1:])for v in results)
    print(path,peak,flush=True)
    assert peak<4,results
    return dict(first=a,last=a+n-1,errors=results,peak=peak,sha256=hashlib.file_digest(path.open('rb'),'sha256').hexdigest() if hasattr(hashlib,'file_digest') else hashlib.sha256(path.read_bytes()).hexdigest())
key=sys.argv[1]
paths=sorted(p for p in Path('output').glob('*.mp4') if ('Verification' in p.name)==(key=='proof') and '.next' not in p.name)
out={str(p):check(p) for p in paths}
Path('review/check_'+key+'.json').write_text(json.dumps(out,indent=2))
