"""Decode every picture. Check PTS, AAC, dimensions, panel time alignment and representative proof frames."""
from pathlib import Path
import subprocess as sp, json, hashlib, re,sys
from PIL import Image,ImageStat,ImageChops
ff=['.tools/ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-filter_threads','2']
orig='bad_apple_original.mp4'
def frames(file,w,h,expected,offset):
    info=sp.run(['.tools/ffmpeg','-hide_banner','-i',file],stderr=sp.PIPE).stderr.decode()
    assert re.search(r'Video:.*'+str(w)+'x'+str(h)+'.*60 fps',info),info[:800]
    raw=sp.check_output(ff+['-copyts','-i',file,'-map','0:v','-threads','2','-vf','scale=128:96:flags=fast_bilinear','-fps_mode','passthrough','-enc_time_base:v','1:60000','-f','framecrc','-']).decode()
    clock=[int(s.split(',')[2]) for s in raw.splitlines() if not s.startswith('#')]
    assert len(clock)==expected,(file,len(clock))
    assert clock==list(range(offset,offset+1000*expected,1000)),(file,clock[:5],clock[-5:])
    print(file,len(clock),'timing OK',flush=True)
    return dict(size=[w,h],frames=expected,hz=60,pts_first=offset,pts_step=1000,pts_last=clock[-1],clock=60000,sha256=hashlib.sha256(Path(file).read_bytes()).hexdigest())
def audio(f):
    a=sp.check_output(ff+['-i',f,'-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','-'])
    return a.decode().strip()
def decode(file,ids,w,h):
    # Pair up expressions to avoid a >100-node left-deep filter tree.
    terms=[f'eq(n,{i-1})' for i in ids]
    while len(terms)>1:
        terms=['('+'+'.join(terms[j:j+2])+')' for j in range(0,len(terms),2)]
    filt="select='"+terms[0]+f"',scale={w}:{h}:flags=area"
    data=sp.check_output(ff+['-i',file,'-vf',filt,'-threads','1','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-'])
    step=w*h
    assert len(data)==step*len(ids)
    return [Image.frombytes('L',(w,h),data[k:k+step]) for k in range(0,len(data),step)]
def mae(a,b):return round(ImageStat.Stat(ImageChops.difference(a,b)).mean[0],4)
def source(name):
    return Image.open(name).convert('L').resize((156,117),Image.Resampling.BOX)
def main():
    movies=['output/Bad_Apple_3D_v8.mp4','output/Compare_v8_ZH.mp4','output/3D_Verification_v8_ZH.mp4']
    marks=json.loads(Path('notes/proof.json').read_text())
    length=sum(i['last']+1-i['first'] for i in marks)
    checks={}
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as pool:
        futures={file:pool.submit(frames,file,*spec) for file,spec in zip(movies,[(1440,1080,13146,1980),(1080,1350,13146,1980),(1440,672,length,0)])}
        for file,future in futures.items():checks[file]=future.result()
    checks['film_source']='project/Bad_Apple_Master.blend → renders/master'
    checks['aac']=audio(orig)
    assert all(audio(x)==checks['aac'] for x in movies[:2])
    ticks=[2,201,419,420,421,587,610,708,714,732,733,889,979,1008,1009,1016,1062,1063,1120,1121,1711,1761,1867,1931,2180,5919,6062,6244,6420,6534,6558,6648,6649,6703,6704,6705,6707,6729,6792,6886,6973,6994,7009,7047,7186,7187,8000,11100,12344,13146]
    ticks=sorted(set(ticks+[7489,7503,7511,7521,7535,7543,7547,7555,9891,9901,9929,9945,9961,9977,9989,10011,10030,10043,10049,10055,10059,10060,10061,10062,10066,10078,10109,10615,10633,10639,10658,10663,10681,10700,10713,10717,10722,10759,11431,11453,11479,11509,11527,11567,11599,11619,1064,1287,1313,1444,1600,2181,2376,2633,2644,2650,2755,2887,2947,2949,2951,3090,3376,3432,3480,3481,3590,3650,3939,4085,4455,4660,4766,5196,5490,5660,7421,7458,7527,7546,8028,8829,8901,9012,9088,9564,9999,10199,10488,10597,11239,11300,11438,11933,12405,12886]+[k for m in marks for k in (m['first'],m['last'])]))
    ticks=sorted(set(ticks+[9897,9941,9974,10041,11665,11761,11762,11763,11768,11827,12547,12561,12568,12571,12572,12575,12579,12590,12598,12601,12609,12620,12634,12658,12721,12787]))
    ids=sorted(set((n+1)//2 for n in ticks))
    print("checking",len(ticks),"timestamps",flush=True)
    with ThreadPoolExecutor(4) as pool:
        a=pool.submit(decode,orig,ids,252,189)
        b=pool.submit(decode,movies[1],ticks,540,675)
        c=pool.submit(decode,movies[0],ticks,156,117)
        pre={s['offset']+k-s['first']+1:k for s in marks for k in [s['first'],(s['first']+s['last'])//2,s['last']]}
        lab=pool.submit(decode,movies[2],sorted(pre),360,168)
        refs=dict(zip(ids,a.result()))
        panels=b.result()
        film=c.result()
    checks['sample_mae']={}
    checks['region_order']=['top v8','bottom left reference','bottom right studio','feature']
    for d,im,print_ in zip(ticks,panels,film):
        src=Image.open('renders/master/%05d.png'%d).convert('L')
        stills=[src.resize((512,384),Image.Resampling.BOX),refs[(d+1)//2],Image.open('.cache/studio/frames/%05d.png'%d).convert('L',(.2126,.7152,.0722,0)).resize((252,189),Image.Resampling.LANCZOS)]
        err=[mae(pic,im.crop(box)) for box,pic in zip([(14,43,526,427),(14,466,266,655),(274,466,526,655)],stills)]+[mae(src.resize((156,117),Image.Resampling.BOX),print_)]
        checks['sample_mae'][d]=err
    del panels
    info=sp.run(['.tools/ffmpeg','-hide_banner','-i',movies[2]],stderr=sp.PIPE).stderr.decode()
    chapters=[int(x) for x in re.findall(r'Chapter #0:(\d+):',info)]
    assert len(chapters)==len(marks),chapters
    checks['chapters']=len(chapters)
    ids={s['offset']+k-s['first']+1:k for s in marks for k in [s['first'],(s['first']+s['last'])//2,s['last']]}
    labs=lab.result()
    checks['proof_mae']={}
    for k,image in zip(ids.values(),labs):
        errors=[]
        for x,folder in [(0,'renders/master'),(180,'.cache/studio/orbit')]:
            p=Image.open(f'{folder}/{k:05d}.png').convert('L').resize((180,135),Image.Resampling.BOX)
            errors.append(mae(p,image.crop((x,15,x+180,150))))
        checks['proof_mae'][k]=max(errors)
    Path('review/movies.json').write_text(json.dumps(checks,indent=2))
    peak=[max(values) for values in zip(*checks['sample_mae'].values())]
    print('matched',len(ticks),'main/compare and',len(ids),'proof frames, worst MAE',peak,max(checks['proof_mae'].values()))
    assert max(peak)<4 and max(checks['proof_mae'].values())<4
if __name__=='__main__':main()
