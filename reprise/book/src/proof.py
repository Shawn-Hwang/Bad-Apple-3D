"""Multi-view inspection. Each panel uses the same scene time, different cameras."""
import os,sys,subprocess
sys.path.insert(0,os.path.abspath('src'))
from render import *
from math import *
from mathutils import Euler,Vector
from PIL import ImageFont,ImageOps
from functools import lru_cache
from pathlib import Path

segments=[
 ('苹果核与魔法书','果核变成裙衬  /  腰部带动身体翻转',28.1,29.28,(0,0,1),3.65,-119,22),
 ('西行妖','固定站位  /  从侧上方看两人与树冠的距离',62.49,64.16,(2.6,3.78,4.25),19.35,80,28),
 ('灵梦的脚步','落脚与重心转移  /  手腕保持苹果平稳',3.24,6.87,(0,0,1.012),3.39,-119,17),
 ('碎瓷与旋舞','瓷片卷成裙衬  /  腰部旋转，双臂依次展开',43.964,45.55,(0,0,1.17),3.58,-76,36),
 ('白光与翼尖','同一网格由直变弯  /  棱晶从翼弧下方展开',49.8,51.18,(-4.93,-.04,1.355),1.27,38,13),
 ('花瓣成舟','弯曲的壳体  /  船舷、船头与乘客的相对位置',70.67,73.28,(0,0,.22),6.89,-93,29),
 ('三人合奏','指法与运弓  /  乐器接触',113.45,115.86,(0,0,1.12),5.32,57,26),
 ('境界之扇','折扇骨架  /  帽檐与挂绳',144.17,146.56,(-.12,0,1.24),3.73,-116,21),
 ('花雨与阳伞','伞骨折叠  /  花瓣翻转',183.71,186.54,(-.36,0,1.23),3.98,127,24),
 ('掌心与苹果','四指托住下缘，拇指从另一侧贴合果实',7.76,10.46,(0,0,0),.55,-112,21),
 ('双翼展开','单独显示翅膀和演员  /  两片卷曲表面向两侧舒展',154.99,155.97,(8.565,1.2,1.745),1.03,-64,28),
 ('水滴与灵梦','单独显示回升的人物  /  头、胸口和肩袖依次展开',198.67,200.39,(0,0,1.75),2.04,-118,23),
 ('十指与茶碗','端杯时双臂随胸口起伏，视角移向掌心一侧',37.02,39.22,(0,-.32,1.34),1.75,84,23),
 ('背包与肩带','角色从俯身到迈步，背包随躯干转动',174.41,176.04,(0,0,1.22),2.82,97,24),
 ('书与脚步','从脚尖支撑到手掌贴书，保持全身可见',30.03,31.93,(0,0,1.04),3.42,96,16),
 ('铃仙的耳朵','耳根先转，耳尖反弹，头发随转身展开',122.36,124.66,(0,0,1.72),2.71,-99,19),
 ('萃香与葫芦','观察壶口靠近嘴唇时的手腕和发束',162.23,165.78,(0,0,1.62),2.38,101,17),
 ('接住苹果，转身','环绕到侧面，看肩和腰依次转向正面',215.68,217.03,(0,0,1.43),2.04,111,18),
]
def view(center,yaw,pitch):
    r=Euler((radians(90-pitch),0,radians(yaw))).to_matrix().to_4x4()
    r.translation=Vector(center)+r.to_3x3()@Vector((0,0,20))
    return r.inverted()
@lru_cache(None)
def font(px,bold=False,mono=False):
    if mono:return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',px)
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if bold else 'Regular')+'.ttc',px,index=2)
def label(d,xy,txt,size=18,col='#f3f1ea',bold=False,mono=False,anchor='lm'):
    d.text(xy,txt,font=font(size,bold,mono),fill=col,anchor=anchor)
