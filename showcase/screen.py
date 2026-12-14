"""4:5 comparison. Feed both encoders from one set of time-aligned panels."""
import sys,subprocess,os
from pathlib import Path
from functools import lru_cache
if sys.version_info[:2]==(3,11):sys.path.insert(0,'.tools/lib')
sys.path.insert(0,str(Path('src').resolve()))
from language import COMPARE,ISO,languages,destination,encoder
from PIL import Image,ImageDraw,ImageFont
BASE=Path('.cache/studio')
FG='#f4f4ee';GOLD='#ffd078';BG='#10151f';MUTED='#b4c2d7'
K=3
@lru_cache(None)
def font(style,size):
    fp='/usr/share/fonts/'
    path={'title':'opentype/urw-base35/NimbusSans-BoldItalic.otf',
          'body':'opentype/noto/NotoSansCJK-Bold.ttc',
          'mono':'truetype/dejavu/DejaVuSansMono.ttf',
          'sans':'opentype/urw-base35/NimbusSans-Bold.otf'}[style]
    return ImageFont.truetype(fp+path,size*K,index=2 if style=='body' else 0)
def word(d,x,y,content,style,size,color=FG,anchor='lm'):
    f=font(style,size)
    l,t,r,b=d.textbbox((0,0),content,font=f)
    xx=x*K-(l+r)/2 if anchor=='mm' else x*K-r if anchor=='rm' else x*K-l
    d.text((round(xx),round(y*K-(b+t)/2)),content,fill=color,font=f)
def pts(a):return [(round(x*K),round(y*K)) for x,y in a]
def rect(d,x,y,w,h,c,r=0):
    d.rounded_rectangle((int(x*K),int(y*K),int((x+w)*K)-1,int((y+h)*K)-1),r*K,fill=c)
def clock(s):return '%02d:%02d'%divmod(s,60)
def header(sec,lang):
    im=Image.new('RGB',(1080*K,86*K),BG);d=ImageDraw.Draw(im)
    word(d,28,44,'Bad Apple!!','title',48)
    rect(d,316,26,2,36,'#475064')
    word(d,349,44,COMPARE[lang][0],'body' if lang=='ZH' else 'sans',32 if lang=='ZH' else 29)
    rect(d,531,26,66,36,GOLD,6)
    word(d,564,44,'V8','sans',24,BG,'mm')
    rect(d,689,42,168,4,'#3b4758',2)
    w=sec/219*168
    if w:rect(d,689,42,w,4,GOLD,min(2,int(w/2)))
    x=689+w
    d.ellipse(pts(((x-4,40),(x+4,48))),fill=GOLD)
    word(d,883,44,clock(sec),'mono',25,FG)
    word(d,967,44,'/','mono',22,'#6d7c92')
    word(d,1052,44,'03:39','mono',22,MUTED,'rm')
    return im.resize((1080,86),Image.Resampling.LANCZOS)
def labels(lang):
    im=Image.new('RGB',(1080*K,78*K),BG);d=ImageDraw.Draw(im)
    _,source,clay,r1,r2,_=COMPARE[lang]
    d.rounded_rectangle((28*K,26*K,62*K,52*K),radius=5*K,outline=GOLD,width=2*K)
    d.polygon(pts([(41,32),(41,46),(52,39)]),GOLD)
    word(d,80,39,source,'body',31)
    word(d,532,40,r1,'body',20,MUTED,'rm')
    d.line(pts([(563,22),(578,30),(578,48),(563,56),(548,48),(548,30),(563,22)]),GOLD,2*K,joint='curve')
    d.line(pts([(548,30),(563,39),(578,30)]),GOLD,2*K)
    d.line(pts([(563,39),(563,56)]),GOLD,2*K)
    word(d,596,39,clay,'body',31)
    word(d,1052,40,r2,'body',20,MUTED,'rm')
    return im.resize((1080,78),Image.Resampling.LANCZOS)
