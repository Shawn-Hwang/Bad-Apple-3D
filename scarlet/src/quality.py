"""Reference measurements only. Compare encoded results, never feed the source into a shot."""
from pathlib import Path
import subprocess, sys, hashlib,json,struct, itertools
sys.path.insert(0,'.tools/lib')
import numpy as np
from PIL import Image, ImageDraw
source='bad_apple_original.mp4';film='output/Bad_Apple_3D.mp4'
ff=['.tools/ffmpeg','-v','error','-threads','3','-filter_threads','2']
def mp4(file):
    p=Path(file).read_bytes();i=p.index(b'mvhd')
    timescale,ticks=struct.unpack_from('>II',p,i+16)
    aac=subprocess.check_output(ff+['-i',file,'-map','0:a','-c','copy','-f','adts','-'])
    crc=subprocess.check_output(ff+['-i',file,'-map','0:v','-c','copy','-f','framecrc','-']).decode().splitlines()
    pts=sorted(int(line.split(',')[2]) for line in crc if not line.startswith('#'))
    stats=dict(bytes=len(p),sha256=hashlib.sha256(p).hexdigest(),duration=ticks/timescale,source_timebase=next(q.split()[-1] for q in crc if q.startswith('#tb')),video_frames=len(pts),first_video_pts=pts[0],last_video_pts=pts[-1],audio_adts_sha256=hashlib.sha256(aac).hexdigest())
    return stats,np.array(pts)
def decode(file,w=128,h=96):
    pixels=subprocess.check_output(ff+['-i',file,'-map','0:v','-vf',f'scale={w}:{h}:flags=area','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-'])
    return np.frombuffer(pixels,'u1').reshape((-1,h,w))
def sheet(a,b,indices,name,cols=4):
    w,h=a.shape[2],a.shape[1]
    out=Image.new('RGB',(cols*(w*2+9),((len(indices)+cols-1)//cols)*(h+20)),'#272c33')
    dr=ImageDraw.Draw(out)
    for n,i in enumerate(indices):
        x=n%cols*(w*2+9);y=n//cols*(h+20)
        for j,p in enumerate([a,b]):out.paste(Image.fromarray(p[i]),(x+j*(w+2),y))
        dr.text((x+5,y+h+2),f'F{i+1:04d}  {i/30:.2f}s      REF    /    3D',fill='#8ddde4')
    out.save('review/'+name+'.jpg',quality=94)
def run():
    files={}
    files['reference'],p1=mp4(source);files['reconstruction'],p2=mp4(film)
    files['max_presentation_drift_ms']=float(np.max(abs(p1/16-p2[::2]/60)))
    assert np.all(np.diff(p2)==1000) and p2[0]==1980 and len(p2)==13146
    assert files['max_presentation_drift_ms']<1.01
    assert files['reference']['duration']==files['reconstruction']['duration']
    print(json.dumps(files,indent=2))
    a=decode(source);hd=decode(film)
    files['time_base_verified']='60 frames/s, constant 1000 ticks at 1/60000'
    assert hd.shape==(13146,96,128)
    b=hd[::2]
    files['intermediate_frames_changed_128x96']=int(np.count_nonzero(np.any(hd[1::2]!=b,axis=(1,2))))
    assert a.shape==b.shape==(6573,96,128)
    assert files['reference']['audio_adts_sha256']==files['reconstruction']['audio_adts_sha256']
    errors=np.mean(np.abs(a.astype('i2')-b),axis=(1,2))/255
    delta=np.mean(np.abs(np.diff(b.astype('i2'),axis=0)),axis=(1,2))/255
    occupancy=b.mean((1,2))/255
    files['mean_absolute_luma_error_128x96']=round(float(errors.mean()),5)
    files['shots']=[]
    for section in ('overture','scarlet','lunar','autumn','finale'):
        for d in json.loads(Path('project/'+section+'.json').read_text()):
            first,last=d['start']-1,d['end'];e=errors[first:last];peak=int(e.argmax())+first
            d['mean_error']=round(float(e.mean()),4);d['max_error']=round(float(e.max()),4);d['worst_frame']=peak+1
            files['shots'].append(d)
    print('Worst sections',[(x['title'],x['mean_error'],x['worst_frame']) for x in sorted(files['shots'],key=lambda d:-d['mean_error'])[:14]])
    blank=np.where((occupancy<.0004)|(occupancy>.9996))[0]
    files['blank_runs']=[(int(k[0])+1,int(k[-1])+1) for k in np.split(blank,np.where(np.diff(blank)!=1)[0]+1) if len(k)>0]
    print('Blank runs',files['blank_runs'])
    files['largest_jumps']=[(int(j)+2,round(float(delta[j]),4)) for j in np.argsort(-delta)[:30]]
    print('Largest jumps',files['largest_jumps'])
    print('Luma MAE',files['mean_absolute_luma_error_128x96'])
    Path('review/metrics.json').write_text(json.dumps(files,ensure_ascii=False,indent=2))
    for i in range(0,220,40):sheet(a,b,[j*30 for j in range(i,min(220,i+40))],f'paired_{i}')
    sheet(a,b,[d['worst_frame']-1 for d in files['shots']],'worst')
    sheet(a,b,[int(j) for j in np.argsort(-delta)[:20] for j in (j,j+1)],'jumps')
if __name__=='__main__':run()
