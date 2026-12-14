from PIL import Image, ImageDraw,ImageFont
from pathlib import Path
native=max(Path('.cache').glob('native-*/only'),key=lambda p:p.stat().st_mtime)
shots=sorted(native.glob('F*.png'),key=lambda f:int(f.stem[1:]))
assert len(shots)==40
panel=Image.new('RGB',(1320,8*222+52),'#10151f')
d=ImageDraw.Draw(panel)
d.text((14,10),'BAD APPLE!!   /   V5      •      BLENDER CYCLES    /    40 SCENES',fill='#ffcc72',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',20))
for i,p in enumerate(shots):
 x=i%5*262+6;y=i//5*222+48
 panel.paste(Image.open(p).convert('RGB').resize((256,192)),(x,y))
 d.text((x+1,y+195),f'{i+1:02}    {p.stem}',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',14),fill='#abbccf')
panel.save('review/native_sample.jpg',quality=95)
