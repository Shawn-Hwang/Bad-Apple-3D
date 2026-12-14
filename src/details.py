"""Magnified inspection only. Each row displays the same window in all three movies."""
from pathlib import Path
from PIL import Image, ImageDraw
from title import timecode,bg,sub,gold,pale,teal,add
import sys
def rows(frames,labels):
    return [(d,256,192,512,'F '+str((d+1)//2)+('.5' if d%2==0 else ''),label) for d,label in zip(frames,labels)]
cases=[
 ('01_gourd','葫芦 · 收小翻腕与提拉',rows([9913,9935,9947,9959,9971,9983,9997,10031],
    ['离唇','提稳','轻抬','回落','再抬','收势','缓慢翻腕','壶口挂珠'])),
 ('02_bead','挂滴 · 从末端到空中',rows([11735,11747,11755,11759,11761,11762,11763,11767],
    ['靠近','汇聚','下垂','拉伸','细颈','最后连接','脱离','下落'])),
 ('03_hands','拇指回扣掌缘 · 四指在圈外弯曲',rows([12553,12555,12559,12563,12567,12569,12571,12573,12575,12583],
    ['拇指松开','五指舒展','掌根接近','四指下弯','保留开口','指腹抵掌缘','三角空隙','两手相叠','开始转圆','圆弧延展'])),
 ('04_seal','太极 · 逐渐转圆，外圈沿切线展开',rows([12587,12595,12601,12605,12609,12615,12621,12633],
    ['负形变圆','指隙收圆','外圈展开','边缘相切','左上白区','转向','旋转','加速']))]
def card(slug,label,rows):
    w=384;h=288;x0=215
    sheet=Image.new('RGB',(1408,112+len(rows)*(h+12)+20),bg)
    dr=ImageDraw.Draw(sheet)
    add(dr,25,33,'Bad Apple!!',25,pale)
    add(dr,x0,33,'v8',22,teal,True)
    add(dr,1390,33,label,25,pale,False,'rm')
    dr.line((24,61,1387,61),fill='#34495e',width=1)
    add(dr,25,87,'局部对照',19,sub)
    for j,(name,c) in enumerate([('原片  /  30 fps',pale),('v7  /  60 fps',gold),('v8  /  60 fps',teal)]):
        add(dr,x0+j*(w+8),87,name,18,c)
    for i,(d,u,v,span,action,note) in enumerate(rows):
        y=112+i*(h+12)
        add(dr,25,y+48,action,22,pale)
        add(dr,25,y+84,note,17,sub)
        add(dr,25,y+157,f'60 Hz  {d:05d}',19,teal,True)
        t=(d-1)/60+.033
        add(dr,25,y+189,timecode(t),16,sub,True)
        for j,path in enumerate((Path('.cache/ref/%04d.png'%((d+1)//2)),Path('../v7/renders/master/%05d.png'%d),Path('renders/master/%05d.png'%d))):
            with Image.open(path) as im:
                q=im.width/512
                assert u-span/2>=0 and v-span*h/w/2>=0 and u+span/2<=512 and v+span*h/w/2<=384,(slug,d)
                crop=(q*(u-span/2),q*(v-span*h/w/2),q*(u+span/2),q*(v+span*h/w/2))
                view=im.convert('L').resize((w,h),Image.Resampling.LANCZOS,box=crop)
                sheet.paste(view,(x0+j*(w+8),y))
    sheet.save('review/Detail_'+slug+'.png')
for i,(slug,label,rows) in enumerate(cases):
    if len(sys.argv)<2 or slug in sys.argv:card(slug,label,rows)
