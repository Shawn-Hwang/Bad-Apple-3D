"""Layout for the extra mesh inspection. Run inspect_pad8.py in Blender first."""
from PIL import Image, ImageDraw
from title import *
from pathlib import Path
col=[(160,'原片',pale),(528,'v8 正片',teal),(896,'上手  ·  掌侧',gold),(1264,'下手  ·  反向机位',gold)]
rows=[6277,6278,6281,6284,6285,6286]
canvas=Image.new('RGB',(1644,174+len(rows)*275+66),bg)
dr=ImageDraw.Draw(canvas)
add(dr,28,48,'双手回扣掌缘',36)
add(dr,1608,48,'BAD APPLE!!   /   08    +    METACARPAL CONTACT',19,sub,True,'rm')
dr.line((28,85,1610,85),'#3a4a5c',2)
for x,caption,c in col:
    dr.rounded_rectangle((x,113,x+4,141),2,c)
    add(dr,x+16,124,caption,22,c)
for i,f in enumerate(rows):
    d=2*f-1
    y=162+i*275
    add(dr,25,y+111,f'F{f}',25,teal if f==6278 else pale,True)
    add(dr,25,y+154,timecode(f/30),16,sub,True)
    for j,path in enumerate([f'.cache/ref/{f:04d}.png',f'renders/master/{d:05d}.png',f'.cache/pad/{f}-1-0.png',f'.cache/pad/{f}--1-2.png']):
        with Image.open(path) as im:canvas.paste(im.convert('RGB').resize((352,264),Image.Resampling.LANCZOS),(col[j][0],y))
for j,(name,c) in enumerate([('拇指','#eab73e'),('掌部','#e5c3aa'),('其余四指','#41969d')]):
    x=160+j*176;y=canvas.height-41
    dr.ellipse((x,y-8,x+16,y+8),c)
    add(dr,x+24,y-1,name,20)
add(dr,1610,y-1,'右侧仅显示手部网格，隐藏前臂及太极图层。',19,sub,False,'rm')
canvas.save('review/Contact_Palm.png')
canvas.resize((900,round(canvas.height*900/canvas.width)),Image.Resampling.LANCZOS).save('.cache/contact.jpg',quality=94)
