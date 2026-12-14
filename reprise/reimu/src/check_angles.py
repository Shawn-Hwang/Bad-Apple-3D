"""Render two full-body cameras from the saved .blend and audit contacts."""
from pathlib import Path
import os,sys,json
sys.path.insert(0,os.path.abspath('src'))
from render import *
from mathutils import Vector
from math import sin,cos,pi,radians
from PIL import ImageOps
out=Path('.cache/angle');out.mkdir(exist_ok=True,parents=True)
m=load_shot(shots(['reimu'])[0],3,400,600)
sc=m.s
feet=[sc.objects['Ankle.'+i] for i in 'RL']
results=[]
def view(azimuth,tilt,cy,sc):
    aim=Vector((0,cy,1.025))
    a=radians(azimuth)
    delta=Vector((sin(a),-cos(a),sin(radians(tilt))))*12
    M=(Matrix.Translation(aim+delta)@(-delta).to_track_quat('-Z','Y').to_matrix().to_4x4()).inverted()
    span=1.584
    scene=m.draw(M,span,1)
    # Keep surface coverage separate from the shading, including white highlights.
    mask=Image.fromarray(((m.depth>-1e5).astype(np.uint8))*255).resize((400,600),Image.Resampling.BOX)
    clay=ImageOps.colorize(Image.fromarray(scene),'#202a34','#fffdf9',mid='#949da5',midpoint=139)
    def point(v):
        x,y,z=M@Vector(v)
        return (round(200+400*x/span),round(300-400*y/span))
    plate=Image.new('RGB',(400,600),'#edf0f2')
    dr=ImageDraw.Draw(plate)
    for z in range(26,556,16):dr.line((200,z,200,z+7),'#b7c4cc')
    for i in range(-13,14):
        c='#becad0' if i==0 else '#d7e0e4'
        dr.line([point((i*.2,cy+k,0)) for k in [-4,4]],fill=c)
        dr.line([point((k,i*.2,0)) for k in [-4,4]],fill=c)
    sh=Image.new('L',(400,600),0)
    d=ImageDraw.Draw(sh)
    for foot in feet:
        p=foot.matrix_world@Vector((0,-.076,-.088))
        x,y=point((p.x,p.y,0))
        d.ellipse((x-33,y-4,x+33,y+4),fill=round(100*max(.04,1-p.z*11)))
    plate.paste((39,55,65),(0,0,400,600),sh.filter(ImageFilter.GaussianBlur(4)))
    plate.paste(clay,(0,0),mask)
    return plate

for d in range(420):
    m.clock(1+d/2)
    cy=sc.objects['Walk • tracking path'].location.y
    page=Image.new('RGB',(800,600))
    page.paste(view(0,5,cy,sc))
    page.paste(view(57-14*cos(pi*d/419),10,cy,sc),(400,0))
    page.save(out/f'{d+1:05d}.png',compress_level=1)
    row=[]
    for foot in feet:
        M=foot.matrix_world
        ball=M@Vector((0,-.206,-.088));heel=M@Vector((0,.07,-.088))
        row.append([*ball,heel.z])
    results.append(row)
    if d%60==0:print('Checked',d+1,flush=True)
data=np.array(results)
checks={'length':len(data),'meshes':len(m.obs),'triangles':int(m.count[:,1].sum()),'max_ground_distance_mm':float(abs(data[:,:,2].min(axis=1)).max()*1000),'deepest_penetration_mm':float(max(-data[:,:,2:].min(),0)*1000)}
for i in (0,1):
    a=data[:,i]
    pinned=(abs(a[1:,2])<1.e-6)&(abs(a[:-1,2])<1.e-6)
    xy=np.linalg.norm(np.diff(a[:,:2],axis=0),axis=1)
    checks['max_toe_motion_mm_per_frame_'+'RL'[i]]=float(xy[pinned].max()*1000)
checks['audio_bytes']=sc.sequence_editor.strips[0].sound.packed_file.size
Path('review/contact.json').write_text(json.dumps(checks,indent=2))
print(checks)
