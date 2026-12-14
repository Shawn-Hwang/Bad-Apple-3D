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
    if n.startswith('Enamel • inner seam'):return 1
    if n.startswith(('Porcelain','Starlight','Gleam','Smile','Enamel','Cup','Tea •')):return 3
    if n.startswith(('Lace','Picot','Apron','Crest • gathered','Mob cap','Hairband')):return 0
    if n.startswith(('Velvet','Rib','Tension','Crest • hooked','Prism •','Scapula','Arc','Socket','Crystal','Clasp')):return 5
    if n.startswith(('Loop','Facets')):return 3
    if n.startswith(('Silk lock','Strand •','Back •','Wisp')):return 1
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
    if base:matrix=matrix@base.matrix_world.inverted()
    m.draw(matrix,span,0)
    tags=m.color.copy()
    m.draw(matrix,span,1)
    tags[m.depth < -199*m.w*m.aa/span]=255
    im=Image.fromarray(rampcol[tags,m.color]).resize((m.w,m.h),Image.Resampling.LANCZOS)
    return im
def front_and_back(m,f):
    root=sc.objects['Remilia • Root']
    # Front three-quarter view of the fingers, then the turned cheek.
    d=track(f,[(1117,-41,15,1.77,0,-.154,1.515),
               (1142,-24,13,1.676,0,-.174,1.564),
               (1176,23,16,1.57,0,-.214,1.598),
               (1198,63,8,1.34,0,-.259,1.69),
               (1216,72,3,1.414,0,-.221,1.676),
               (1225,54,8,1.951,0,-.225,1.457)])
    e=track(f,[(1117,-130,16,2.66,0,.141,1.341),
               (1153,-174,9,2.76,0,.15,1.403),
               (1184,-211,12,2.62,0,.136,1.397),
               (1225,-253,21,2.403,0,.096,1.309)])
    return local(m,root,d),local(m,root,e)

def local(m,root,d):
    a,t,w,x,y,z=d
    return view(m,root,Vector((x,y,z)),w,a,t)

def world(m,p,d):
    a,t,w=d
    return view(m,None,p,w,a,t)

def blossom(m,f):
    panel=sc.objects['Porcelain • 1.4']
    p=panel.matrix_world.translation
    g,=track(f,[(1315,0),(1323,1)])
    p=p.lerp(Vector((0,0,1.478)),g)
    a=track(f,[(1291,-24,21,1.566),(1310,2,26,1.65),(1321,21,24,1.525),
               (1326,29,21,2.445),(1335,45,19,3.03),(1344,56,17,3.195),
               (1369,86,11,3.178)])
    b=track(f,[(1291,-82,60,1.623),(1310,-54,68,1.557),(1321,-33,61,1.795),
               (1326,-22,63,2.525),(1336,-14,69,2.841),(1354,5,72,2.961),
               (1369,21,49,2.542)])
    z,=track(f,[(1323,0),(1334,.352),(1345,.426)])
    return world(m,p-Vector((0,0,z)),a),world(m,p-Vector((0,0,z*.541)),b)

def sweep(m,f):
    # Follow the same glint as it crosses to the next set.
    arc=sc.objects['Starlight • bending spar']
    p=arc.matrix_world.translation
    t,u=track(f,[(1475,0,0),(1477,.32,.22),(1481,1,1)])
    a=track(f,[(1378,-38,6,2.586),(1400,-54,9,2.414),(1425,-29,17,2.479),
             (1444,-16,21,2.314),(1471,-7,13,2.565),(1475,-9,16,3.216),(1478,-3,15,4.178),
             (1482,-11,9,1.753),(1498,-33,10,.873)])
    b=track(f,[(1378,33,39,2.011),(1400,24,56,1.889),(1425,1,63,1.86),
             (1444,-12,64,1.867),(1471,-38,53,1.933),(1475,-42,33,3.167),(1478,-45,29,3.985),
             (1482,-52,62,1.657),(1498,-69,67,.937)])
    return world(m,Vector((0,-.17,1.367)).lerp(p+Vector((-.097,0,0)),t),a),world(m,Vector((0,-.171,1.512)).lerp(p+Vector((-.107,0,0)),u),b)

def smile(m,f):
    root=sc.objects['Flandre • Root']
    d=track(f,[(1573,66,7,1.452,0,0,1.638),(1590,29,4,1.567,0,-.066,1.615),
              (1607,-22,13,2.048,0,-.05,1.418),(1648,18,11,2.002,0,0,1.422),
              (1668,36,8,1.424,0,-.042,1.625),(1699,-7,1,.849,0,-.141,1.823)])
    e=track(f,[(1573,143,13,2.381,0,.145,1.409),(1590,171,11,2.798,0,.12,1.443),
             (1622,196,15,2.817,0,.1,1.423),(1652,209,18,2.329,0,.144,1.431),
             (1681,195,15,1.718,0,.173,1.471),(1699,172,18,1.532,0,.18,1.485)])
    return local(m,root,d),local(m,root,e)

scenes=[
   (2233,2448,front_and_back,['Remilia • Root','Released porcelain'],
      [1117,1130,1150,1166,1179,1191,1199,1208,1217,1224]),
   (2581,2736,blossom,['Porcelain • 1.4','Sakuya • Root'],
      [1291,1303,1314,1319,1321,1323,1325,1328,1331,1338,1342,1354,1361,1368]),
   (2755,2994,sweep,['Sakuya • Root','Starlight • bending spar'],
      [1378,1388,1394,1401,1406,1412,1421,1432,1438,1444,1450,1469,1471,1472,1473,1475,1477,1481,1486,1497]),
   (3145,3396,smile,['Flandre • Root','Starlight • bending spar'],
      [1573,1580,1588,1595,1603,1610,1620,1628,1640,1652,1664,1677,1686,1698])]
def main():
    global sc
    ap=argparse.ArgumentParser()
    ap.add_argument('--sample',action='store_true')
    ap.add_argument('--only',type=int,default=0)
    ap.add_argument('--tag',default='clay')
    ap.add_argument('--skip',action='store_true')
    opt=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    scene=shots(['scarlet'])[0]
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath('project/'+scene['file']),load_ui=False)
    sc=bpy.context.scene
    for j,(start,end,schedule,targets,tests) in enumerate(scenes):
        if opt.only and opt.only!=j+1:continue
        visible=set()
        for n in targets:
            obj=sc.objects[n]
            visible.add(obj)
            visible.update(obj.children_recursive)
        for o in sc.objects:
            if o.type=='MESH':o.hide_render=o not in visible
        model=Model(720,540,2)
        for i,ob in enumerate(model.obs):
            model.count[i,2]=color(ob)
        if opt.sample:board=Image.new('RGB',(3*514,194*((len(tests)+2)//3)),'#141f30')
        for d in range(start,end+1):
            if opt.skip and not opt.sample and (dest/f'{d:05}.png').exists():continue
            f=(d+1)/2
            if opt.sample and f not in tests:continue
            model.clock(f)
            a,b=schedule(model,f)
            out=Image.new('RGB',(1440,540));out.paste(a);out.paste(b,(720,0))
            if opt.sample:
                z=tests.index(f)
                board.paste(out.resize((508,190),Image.Resampling.LANCZOS),((z%3)*514,(z//3)*194))
            else:out.save(dest/f'{d:05}.png',compress_level=1)
        if opt.sample:board.save('review/'+opt.tag+str(j+1)+'.jpg',quality=95)
        print(f'Clay {schedule.__name__}  {start}–{end}',flush=True)
if __name__=='__main__':main()
