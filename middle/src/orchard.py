"""Carry the same 25x80 pome all the way from the palm into the skirt.
The studio in which the figure opens is scaled to the fruit, in metres.
No images or outlines are involved. All transforms are ordinary object keys.
"""
from stage import *
import stage
from metamorph import k,T,fold_curve
def export_take(group,note):
    s=stage.scene
    s['long_take_start'],s['long_take_end']=1,1090
    s['long_take_notes']=note
    for start,title in [(0,'Offering'),(12.2,'Updraft'),(14.8,'Night flight'),(26.7,'A seed'),(28.5,'Grimoire')]:
        s.timeline_markers.new(title,frame=frame(start))
    for left,right,name in group:
        s.name=name;s.frame_start=frame(left);s.frame_end=frame(right)-1
        stage.file='%04d_%s_%s.blend'%(s.frame_start,stage.seq,re.sub('[^A-Za-z0-9_-]+','_',name).strip('_')[:36])
        s.render.filepath='//../renders/'+stage.file[:-6]+'/'
        stage.active=True;stage.finish()
S=.0795
def orchard_shape(skin):
    # The top four sections grow the stalk. Shape keys are relative to
    # the sculpted calyx. During the first bite retain the far cheek.
    flesh=skin.shape_key_add(name='Orchard • unbitten',from_mix=False)
    cheek=skin.shape_key_add(name='First mouthful',from_mix=False)
    rings=[(-.059,.0003),(-.066,.018),(-.074,.034),(-.075,.043),
      (-.072,.052),(-.067,.059),(-.058,.066),(-.045,.073),(-.026,.079),
      (-.011,.082),(.004,.083),(.017,.083),(.031,.081),(.045,.076),
      (.056,.071),(.063,.065),(.067,.057),(.070,.047),(.068,.034),
      (.061,.021),(.055,.012),(.052,.0054),(.072,.005),(.088,.004),(.102,.0038)]
    for j,v in enumerate(flesh.data):
        row=j//80
        z,r=rings[row]
        az=tau*(j%80)/80
        rib=sin(5*az+z*4)
        radius=r*(1+.026*rib+.019*cos(az+.62))
        x=radius*cos(az)-.075*z
        y=radius*sin(az)+.006*exp(-((z-.082)/.016)**2)
        q=Vector((x/S,y/S,1+(z+rib*z*.038+sin(az)*r*.041)/S))
        v.co=q
        a0=(.5+.5*tanh(5*(sin(az+.21)-.27)))
        wa=exp(-((z-.004)/.051)**4)*a0
        delta=(skin.data.vertices[j].co-q)
        cheek.data[j].co=q+delta*(.024+.84*wa)
    fold_curve(flesh,[(499,1),(507,1),(511,0)])
    fold_curve(cheek,[(507,0),(511,1),(550,.96),(566,.75),(593,.46),(614,.22),(649,0)])
    skin['construction']='One shell from palm to stalk, airborne core and skirt. 25 rings, 80 vertices per ring.'
