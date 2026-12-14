"""Inspection-only stills. The reference and previous film remain separate from all 3D stages."""
from pathlib import Path
import json,sys
from PIL import Image,ImageDraw,ImageOps
from title import *
groups=[
 ('正面起跳与前屈',[7485,7503,7513,7523,7531,7537,7541,7547,7551,7561]),
 ('抬腕轻抖和追焦',[9871,9909,9931,9943,9957,9975,9997,10047,10071,10097]),
 ('仰头时的双角',[9847,9879,9911,9929,9943,9953,9967,9979,9991,10017]),
 ('壶口最后一滴',[9989,10005,10025,10039,10049,10055,10059,10061,10065,10077]),
 ('跑动中伸手',[10611,10623,10635,10647,10663,10679,10699,10709,10717,10725]),
 ('侧脸与鼻梁',[11419,11439,11457,11483,11501,11523,11537,11557,11581,11613])]
def make(no,key,ids):
    w,h=240,180
    frame=Image.new('RGB',(1500,1162),bg)
    dr=ImageDraw.Draw(frame)
    add(dr,20,30,'Bad Apple!!',23,pale);add(dr,181,30,'V7',21,teal,True)
    add(dr,750,30,key,24,pale,False,'mm')
    add(dr,1476,30,'%02d / %02d'%(no,len(groups)),17,sub,True,'rm')
    for off in [15,755]:
        for j,(title,tone) in enumerate([('原片  ·  30',pale),('v6  ·  60',gold),('v7  ·  60',teal)]):
            add(dr,off+j*(w+4)+3,72,title,17,tone)
    for j,num in enumerate(ids):
        x=15+(j%2)*740;y=94+(j//2)*213
        for off,file in enumerate([Path('.cache/ref')/f'{(num+1)//2:04d}.png',Path('.cache/prior')/f'{num:05d}.png',Path('.cache/hd')/f'{num:05d}.png']):
            with Image.open(file) as im:
                im=im.convert('L')
                frame.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x+off*(w+4),y))
        t=(num-1)/60+.033
        add(dr,x+2,y+h+13,'F %05d'%num,14,teal,True)
        add(dr,x+726,y+h+13,timecode(t),14,sub,True,'rm')
    frame.save(f'review/Triptych_{no:02d}.jpg',quality=96,subsampling=0)
if __name__=='__main__':
    for i,(title,ids) in enumerate(groups,1):
        if not sys.argv[1:] or str(i) in sys.argv[1:]:make(i,title,ids)
