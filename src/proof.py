"""Timed bilingual reel. Both languages use the same video gate and edit."""
import subprocess as sp,sys,json
from pathlib import Path
from title import *
from language import encoder,VERIFY,ISO,localize,destination,languages
sys.path.insert(0,str(Path('showcase').resolve()))
from chapters import segments,timeline as _timeline

MASTER=Path('renders/master')
ORBIT=Path('.cache/studio/orbit')

def timeline():
    for entry in _timeline():
        yield dict(entry,left='成片',right='分色空间视角')

def panels(d):
    """Resize the finished frame and read the independent color orbit at 1:1."""
    name=f'{d:05d}.png'
    with Image.open(MASTER/name) as film:
        assert film.size==(1440,1080),(name,film.size)
        mono=film if film.mode=='L' else film.convert('L')
        left=mono.resize((720,540),Image.Resampling.LANCZOS)
    with Image.open(ORBIT/name) as orbit:
        assert orbit.size==(720,540),(name,orbit.size)
        right=orbit.convert('RGB')
    return left,right

def fit(dr,x,y,text,size,width,fill=pale,minimum=17):
    """Keep the letterforms at their natural proportions and inside the column."""
    while size>minimum and dr.textlength(text,font=font(size,False))>width:
        size-=1
    assert dr.textlength(text,font=font(size,False))<=width,(text,size,width)
    add(dr,x,y,text,size,fill)
    return size

def label(index,name,note,lang):
    left,right,fps,_,_=VERIFY[lang]
    header_img=Image.new('RGB',(1440,60),bg)
    dr=ImageDraw.Draw(header_img)
    # Neutral gutters finish the two partial macroblock rows, so title
    # and progress colors cannot bleed into the monochrome image either.
    dr.rectangle((0,48,1439,59),fill='#171717')
    for x,n,title,c in ((22,1,left,pale),(742,2,right,teal)):
        dr.rounded_rectangle((x,9,x+4,39),radius=2,fill=c)
        add(dr,x+21,24,'%02d'%n,19,c,True)
        add(dr,x+64,22,title,24,c)
        add(dr,x+674,24,fps,17,sub,False,'rm')
    footer=Image.new('RGB',(1440,72),bg)
    dr=ImageDraw.Draw(footer)
    dr.rectangle((0,0,1439,7),fill='#171717')
    add(dr,22,41,f'{index+1:02d} / {len(segments)}',18,gold,True)
    fit(dr,133,39,name,22,203)
    fit(dr,360,40,note,20,600,teal)
    add(dr,1416,41,'V8   /   3D',18,sub,True,'rm')
    dr.line((0,10,1439,10),fill='#395161',width=3)
    return header_img,footer
def footer_text(template,d,a,b,lang):
    frame=template.copy()
    dr=ImageDraw.Draw(frame)
    add(dr,984,40,VERIFY[lang][3],18,pale)
    add(dr,1011,41,f'{d:05d}',19,pale,True)
    add(dr,1106,41,timecode((d-1)/60+.033),19,sub,True)
    dr.line((0,10,round(1439*(d-a)/(b-a)),10),fill=teal,width=3)
    return frame
def compose(d,labels,a,b):
    # The 1440×540 geometry is produced once. Lay the translated headings
    # and footers underneath, then crop and stack in the FFmpeg graph.
    page=Image.new('RGB',(1440,540+132*len(labels)),bg)
    left,right=panels(d)
    page.paste(left,(0,0))
    page.paste(right,(720,0))
    for j,(lang,(top,base)) in enumerate(labels.items()):
        page.paste(top,(0,540+132*j))
        page.paste(footer_text(base,d,a,b,lang),(0,600+132*j))
    return page
def preview(page,j):
    im=Image.new('RGB',(1440,672))
    im.paste(page.crop((0,540+j*132,1440,600+j*132)),(0,0))
    im.paste(page.crop((0,0,1440,540)),(0,60))
    im.paste(page.crop((0,600+j*132,1440,672+j*132)),(0,600))
    return im
def sound(ff):
    if not Path('media/music.m4a').is_file():
        # 44100 / 60 = 735 samples per frame, including the crossfade handles.
        total = sum(735*(b-a+1) for a,b,_,_ in segments)
        sp.run(ff+['-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-af',
                   f'atrim=end_sample={total}', '-c:a','pcm_s16le','.cache/lab.wav'],check=True)
        return
    # Windows from neighbouring sections overlap at the edit with equal
    # source handles. No time stretching, video duplication or drift.
    audio=[];edits=[]
    for i,(a,b,name,note) in enumerate(segments):
        count=b-a+1
        start=round(.033*44100)+(a-1)*735
        pre=2205 if i and segments[i-1][1]!=a-1 else 0
        post=2205 if i+1<len(segments) and segments[i+1][0]!=b+1 else 0
        track=f'[0:a]atrim=start_sample={start-pre}:end_sample={start+count*735+post},asetpts=N/SR/TB'
        if i==0:track+=',afade=t=in:ns=2205'
        if i==len(segments)-1:track+=f',afade=t=out:ss={pre+count*735-14112}:ns=14112'
        audio.append(track+f'[r{i}]')
        if i:
            trans='acrossfade=ns=4410:c1=tri:c2=tri' if pre else 'concat=n=2:v=0:a=1'
            edits.append(f'[r0][r1]{trans}[p1]' if i==1 else f'[p{i-1}][r{i}]{trans}[p{i}]')
    graph=';'.join(audio+edits)
    sp.run(ff+['-i','media/music.m4a','-filter_complex',graph,'-map',f'[p{len(segments)-1}]','-c:a','pcm_s16le','.cache/lab.wav'],check=True)
    import wave
    with wave.open('.cache/lab.wav') as w:
        assert w.getnframes()==sum(735*(b-a+1) for a,b,_,_ in segments)
        print('Sound',w.getnframes(),w.getframerate(),flush=True)

