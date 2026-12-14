"""Check geometry data, all encoded streams, frame timestamps and review indices."""
from pathlib import Path
import csv,json,subprocess as sp,hashlib,re,wave
from html.parser import HTMLParser
def load_audio(name):
    with wave.open('media/'+name+'.wav','rb') as w:
        assert w.getframerate()==44100 and w.getnchannels()==2 and w.getsampwidth()==2
        return w.readframes(w.getnframes())
all_audio=load_audio('Both')
assert all_audio[:312*735*4]==load_audio('Offer')
assert all_audio[-174*735*4:]==load_audio('Bite')
assert len(all_audio)==642*735*4
results={'movies':{},'pcm_samples':len(all_audio)//4}
for film,n,sz in [('Reimu_v5_2',312,'1440x1080'),('Marisa_v5_2',174,'1440x1080'),('Apple_v5_2',642,'1440x1080'),('Apple_Compare',642,'1920x612'),('Apple_3D',486,'1440x672')]:
    f=Path('output',film+'.mp4')
    pr=sp.run(['.tools/ffmpeg','-hide_banner','-nostats','-xerror','-v','info','-threads','2','-i',str(f),'-filter_threads','1','-map','0:v:0','-map','0:a:0','-threads','1','-fps_mode:v','passthrough','-f','framecrc','-'],check=True,capture_output=True,text=True)
    v=next(row for row in pr.stderr.splitlines() if 'Video: h264' in row)
    assert sz in v and '60 fps' in v and 'Audio: aac' in pr.stderr
    assert '#tb 0: 1/60' in pr.stdout
    pts=[int(line.split(',')[2]) for line in pr.stdout.splitlines() if line.startswith('0,')]
    assert pts==list(range(n)),(film,len(pts),n)
    stamp=re.search('Duration: ([0-9:.]+)',pr.stderr).group(1)
    assert abs(float(stamp.split(':')[-1])-n/60)<.011
    results['movies'][film]={'frames':n,'resolution':sz,'seconds':n/60,'frame_rate':60,'all_pts_ok':True,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
    print(f,n,sz,flush=True)
rows=list(csv.DictReader(open('review/contacts.csv')))
assert [int(r['d']) for r in rows]==[*range(421,733),*range(889,1063)]
for a in ['offer','bite']:
    sub=[r for r in rows if r['shot']==a]
    fields=['upper','lower','chin','nose','Index','Middle','Ring','Little','Thumb']
    vals={n:min((float(row[n]),int(row['d'])) for row in sub) for n in fields}
    assert vals['nose'][0]>0 and vals['chin'][0]>0
    if a=='offer':
        assert vals['lower'][0]>20 and vals['upper'][0]>20 and all(float(r['cut'])==0 for r in sub)
        assert all(min(float(r[k]) for k in fields[4:])>0 for r in sub if int(r['d'])>713)
    else:
        assert vals['upper'][0]<0 and vals['lower'][0]<0 and float(sub[-1]['cut'])>.999
        assert max(float(r['socket']) for r in sub)<.001
    results[a]={'min_mm_and_frame':vals}
class Check(HTMLParser):
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ['href','src']:assert (Path('output')/v).exists(),v
Check().feed(Path('output/Review.html').read_text())
Path('review/validation.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