def connect():
    import scarlet
    sc=stage.scene
    original=sc.objects['Orchard apple']
    k0=node('Seed • in hand',original,(0,0,-S),(0,0,-85),S)
    sc.frame_set(790)
    origin=original.matrix_world.translation.copy()
    departure=sc.objects['Night • approach']
    base=departure.location.copy()
    castle=sc.objects['Scarlet mansion']
    k(castle,769,s=1.41);k(castle,780,s=0)
    for f,dx,dz in [(795,0,0),(799,.018,.008),(802,.213,.085),(807,.677,.497),(818,3.,1.5)]:
        k(departure,f,p=base+Vector((dx,0,dz)))
    early=stage.pivot
    travel=early.parent
    # The lens is one object. Author the second half in the scale of the
    # falling performer and convert its keys to the previous space.
    temporary=node('Seed • dolly coordinates')
    stage.pivot=temporary
    # Retain the old lens keys while planning the second half.
    lens=stage.camera
    stage.camera=node('Seed • optics',temporary,_data=bpy.data.cameras.new('Falling lens'))
    before=set(sc.objects)
    a=scarlet.library(inline=True)
    gravity=sc.objects['Freefall • centre of mass']
    waist=sc.objects['Tumble • waist']
    skin=sc.objects['Pome • continuous skirt lining']
    skin.data.materials[0]=mat(1)
    orchard_shape(skin)
    # Keep the hand attachment until release. F790 and F791 share a
    # tangent with the free-flight curve. Only the armature drives the
    # mesh afterwards, including the nominal F802 edit point.
    hold=skin.constraints.new('COPY_TRANSFORMS');hold.name='Hand to free flight';hold.target=k0
    for f,w in [(788,1),(790,1),(791,0)]:
        hold.influence=w;hold.keyframe_insert('influence',frame=f)
    gravity.animation_data_clear()
    gravity.scale=(S,)*3
    def fall(f):
        # Follow the acceleration until the magic eases off into a hover.
        t=(f-790)/30
        x=-.13*min(t,1.93)
        z=-1.89*t*t-.135*t if f<=805 else -(.54+2.025*(f-805)/30-.06*((f-805)/30)**2)
        return origin+Vector((x,.027*t,z-S))
    for f in (786,790,791,794,797,802,805,808,816,826,835,842,849,856,861,869):
        p=fall(f)
        k(gravity,f,p=p,lin=790<=f<842)
    for f,d in [(788,1.2),(790,.5),(793,-4),(796,-11),(800,-23),(801,-29),(802,-36),(804,-58),(806,-88),(811,-189),(816,-272),(820,-320)]:
        k(waist,f,r=(0,d,0),lin=(795<=f<=815))
    # Tuck the unused rig out of view while the fruit is on the hand.
    k(gravity,784,p=origin+Vector((28,0,-S)))
    k(gravity,785,p=fall(785))
    stage.pivot=early
    aux=stage.camera
    stage.camera=lens
    # Replace the end of the old tracking move, leaving the launch keys alone.
    for obj in (early,lens,lens.data):
        for curve in obj.animation_data.action.fcurves:
            for q in list(curve.keyframe_points)[::-1]:
                if q.co.x>790.01:curve.keyframe_points.remove(q,fast=True)
            curve.update()
    for f,x,z,h in [(791,.60,.62,.702),(793,.603,.709,.698),(795,.581,.803,.691),(797,.54,.843,.682),
            (798,.52,.826,.676),(799,.493,.802,.672),(800,.473,.767,.666),(801,.456,.721,.663),
            (802,.444,.666,.656),(803,.432,.615,.65),(805,.411,.53,.647),(807,.399,.48,.642),
            (810,.397,.423,.639),(814,.413,.371,.625),(817,.441,.332,7.68*S)]:
        sc.frame_set(f)
        q=waist.matrix_world.translation
        cam(T(f),q.x+(.5-x)*h*4/3,q.z+(z-.5)*h,h)
    for f in list(range(818,872))+sorted(set(round(q.co.x) for c in temporary.animation_data.action.fcurves for q in c.keyframe_points if q.co.x>=872)):
        sc.frame_set(f)
        q=temporary.matrix_world.translation
        cam(T(f),q.x,q.z,aux.data.ortho_scale*.75*S,linear=(818<=f<=859))
    for ob in (aux,temporary):bpy.data.objects.remove(ob,do_unlink=True)
    # The whole long take uses white models. Undo the early diagonal wipe
    # with the split control, then let it carry the cut to white alone.
    for f,v in [(1,1),(444,1),(445,0),(1091,0)]:invert(T(f),v)
    for c in stage.post.animation_data.action.fcurves:
        if c.data_path=='["split"]':
            for q in c.keyframe_points:
                if q.co.x==444:q.interpolation='CONSTANT'
    for f,txt in [(508,'Bite • near cheek'),(649,'Exposed calyx'),(790,'Transfer to tumble'),(802,'Continue spin'),(849,'Begin unfolding')]:
        sc.timeline_markers.new(txt,frame=f)
    sc.frame_set(1)
def build(group):
    import overture
    overture.opening()
    connect()
    stage.scene['shared_limits']=[1,1090]
    export_take(group,'A single shell passes through both palms, loses its flesh and unfurls from the falling centre into the dress.')
    stage.scene['long_take_start']=1
    stage.scene['long_take_end']=1090
