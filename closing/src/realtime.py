"""Display-only comparison built from the three finished movies.
The first two columns hold one original picture for each pair of HD evaluations.
The right column retains each 60 Hz exposure, including the new in-between pose.
"""
from pathlib import Path
import subprocess,sys
if sys.version_info[:2]==(3,11):sys.path.insert(0,'.tools/lib')
from PIL import Image,ImageDraw,ImageFont
def main():
    title=Image.new('RGB',(1568,56),'#10151f')
    d=ImageDraw.Draw(title)
    bold=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',21,index=2)
    mono=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',17)
    for i,(label,info) in enumerate([('原片','30 fps'),('V4    第四版','30 fps'),('V5    第五版','60 fps')]):
        x=i*528
        d.text((x+12,27),label,font=bold,fill='#ffcc72' if i==2 else '#f3f1ea',anchor='lm')
        d.text((x+498,28),info,font=mono,fill='#a8b2c0',anchor='rm')
        d.line((x,54,x+511,54),fill='#ffcc72' if i==2 else '#394250',width=2)
    title.save('.cache/panels.png')
    cmd=['.tools/ffmpeg','-loglevel','error','-nostdin','-y','-filter_complex_threads','2']
    for p in ['bad_apple_original.mp4','../v4/output/Bad_Apple_3D.mp4','output/Bad_Apple_3D.mp4','.cache/panels.png']:
        cmd+=['-threads','2','-i',p]
    filters=[f'[{i}:v]settb=1/30,setpts=N,tpad=stop_mode=clone:stop=1,fps=60,trim=end_frame=13146,setsar=1,format=yuv420p[p{i}]' for i in (0,1)]
    filters+=['[2:v]settb=1/60,setpts=N,scale=512:384:flags=lanczos,setsar=1,format=yuv420p[p2]',
              '[p0][p1][p2]xstack=inputs=3:layout=0_0|528_0|1056_0:fill=0x10151f:shortest=1,pad=1568:440:0:56:color=0x10151f[rows]',
              '[rows][3:v]overlay=0:0:repeatlast=1,settb=1/60000,setpts=N*1000+1980[review]']
    tmp=Path('output/V4_V5_Realtime.tmp.mp4')
    cmd+=['-filter_complex',';'.join(filters),'-map','[review]','-map','2:a:0','-c:a','copy','-map_metadata','-1','-pix_fmt','yuv420p','-threads','5','-enc_time_base:v','1:60000','-fps_mode','passthrough','-c:v','libx264','-crf','14','-preset','veryfast','-video_track_timescale','60000','-movie_timescale','1000','-movflags','+faststart',str(tmp)]
    subprocess.run(cmd,check=True)
    tmp.replace('output/V4_V5_Realtime.mp4')
if __name__=='__main__':main()