def camera_panel(m,ctr,deg,pitch,span,wire=False):
    mat=view(ctr,deg,pitch)
    if hasattr(m,"local"):mat=mat@m.local
    pixels=m.draw(view=mat,scale=span,mode=2 if wire else 1)
    if wire:
        return ImageOps.colorize(Image.fromarray(pixels),'#e2efed','#161c28',blackpoint=32,whitepoint=230)
    a=m.aa
    z=m.depth[a//2::a,a//2::a].copy()
    mask=z>-100*m.w*a/span
    z/=a
    # Screen-space ambient occlusion, in pixel units. Edges are retained under orbit.
    ao=np.zeros_like(z)
    for j in range(14):
        angle=2.399*j
        radius=2+1.25*j
        shifted=np.roll(z,(round(radius*cos(angle)),round(radius*sin(angle))),(0,1))
        dz=shifted-z
        ao+=np.clip((dz-radius*.26)/radius,0,1)*np.clip(1-dz/115,0,1)
    v=np.clip(38+.86*pixels-6.9*ao,0,243)
    col=ImageOps.colorize(Image.fromarray(v.astype('uint8')),'#1e2433','#fffcf5',mid='#888e9f',midpoint=116)
    matte=Image.fromarray((255-255*np.clip((pixels.astype(float)-224)/11,0,1)).astype('uint8'))
    bg=Image.new('RGB',col.size,'#dededc')
    bg.paste(col,mask=matte)
    return bg
def make(i,seg,m,u):
    title,sub,lo,hi,ctr,width,turn,pitch=seg
    q=.5-.5*cos(pi*u)
    v=q
    f=1+round(60*(lo+(hi-lo)*v))/2
    deg=turn*(.07+.93*q);elev=pitch*(.34+.66*sin(u*pi))
    m.clock(f)
    if i==1:
        deg=-68+turn*q
        elev=16+14*sin(u*pi)
        ctr=Vector(ctr)+Vector((1.25*q,0,0))
    if i in (0,2):
        anchor=m.s.objects['Freefall • centre of mass' if i==0 else 'Walk • tracking path']
        ctr=anchor.matrix_world@Vector(ctr)
        width*=anchor.matrix_world.to_scale().x
    if i==3 and f<1325:
        fragment=m.s.objects["Porcelain • 1.4"].matrix_world.translation
        t=min(1,max(0,(1325-f)/3))
        ctr=Vector(ctr).lerp(fragment,t)
    if i==4:
        width=1.34+1.83*q
        ctr=Vector(ctr)+Vector((.75*q,0,-.006))
        deg=-9+32*q
    if i in (5,6,7,8):
        name={5:'Fold • heel',6:'Prismriver • chamber of the moon',7:'I • Zenith',8:'VII • Garden'}[i]
        obj=m.s.objects[name]
        world=obj.matrix_world
        size=world.to_scale().x
        ctr=world@Vector(ctr)
        width*=size
        if i==5:
            deg=-116+89*q
            elev=20+13*sin(u*pi)
    if i==9:
        ctr=m.s.objects['Orchard apple'].matrix_world.translation
        deg=42-141*q
    if i==10:
        tgt=m.s.objects['III • Raven'].matrix_world@Vector((.969,0,1.375))
        ctr=Vector(ctr).lerp(tgt,q)
        width+=.49*q
    if i==11:
        mat=m.s.objects['X • Shrine'].matrix_world
        ctr=mat@Vector((0,0,2.26-.49*q))
        width*=mat.to_scale().x*(1+.38*q)
    if i==12:
        mat=m.s.objects['Tea room'].matrix_world
        m.local=mat.inverted()
        target=mat.inverted()@m.s.objects['A drop of tea'].matrix_world.translation
        ctr=Vector(ctr).lerp(target,.62*q)
        deg=-34+93*q
        elev=11+19*q
        width=1.75-1.026*q
    if i==13:
        mat=m.s.objects['VI • Flight'].matrix_world
        m.local=mat.inverted()
        target=m.s.objects['Yoke • spine'].matrix_world.translation
        ctr=mat.inverted()@target
        deg=115+89*q
        width=3.06-.51*q
    if i>=14:
        anchor=m.s.objects[{14:'Patchouli • Root',15:'Reisen • Root',16:'Suika • Root',17:'Final catch'}[i]]
        mat=anchor.matrix_world.copy()
        # Remove distant stage translations and uniform scale, but retain
        # the performer’s changing orientation relative to the camera.
        if i!=17:
            from mathutils import Matrix
            size=abs(mat.to_scale().x)
            mat=Matrix.Translation(mat.translation)@Matrix.Scale(size,4)
        m.local=mat.inverted()
        if i==14:deg=-42+113*q
        if i==15:deg=-52+86*q
        if i==16:deg=4-112*q
        if i==17:deg=34-102*q
    path=Path('.cache/hd/%05d.png'%(round(2*f-1)))
    if '--test' in sys.argv and not path.exists():
        front=Image.new('RGB',(384,288),'#151923')
    else:front=Image.open(path).convert('RGB').resize((384,288),Image.Resampling.LANCZOS)
    hero=camera_panel(m,ctr,deg,elev,width)
    wire=camera_panel(m,ctr,deg-56,32,width*1.07,True).resize((384,288),Image.Resampling.LANCZOS)
    card=Image.new('RGB',(1344,850),'#10151f');d=ImageDraw.Draw(card)
    gold='#ffcc72';silver='#a8b2c0'
    label(d,(34,42),'BAD APPLE!!',28,gold,True)
    label(d,(238,43),'三维制作验证    /    V5',23,'#efefe9',True)
    label(d,(1307,43),f'{i+1:02d}  /  {len(segments):02d}',20,gold,mono=True,anchor='rm')
    card.paste(hero,(32,82));card.paste(front,(928,82));card.paste(wire,(928,442))
    label(d,(928,401),'成片画面',18,bold=True)
    label(d,(1311,402),f'F {round(f*2-1):05}    {(f-1)/30:06.2f} s',17,silver,mono=True,anchor='rm')
    label(d,(928,760),'另一机位  /  三角网格',18,bold=True)
    label(d,(1311,760),f'{m.inspected:,} tris',16,silver,mono=True,anchor='rm')
    label(d,(34,766),title,28,bold=True)
    label(d,(34,806),sub,17,silver)
    label(d,(895,767),'轨道相机',18,bold=True,anchor='rm')
    label(d,(895,806),f'YAW {deg:+06.1f}°    PITCH {elev:+05.1f}°',17,silver,mono=True,anchor='rm')
    d.line((928,805,1310,805),fill='#394250',width=3)
    d.line((928,805,929+int(380*u),805),fill=gold,width=3)
    return card
def main():
    test='--test' in sys.argv
    data=shots(['overture','scarlet','lunar','autumn','finale'])
    group=int(sys.argv[sys.argv.index('--group')+1]) if '--group' in sys.argv else None
    output=Path('output/3D_Verification.mp4' if group is None else f'.cache/proof-{group:02d}.mp4')
    tmp=output.with_suffix('.part.mp4')
    if not test:
        proc=subprocess.Popen(['.tools/ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1344x850','-r','30','-i','-','-threads','3','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',str(tmp)],stdin=subprocess.PIPE)
    for i,seg in enumerate(segments):
        if group is not None and i!=group:continue
        if test and '--part' in sys.argv and str(i) not in sys.argv[sys.argv.index('--part')+1:]:continue
        item=next(d for d in data if d['start']<=round(seg[2]*30)+1<=d['end'])
        m=load_shot(item,2,864,648)
        # The compositing streak parked off camera in the crystal shot is
        # a separate foreground element. It is not part of the wing assembly.
        # The cat entering the camera is foreground set dressing. Leave
        # the original plate intact but exclude it from the musicians' orbit.
        # Isolate these physical sets for the side view. Leave the
        # reference render and scene data untouched. Zero-area triangles
        # are skipped only in this pair of turntable views.
        m.inspected=len(m.idx)//3
        names={6:'Prismriver • chamber of the moon',7:'I • Zenith',8:'VII • Garden',10:'III • Raven',11:'X • Shrine',12:'Porcelain • proscenium',13:'VI • Flight',14:'Patchouli • Root',15:'Reisen • Root',16:'Suika • Root',17:'Final catch'}
        if i in names:
            target=m.s.objects[names[i]]
            j0=0
            for obj,(_,count,_) in zip(m.obs,m.count):
                head=obj
                while head and head!=target:head=head.parent
                if i==14 and obj.parent and obj.parent.name.startswith('Grimoire'):head=obj
                if not head and not (i==17 and obj.name.startswith(('Pedicel','Orchard','Five lobes','Five-lobed','Apple','Pome'))) and not (i==16 and obj.name.startswith(('Flask','Gourd','Cork'))):
                    m.idx[j0:j0+count*3]=0
                    m.inspected-=count
                j0+=count*3
        relay=m.s.objects.get('Relay • pickup')
        if relay:relay.scale=(0,0,0)
        for o in m.obs:
            if o.parent and o.parent.name.startswith('Moonbeam'):o.scale=(0,0,0)
        for j in ([49,98] if test else range(120)):
            im=make(i,seg,m,j/119)
            if test or j==49:im.save(f'review/orbit_{i}_{j}.jpg',quality=95)
            if not test:proc.stdin.write(im.tobytes())
        print('proof',i,flush=True)
    if not test:
        proc.stdin.close();assert proc.wait()==0
        tmp.replace(output)
if __name__=='__main__':main()
