"""Optional side-by-side review. No dependency from project generation."""
from PIL import Image, ImageDraw
from pathlib import Path
import subprocess,sys
def stack(start, count, step, name='cmp', size=206, rows=5, columns=3,rendered=False):
    base=Path('review/lun5')
    files=['bad_apple_original.mp4','../v4/output/Bad_Apple_3D.mp4']
    h=size*3//4
    readers=[subprocess.Popen(['.tools/ffmpeg','-loglevel','error','-threads','2','-i',f,'-vf',f"select='gte(n,{round(start*30)})*not(mod(n-{round(start*30)},{step}))',scale={size}:{h}:flags=area",'-frames:v',str(count),'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE) for f in files]
    W=(len(readers)+int(bool(rendered)))*(size+2)+4
    H=h+17
    output=None
    for i in range(count):
        f=round(start*30)+1+i*step
        j=i%(rows*columns)
        if j==0:
            output=Image.new('RGB',(columns*W,rows*H),'#161923')
            draw=ImageDraw.Draw(output)
            path=base/(name+'_%04d.jpg'%f)
        x,y=j%columns*W,j//columns*H
        ims=[Image.frombytes('L',(size,h),p.stdout.read(size*h)) for p in readers]
        if rendered:
            path5=base/'sequence'/('%05d.png'%(2*f-1)) if rendered==2 else base/('%04d.png'%f)
            ims.append(Image.open(path5).resize((size,h)))
        for n,im in enumerate(ims):
            offset=x+n*(size+2)
            output.paste(im,(offset,y))
            draw.text((offset+2,y+h),f'{(f-1)/30:.3f}   '+['reference','V4','V5'][n],fill='#b0dcdd')
        if j==rows*columns-1 or i==count-1:output.save(path,quality=94)
if __name__=='__main__': stack(*[fn(v) for fn,v in zip([float,int,int,str,int,int,int,int],sys.argv[1:])])