def metadata(lang,items):
    meta=';FFMETADATA1\n'
    total=0
    for i,(a,b,name,note) in enumerate(items):
        count=b-a+1
        meta+=f'[CHAPTER]\nTIMEBASE=1/60\nSTART={total}\nEND={total+count}\ntitle={i+1:02d}  {name}\n'
        total+=count
    path=Path(f'.cache/studio/index_{lang}.ffmeta')
    path.write_text(meta)
    return path

def write_reels(ff,langs):
    localized={lang:localize(segments,lang) for lang in langs}
    frames=0
    cmd=ff+['-filter_complex_threads','2','-f','rawvideo','-pix_fmt','rgb24',
        '-s',f'1440x{540+132*len(langs)}','-framerate','60','-i','-','-i','.cache/lab.wav']
    # Convert each gate independently. The 720 px seam falls on a macroblock
    # boundary. No divider is painted over either source. The film has no
    # chroma channel to inherit from the adjacent color-coded model.
    graph=['[0:v]split=3[mono][orbit][titles]',
           '[mono]crop=720:540:0:0,scale=iw:ih:out_color_matrix=bt709,format=yuv420p,lutyuv=u=128:v=128[film]',
           '[orbit]crop=720:540:720:0,scale=iw:ih:out_color_matrix=bt709,format=yuv420p[color]',
           '[film][color]hstack=inputs=2,split='+str(len(langs))+''.join(f'[m{i}]' for i in range(len(langs))),
           f'[titles]crop=1440:{132*len(langs)}:0:540,scale=iw:ih:out_color_matrix=bt709,format=yuv420p,split={2*len(langs)}'+''.join(f'[h{i}][f{i}]' for i in range(len(langs)))]
    for j,lang in enumerate(langs):
        cmd+=['-f','ffmetadata','-i',str(metadata(lang,localized[lang]))]
        graph.extend([f'[h{j}]crop=1440:60:0:{132*j}[top{j}]',
                      f'[f{j}]crop=1440:72:0:{60+132*j}[foot{j}]',
                      f'[top{j}][m{j}][foot{j}]vstack=inputs=3:shortest=1,setsar=1[out{j}]'])
    cmd+=['-filter_complex',';'.join(graph)]
    outputs=[]
    for j,lang in enumerate(langs):
        dest=destination('3D_Verification',lang)
        partial=dest.with_suffix('.next.mp4')
        outputs.append((partial,dest))
        cmd+=['-map',f'[out{j}]','-map','1:a','-map_metadata:g','-1','-map_chapters',str(j+2),
              *encoder(90),'-g','1','-fps_mode','passthrough','-video_track_timescale','60000',
              '-c:a','aac','-b:a','256k','-metadata','title='+VERIFY[lang][-1],
              '-metadata:s:v:0','language='+ISO[lang],'-movflags','+faststart',str(partial)]
    with sp.Popen(cmd,stdin=sp.PIPE) as p:
        try:
            for i,(a,b,_,_) in enumerate(segments):
                labels={lang:label(i,*localized[lang][i][2:],lang) for lang in langs}
                for d in range(a,b+1):
                    page=compose(d,labels,a,b)
                    if d==(a+b)//2:
                        for j,lang in enumerate(langs):
                            preview(page,j).save(f'review/proof_{d:05d}_{lang}.jpg',quality=95,subsampling=0)
                    p.stdin.write(page.tobytes())
                    frames+=1
                print(i+1,localized[langs[0]][i][2],b-a+1,flush=True)
        except BaseException:
            p.terminate()
            raise
        p.stdin.close()
        if p.wait():raise RuntimeError('Failed to encode model views')
    for partial,dest in outputs:
        partial.replace(dest)
        print(dest,frames,flush=True)
def main():
    langs=languages(sys.argv[1:])
    for folder in ['review','notes','output','.cache/studio']:
        Path(folder).mkdir(exist_ok=True,parents=True)
    for a,b,_,_ in segments:
        for folder in (MASTER,ORBIT):
            for d in range(a,b+1):
                path=folder/f'{d:05d}.png'
                assert path.is_file(),path
    Path('notes/proof.json').write_text(json.dumps(list(timeline()),ensure_ascii=False,indent=2))
    ff=['.tools/ffmpeg','-nostdin','-hide_banner','-v','error','-y','-threads','2','-filter_threads','2']
    sound(ff)
    write_reels(ff,langs)
if __name__=='__main__':main()