def titles(lang,count):
    folder=BASE/('titles_'+lang)
    folder.mkdir(exist_ok=True,parents=True)
    labels(lang).save(folder/'labels.png')
    for sec in range((count+59)//60):header(sec,lang).save(folder/f'{sec:03}.png',compress_level=1)
    return folder

def encode(langs,count=13146):
    if not Path('bad_apple_original.mp4').is_file():
        raise SystemExit('Comparison only: supply a local 30 fps reference as bad_apple_original.mp4.')
    Path('output').mkdir(exist_ok=True)
    Path('.cache/log').mkdir(parents=True,exist_ok=True)
    images=os.getenv('FRAMES','renders/master')
    cmd=['.tools/ffmpeg','-nostdin','-v','warning','-progress','.cache/log/compare','-y','-filter_complex_threads','4',
         '-threads','3','-framerate','60','-start_number','1','-i',images+'/%05d.png',
         '-threads','2','-i','bad_apple_original.mp4',
         '-threads','2','-framerate','60','-start_number','1','-i',str(BASE/'frames/%05d.png'),
         *(['-i','media/music.m4a'] if Path('media/music.m4a').is_file() else
           ['-f','lavfi','-t','219.15','-i','anullsrc=r=44100:cl=stereo'])]
    graph=['[0:v]settb=1/60000,setpts=N*1000,scale=1024:768:flags=lanczos,format=yuv420p,setsar=1[p0]',
           f'[1:v]settb=1/60000,setpts=N*2000,fps=60:start_time=0,tpad=stop_mode=clone:stop_duration=0.2,trim=end_frame={count},scale=504:378:flags=lanczos,format=yuv420p,setsar=1[p1]',
           '[2:v]settb=1/60000,setpts=N*1000,scale=504:378:flags=lanczos+accurate_rnd:out_color_matrix=bt709,format=yuv420p,setsar=1[p2]',
           '[p0][p1][p2]xstack=inputs=3:layout=0_0|0_846|520_846:fill=0x10151f:shortest=1,pad=1080:1350:28:86:color=0x10151f,split='+str(len(langs))+''.join(f'[v{i}]' for i in range(len(langs)))]
    for i,lang in enumerate(langs):
        folder=titles(lang,count)
        cmd+=['-threads','1','-framerate','1','-start_number','0','-i',str(folder/'%03d.png'),'-i',str(folder/'labels.png')]
        graph.extend([f'[{4+2*i}:v]scale=iw:ih:out_color_matrix=bt709,format=yuv420p[h{i}]',
                      f'[{5+2*i}:v]scale=iw:ih:out_color_matrix=bt709,format=yuv420p[g{i}]',
                      f'[v{i}][h{i}]overlay=0:0:eof_action=repeat[t{i}]',
                      f'[t{i}][g{i}]overlay=0:854:eof_action=repeat,format=yuv420p,settb=1/60000,setpts=N*1000+1980[o{i}]'])
    cmd+=['-filter_complex',';'.join(graph)]
    outputs=[]
    for i,lang in enumerate(langs):
        dest=destination('Compare',lang)
        partial=dest.with_suffix('.next.mp4')
        outputs.append((partial,dest))
        cmd+=['-map',f'[o{i}]','-map','3:a:0','-map_metadata','-1','-enc_time_base:v','1:60000','-fps_mode','passthrough',
              *encoder(68),'-g','1','-video_track_timescale','60000','-movie_timescale','1000',
              '-c:a','copy' if Path('media/music.m4a').is_file() else 'aac','-metadata','title='+COMPARE[lang][-1],'-metadata:s:v:0','language='+ISO[lang],'-movflags','+faststart']
        if count<13146:cmd+=['-frames:v',str(count),'-t',str(count/60+.033)]
        cmd.append(str(partial))
    subprocess.run(cmd,check=True)
    for partial,dest in outputs:
        partial.replace(dest)
        print(dest,flush=True)
if __name__=='__main__':encode(languages(sys.argv[1:]))
