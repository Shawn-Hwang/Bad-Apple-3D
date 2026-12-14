"""Post-render QA. This script cannot be called by the animation or renderer.
Use averaged white coverage above the bow, in a window centred on the
upper image's dark-mass centroid. No contour/geometry extraction.
"""
import json,csv,sys,subprocess,os
import numpy as np
from pathlib import Path
from review import Image,ImageDraw,font,draw_text,base,line,ink,dim,aqua,amber
folder=Path('review')
def decode():
    media=Path("output/Reimu_v5_1.mp4")
    dec=Path('.cache/decode')
    dec.mkdir(parents=True,exist_ok=True)
    subprocess.run(['.tools/ffmpeg','-v','error','-y','-threads','2','-filter_threads','1','-i',str(media),'-s','512x384','-pix_fmt','gray','-threads','2',str(dec/'%05d.png')],check=True)
def read(k,f):
    fn={'orig':f'.cache/ref/{f:04d}.png','v5':str(Path(os.environ.get('V5_FRAMES','../v5/.cache/hd'))/f'{2*f-1:05d}.png'),'v51':f'.cache/decode/{2*f-1:05d}.png'}[k]
    im=Image.open(fn).convert('L').resize((512,384))
    dark=(255.-np.asarray(im)[:65,:])/255.
    x=int(round(np.average(np.arange(512),weights=dark.sum(axis=0))))
    return 65-dark[:,:][0:65,x-23:x+23].sum()/46.
def run():
    decode()
    groups=['orig','v5','v51']
    tones=[ink,amber,aqua]
    frames=np.arange(116,211)
    data={k:np.array([read(k,f) for f in frames]) for k in groups}
    with open(folder/'rhythm.csv','w') as handle:
        table=csv.writer(handle)
        table.writerow(['ref_frame','clip_time','original_px','v5_px','v5_1_px'])
        for j,f in enumerate(frames):table.writerow([int(f),round((f-1)/30,5)]+[round(float(data[g][j]),3) for g in groups])
    def peaks(v):
        # Only complete pulses with a recovery on either side.
        return [int(frames[i]) for i in range(2,len(v)-2) if frames[i]<=201 and v[i]>=max(v[i-2:i+3])]
    result={k:peaks(v) for k,v in data.items()}
    print(result)
    (folder/'pulses.json').write_text(json.dumps(result,indent=2))
    W,H=1728,842
    page=Image.new('RGB',(W,H),base)
    dr=ImageDraw.Draw(page)
    draw_text(dr,77,69,'灵梦换重心',font(42,True),ink)
    draw_text(dr,343,73,'每侧两次下沉',font(28),aqua)
    draw_text(dr,77,136,'蝴蝶结上方的平均留白越多，头部在画面里越低。圆点标出推近前的下沉点。',font(22),dim)
    for j,title in enumerate(['原片','v5','v5.1']):
        x=1193+164*j
        dr.line([x,74,x+46,74],tones[j],5)
        draw_text(dr,x+62,74,title,font(24,True),tones[j])
    def X(f):return round(116+1514*(f-116)/94)
    def Y(y):return round(223+10*y)
    for y in range(0,46,10):
        dr.line((X(116),Y(y),X(210),Y(y)),line,2)
        draw_text(dr,96,Y(y),str(y),font(18,mono=True),dim,'rm')
    draw_text(dr,96,191,'px',font(17,mono=True),dim,'rm')
    for f in (121,136,151,166,181,196):
        dr.line((X(f),Y(0),X(f),Y(44)),'#273341')
        draw_text(dr,X(f),703,f'{(f-1)/30:.1f} s',font(20,mono=True),dim,'mm')
    for k,co in zip(groups,tones):
        points=[(X(f),Y(v)) for f,v in zip(frames,data[k])]
        dr.line(points,co,4 if k=='v51' else 3,joint='curve')
        for f in result[k]:
            x,y=points[f-116]
            r=9 if k=='orig' else 5
            dr.ellipse((x-r,y-r,x+r,y+r),outline=co,fill=co if k!='orig' else base,width=3)
    for i,(lo,hi) in enumerate([(119,132),(145,158),(171,184)]):
        co=[amber,aqua,amber][i]
        x1=X(lo);x2=X(hi)
        dr.line((x1,213,x2,213),co,2)
        for x in (x1,x2):dr.line((x,207,x,218),co,3)
        draw_text(dr,(x1+x2)//2,191,['右侧','左侧','右侧'][i],font(19,True),co,'mm')
    draw_text(dr,77,782,'检查范围为原片第 116 至 210 帧。三版统一到 512 × 384、每秒 30 个采样点，时间从首幅画面起算。此图包含镜头运动。',font(20),dim)
    page.save(folder/'Rhythm.png')
    page.resize((864,421),Image.Resampling.LANCZOS).save('.cache/rhythm_small.png')
if __name__=='__main__':run()
