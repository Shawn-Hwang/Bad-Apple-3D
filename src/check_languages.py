"""Check both language pairs after muxing. Run in v8 or use an absolute path.

Each Y, U and V sample outside the localized strips is compared using exact
squared differences. Only +inf PSNR on *all* channels passes. The AAC check
also includes packet lengths, timestamps and codec configuration.
"""
import argparse,hashlib,json,subprocess as sp,sys,os,tempfile
from fractions import Fraction
from pathlib import Path
from language import COMPARE,VERIFY,LANGUAGES,destination,localize
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'showcase'))
from chapters import segments

FF=['.tools/ffmpeg','-hide_banner','-nostdin','-v','error','-xerror','-copyts']
FORMATS={
    'compare':('Compare','1080x1350',1980,
      'drawbox=x=0:y=0:w=iw:h=86:color=black:t=fill,drawbox=x=0:y=854:w=iw:h=78:color=black:t=fill'),
    'proof':('3D_Verification','1440x672',0,'crop=1440:540:0:60')
}
def require(value,description):
    if not value:raise ValueError(description)
def probe(file,*args):
    return sp.check_output([*FF,'-i',str(file),*args,'-'],text=True)
def check_titles(file,lang,kind):
    fields=probe(file,'-f','ffmetadata').split('[CHAPTER]')
    wanted=(COMPARE if kind=='compare' else VERIFY)[lang][-1]
    require('title='+wanted in fields[0].splitlines(),f'{file} title')
    entries=localize(segments,lang) if kind=='proof' else []
    require(len(fields)-1==len(entries),f'{file} chapter count')
    pos=0
    for j,((a,b,name,_),block) in enumerate(zip(entries,fields[1:]),1):
        row=dict(line.split('=',1) for line in block.splitlines() if '=' in line)
        clock=Fraction(row['TIMEBASE'])
        require(row['title']==f'{j:02d}  {name}',f'{file} chapter {j} {row["title"]}')
        for key,when in [('START',pos),('END',pos+b-a+1)]:
            delta=abs(int(row[key])*clock-Fraction(when,60))
            require(delta<=Fraction(1,1000),f'{file} chapter {j} {key} differs by {delta} s')
        pos+=b-a+1
    return len(entries)

def packet_check(file,shape,offset,count):
    audio=probe(file,'-map','0:a:0','-c:a','copy','-f','framehash','-hash','sha256')
    require('#codec_id 0: aac' in audio and '#tb 0: 1/44100' in audio and '\n0,' in audio,f'{file} AAC')
    video=probe(file,'-map','0:v:0','-c:v','copy','-f','framecrc')
    require('#tb 0: 1/60000' in video and '#dimensions 0: '+shape in video and '#codec_id 0: h264' in video,
            f'{file} video layout or timescale')
    packets=[row for row in video.splitlines() if row.startswith('0,')]
    require(len(packets)==count,f'{file} {len(packets)} video frames, expected {count}')
    for k,row in enumerate(packets):
        _,dts,pts,duration,*_=map(str.strip,row.split(','))
        require(int(pts)==offset+1000*k and int(dts)==int(pts) and int(duration)==1000,
                f'{file} video packet {k+1} has unexpected timing {row}')
    return hashlib.sha256(audio.encode()).hexdigest()

def check_psnr(lines,count,label):
    rows=lines.splitlines()[1:]
    require(len(rows)==count,f'{label} compared {len(rows)} frames, expected {count}')
    bad=[k for k,row in enumerate(rows,1) if not row.startswith(f'n:{k} ') or
         any('psnr_'+plane+':inf' not in row for plane in ('y','u','v'))]
    require(not bad,f'{label} {len(bad)} frames differ, first frames {bad[:12]}')
    return len(rows)

def compare_pixels(paths,mask,count,proof):
    cmd=FF.copy()
    for p in paths:cmd+=['-threads','3','-i',str(p)]
    psnr=':stats_version=2:shortest=1:repeatlast=0'
    graph=f'[0:v]{mask}[zh];[1:v]{mask}[en];'
    Path('review').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir='review') as folder:
        if proof:
            # The two gates are checked for identity below. Also check the
            # entire decoded left picture against an explicitly neutral
            # copy, including both outer columns and both outer rows.
            report=Path(folder,'mono.txt')
            graph+=('[zh]split=2[film][pair];[film]crop=720:540:0:0,split=2[actual][sample];'
                    '[sample]lutyuv=y=val:u=128:v=128[neutral];'
                    f'[actual][neutral]psnr=stats_file={report}{psnr},nullsink;')
        graph+=('[pair]' if proof else '[zh]')+'[en]psnr=stats_file=-'+psnr+'[out]'
        cmd+=['-filter_complex_threads','2','-filter_complex',graph,'-map','[out]',
              '-an','-fps_mode','passthrough','-f','null','-']
        rows=sp.check_output(cmd,text=True)
        if proof:check_psnr(report.read_text(),count,'Film chroma')
        return check_psnr(rows,count,'Picture panels')

def check_pair(kind,count=None):
    reel,shape,offset,mask=FORMATS[kind]
    if count is None:count=13146 if kind=='compare' else sum(b-a+1 for a,b,_,_ in segments)
    paths=[destination(reel,lang) for lang in LANGUAGES]
    sounds=[]
    print(f'{reel} checking chapter names, clocks and AAC packets',flush=True)
    for file,lang in zip(paths,LANGUAGES):
        titles=check_titles(file,lang,kind)
        sounds.append(packet_check(file,shape,offset,count))
    require(len(set(sounds))==1,f'{reel} AAC packets differ')
    print(f'{reel} comparing {count} decoded YUV frames',flush=True)
    frames=compare_pixels(paths,mask,count,kind=='proof')
    report=dict(files=list(map(str,paths)),dimensions=shape,fps=60,video_pts_start=offset,
                timescale=60000,frames=frames,chapter_count=titles,
                aac_packet_manifest_sha256=sounds[0],measurement=mask,
                differing_picture_samples=0)
    if kind=='proof':report['left_picture_chroma']={'width':720,'height':540,'U':128,'V':128,'frames':frames}
    Path(f'review/languages_{kind}.json').write_text(json.dumps(report,indent=2)+'\n')
    print(f'{reel} passed, {frames} equal picture frames and identical AAC',flush=True)
    return report

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reel',choices=[*FORMATS,'both'],default='both',nargs='?')
    args=parser.parse_args()
    os.chdir(ROOT)
    for which in (FORMATS if args.reel=='both' else [args.reel]):check_pair(which)
