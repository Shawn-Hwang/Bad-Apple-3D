"""Inspect all encoded model views for isolated flashes and check the reel audio using decoded samples."""
from pathlib import Path
from PIL import Image, ImageChops, ImageStat
import math,subprocess,json,array
ff=['.tools/ffmpeg','-nostdin','-hide_banner','-v','error','-xerror','-threads','2','-filter_threads','1']
lab='output/3D_Verification_v8_ZH.mp4'
compare='output/Compare_v8_ZH.mp4'
def diff(a,b):return ImageStat.Stat(ImageChops.difference(a,b)).mean[0]
def audio(path):
    sig=array.array("h")
    sig.frombytes(subprocess.check_output(ff+['-i',path,'-map','0:a:0','-ac','1','-ar','44100','-f','s16le','-']))
    return sig
def soundtrack(marks):
    # Exclude the audio handles at each new edit and the fade at the very end.
    a=audio('media/music.m4a')
    b=audio(lab)
    checks=[]
    for i,s in enumerate(marks):
        k=(s['first']-1)*735+round(.033*44100)
        j=s['offset']*735
        end=(s['last']-s['first']+1)*735-(17280 if i==len(marks)-1 else 3400)
        x=a[k+3400:k+end:17];y=b[j+3400:j+end:17]
        assert len(x)==len(y)
        checks.append(round(sum(p*q for p,q in zip(x,y))/math.sqrt(sum(p*p for p in x)*sum(q*q for q in y)),6))
    return checks
def gaps(file,fil,ids,count):
    raw=subprocess.Popen(ff+['-i',file,'-map','0:v:0','-vf',fil+',scale=%d:108:flags=area'%(144*count),'-threads','1','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-'],stdout=subprocess.PIPE)
    views=[dict(isolated=[],low_contrast=[],changes=[]) for _ in range(count)]
    prev=[None]*count;old=prev[:];vs=[0.0]*count
    size=144*count,108
    for i,d in enumerate(ids):
        a=Image.frombytes('L',size,raw.stdout.read(size[0]*size[1]))
        for c,record in enumerate(views):
            im=a.crop((144*c,0,144*(c+1),108))
            low,hi=im.getextrema()
            if hi-low<32:record['low_contrast'].append(d)
            if prev[c] is not None and d==ids[i-1]+1:
                v=round(diff(prev[c],im),4)
                if v>14:record['changes'].append([d,v])
                if old[c] is not None and min(v,vs[c])>1.3 and diff(old[c],im)<.46*min(v,vs[c]):record['isolated'].append(d-1)
                vs[c]=v
            else:vs[c]=0.
            old[c],prev[c]=prev[c],im
    assert not raw.stdout.read(1) and raw.wait()==0
    for v in views:
        print(file,[(k,len(g),g[:8])for k,g in v.items()],flush=True)
    return views
if __name__=='__main__':
    marks=json.loads(Path('notes/proof.json').read_text())
    ids=[d for s in marks for d in range(s['first'],s['last']+1)]
    checks=soundtrack(marks)
    print('audio',min(checks),len(checks),flush=True)
    results=dict(audio_cosine=checks,proof=gaps(lab,'crop=1440:540:0:60',ids,2),compare=gaps(compare,'crop=504:378:548:932',list(range(1,13147)),1))
    Path('review/angles.json').write_text(json.dumps(results,indent=2))
    assert min(checks)>.98
