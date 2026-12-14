"""Paced full-film decode. Isolated frame anomalies, short holds and a sampling sheet per interval.
This is analysis only. FFmpeg reads the final encoded film at media speed, 60 frames per second.
"""
from pathlib import Path
import subprocess as sp, time, statistics,json,sys
from PIL import Image, ImageChops, ImageStat, ImageDraw
from itertools import groupby
from title import timecode,add,sub,bg,gold,pale,teal
def delta(a,b):return round(ImageStat.Stat(ImageChops.difference(a,b)).mean[0],3)
def playback(first,last,**kw):
    ff=['.tools/ffmpeg','-v','error','-nostdin','-xerror','-threads','2','-filter_threads','1']
    if first>1:ff+=['-ss',str((first-1)/60+.0326)]
    ff+=['-re','-i','output/Bad_Apple_3D_v8.mp4','-frames:v',str(last-first+1),'-vf','scale=256:192:flags=area','-an','-threads','1','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-']
    p=sp.Popen(ff,stdout=sp.PIPE)
    start=time.monotonic();spikes=[];motion={};frozen=[]
    prev=prior=None
    with open('.cache/monitor-%05d.bin'%first,'wb') as cache:
        for d in range(first,last+1):
            pix=p.stdout.read(49152)
            if len(pix)!=49152:raise ValueError((first,last,d,len(pix)))
            cache.write(pix)
            fr=Image.frombytes('L',(256,192),pix)
            if prev is not None:
                v=motion[d]=delta(fr,prev)
                if prior is not None and min(v,motion[d-1])>1.35 and delta(fr,prior)<.38*min(v,motion[d-1]):
                    spikes.append(d-1)
                if v<.018 and 4<ImageStat.Stat(fr).mean[0]<251:frozen.append(d)
            prior,prev=prev,fr
            if d%300==0:print('time',d,round(time.monotonic()-start,2),flush=True)
    assert p.wait()==0
    elapsed=round(time.monotonic()-start,2)
    flags=[]
    for d,n in motion.items():
        if n<2.5:continue
        median=statistics.median([motion[k] for k in range(d-4,d+5) if k in motion and k!=d])
        if n>3.2*median+2:flags.append([d,n,median])
    holds=[[q[0],q[-1]] for _,g in groupby(enumerate(frozen),lambda z:z[1]-z[0])for q in [[t[1]for t in g]]if len(q)>7]
    report=dict(first=first,last=last,seconds=elapsed,isolated=spikes,holds=holds,fast=flags,delta=motion)
    Path(f'review/playback_{first:05}.json').write_text(json.dumps(report))
    print('decoded',first,last,elapsed,'s, spikes',spikes,'holds',holds,'changes',len(flags),flush=True)
    return report
def sheets(first,last,report):
    shots=json.loads(Path('notes/cues.json').read_text())
    focus=[(a+b)//2 for a,b,_ in shots]
    focus+=[587,1009,1295,1462,1580,2364,2638,2646,2654,2769,2949,3366,3436,3540,3665,4040,4498,4768,7454,7486,7536,7543,8042,8880,9066,9560,9941,9979,10019,10047,10059,10062,10077,10102,10189,10470,10631,10651,10676,10701,10720,11224,11278,11432,11478,11521,11572,11608,12403]
    ids=sorted(set(i for i in [first,last]+report['isolated']+focus+[m[0] for m in report['fast']]+list(range(first+29,last,60))if first<=i<=last))
    with open('.cache/monitor-%05d.bin'%first,'rb') as fp:
        for base in range(0,len(ids),24):
            group=ids[base:base+24]
            im=Image.new('RGB',(1044,220*((len(group)+3)//4)+4),bg);dr=ImageDraw.Draw(im)
            for i,d in enumerate(group):
                x=5+(i%4)*260;y=4+i//4*220
                fp.seek((d-first)*49152)
                im.paste(Image.frombytes('L',(256,192),fp.read(49152)),(x,y))
                t=(d-1)/60+.033
                add(dr,x+4,y+204,f'F {d:05}',14,teal if d in focus else pale,True)
                add(dr,x+247,y+204,timecode(t),14,gold if d in report['isolated'] else sub,True,'rm')
            im.save('review/Timeline_%05d.jpg'%group[0],quality=94)
if __name__=='__main__':
    a,b=map(int,sys.argv[1:]) if len(sys.argv)>1 else (1,13146)
    sheets(a,b,playback(a,b))
