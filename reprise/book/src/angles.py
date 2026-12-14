"""Optional inspection only, two independent cameras and clay ID colours.
Uses saved 3D geometry and skinning. Does not read any video or film frames."""
from pathlib import Path
import sys,os
sys.path.insert(0,os.path.abspath('src'))
from render import *
def track(t,keys):
    if t<=keys[0][0]:return keys[0][1:]
    if t>=keys[-1][0]:return keys[-1][1:]
    i=next(n-1 for n,k in enumerate(keys) if t<k[0])
    a,b=keys[i:i+2]
    dt=b[0]-a[0];u=(t-a[0])/dt
    def gradient(j,k):
        if j in (0,len(keys)-1):return 0.
        l,c,r=keys[j-1:j+2]
        h=(c[k]-l[k])/(c[0]-l[0]);q=(r[k]-c[k])/(r[0]-c[0])
        return 2*h*q/(h+q) if h*q>0 else 0.
    return tuple(x+(y-x)*u*u*(3-2*u)+u*(1-u)*dt*((1-u)*gradient(i,k)-u*gradient(i+1,k))
                 for k,(x,y) in enumerate(zip(a,b)) if k)

from mathutils import Vector
from math import radians,sin,cos
dest=Path('.cache/lab')
dest.mkdir(exist_ok=True,parents=True)
swatches=[
    ('#677689','#e2e8ef'), # fabric
    ('#233043','#738197'), # hair
    ('#ab7f6c','#fff1d7'), # skin
    ('#912c29','#ff8060'), # fruit
    ('#513730','#b4885f'), # wood
    ('#5c475a','#d8938d'), # ribbons
    ('#16212f','#52697d'), # hat
    ('#753c36','#d37164')] # lips
def rgb(s):return np.array(tuple(bytes.fromhex(s[1:])))
rampcol=np.zeros((256,256,3),'uint8')
for j,(shade,lit) in enumerate(swatches):
    for i in range(256):
        w=max(0,min(1,(i-45)/190))
        rampcol[j,i]=np.floor(rgb(shade)*(1-w)+rgb(lit)*w+.5)
rampcol[255,:]=(232,238,241)
def color(ob):
    n=ob.name
    if n.startswith(('Board','Spine • round binding')):return 3
    if n.startswith(('Silk •','Crescent')):return 4
    if n.startswith(('Bound finger','Heel','Knuckle','Face','Nose')):return 2
    if n.startswith(('Temple lock','Wisp')):return 1
    if n.startswith(('Soft cap','Pome •','Petticoat')):return 6
    if n.startswith(('Apple • stem','Birch','Binding','Shaft','Twine','Spur')):return 4
    if n.startswith(('Felt • ribbon','Taffeta','Gathered loop','Sash','Trailing cord','Ribbon','Temple ribbon','Obi','Grosgrain','Pin')):return 5
    if n.startswith(('Felt','Cuff • lip','Bodice','Belt','Dress')):return 6
    if n.startswith(('Crown','Fringe','Bangs','Layered','Back •','Hair •','Wind •','Trailing •','Tapered','Nape •')):return 1
    if n.startswith(('Neck','Profile','Ear','Thenar','Metacarpal','Elbow','Forearm','Upper arm','Deltoid','Hand','Index','Thumb','Gripping','Middle','Ring','Little','Palm','Carpus','Wrist','Digit')):return 2
    if n.startswith('Oral'):return 7
    if n.startswith('Stardust'):return 255
    return 0
def view(m,base,aim,span,angle,elev):
    u=radians(angle);v=radians(elev)
    delta=Vector((sin(u)*cos(v),-cos(u)*cos(v),sin(v)))*7
    matrix=(Matrix.Translation(aim+delta)@(-delta).to_track_quat('-Z','Y').to_matrix().to_4x4()).inverted()
    matrix=matrix@base.matrix_world.inverted()
    m.draw(matrix,span,0)
    tags=m.color.copy()
    m.draw(matrix,span,1)
    tags[m.depth < -199*m.w*m.aa/span]=255
    im=Image.fromarray(rampcol[tags,m.color]).resize((m.w,m.h),Image.Resampling.LANCZOS)
    return im
sample='--sample' in sys.argv
scene=shots(['scarlet'])[0]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('project/'+scene['file']),load_ui=False)
sc=bpy.context.scene
root=sc.objects['Patchouli • Root']
stage=sc.objects['Freefall • centre of mass']
anchor=next(o for o in root.children_recursive if o.name.startswith('Spine'))
visible=set(root.children_recursive)
for o in sc.objects:
    if o.type=='MESH' and o not in visible:o.hide_render=True
model=Model(720,540,2)
for i,ob in enumerate(model.obs):model.count[i,2]=color(ob)
tests=[1745,1777,1815,1849,1860,1885,1901,1929,1955,1987,2019,2055,2095,2129,2160,2176]
if sample:
    board=Image.new('RGB',(1448,8*276),'#202833')
for d in range(1745,2177):
    if sample and d not in tests:continue
    f=(d+1)/2
    model.clock(f)
    a,p,w=track(f,[(873,-24,7,3.05),(928,14,5,3.0),(951,27,6,3.05),
                    (998,-28,10,3.07),(1042,-68,7,3.0),(1088,-39,5,3.02)])
    b,t,s,x,y,z=track(f,[(873,104,15,1.24,.135,0,.325),
        (906,73,16,1.02,.17,-.033,.32),(937,37,18,.883,.21,-.041,.338),
        (958,49,7,.636,.206,-.118,.373),(992,76,6,.472,.216,-.167,.379),
        (1022,108,-4,.656,.209,-.095,.359),(1050,118,22,1.03,.172,-.013,.345),
        (1088,63,10,1.27,.142,.004,.325)])
    out=Image.new('RGB',(1440,540))
    out.paste(view(model,stage,Vector((0,0,1.044)),w,a,p))
    out.paste(view(model,anchor,Vector((x,y,z)),s,b,t),(720,0))
    if sample:
        j=tests.index(d)
        board.paste(out.resize((720,270),Image.Resampling.LANCZOS),((j//8)*724,(j%8)*276))
    else:out.save(dest/f'{d:05d}.png',compress_level=1)
if sample:board.save('review/angles0.jpg',quality=95)
