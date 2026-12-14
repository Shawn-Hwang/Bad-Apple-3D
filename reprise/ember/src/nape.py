"""Short layered coiffures for the two figures in the grove.
The head drives three spring groups. Each is pinned near the base
of the crown. No strand or shape comes from an input image."""
from stage import *
from overlap import sample_pose
from finish_mesh import inbetweens

def bob(a,fan):
    # Split the hanging layer into heavy nape, side panels and loose points.
    layers=[node('Nape • '+label,a.hair,(0,0,.047)) for label in ('inner','silk','flyaway')]
    for j,ob in enumerate(list(a.hair.children)):
        if ob.name.startswith('Layered'):
            for v in ob.data.vertices:
                z=v.co.z
                if z<0:
                    v.co.z*=.756 if fan else .963
                    v.co.x*=1+.038*min(1,-z/.17)
        if ob.name.startswith('Back • '):
            for v in ob.data.vertices:
                if v.co.z<0:v.co.z*=.81 if fan else .955
    # Short curling temple sections share the side-panel motion. All
    # sections have a round root, a swept shoulder and a tapered point.
    if fan:
        for side in (-1,1):
            for j in range(4):
                x=side*(.151+j*.007)
                y=-.021+.018*j
                end=-.164-.022*sin(1.26*j+side*.7)-.014*j/3
                tube('Front curl',layers[1],[(x*.9,y+.008,.009),(x,y,-.091),
                    (x*1.02,y-.004,-.152),(x*1.039,y+.002,end-.026),
                    (x*1.14,y+.009,end-.055)],[.033,.033,.027,.016,.0002],n=14)
    for j in range(25 if fan else 15):
        u=(j/12-1) if fan else (j/7-1)
        phi=u*1.77
        edge=abs(u)
        side=-1 if u<0 else 1
        # A shallow scallop to the cut, with long and short groups.
        h=(.215 if fan else .138)+.012*cos(5.65*u)+.006*sin(13*u)+.007*cos(47*u)
        if fan:h+=.006*edge**4
        centre=.079
        x0=.174*sin(phi);y0=centre+.111*cos(phi)
        x1=(.236 if fan else .199)*sin(phi);y1=centre+.149*cos(phi)
        curl=(.038 if fan else .009)*edge**3+.011*cos(j*2.412)
        rows=[]
        for t,r in [(0,.032),(.19,.038),(.47,.038),(.74,.036),(.884,.031),(.966,.021),(1,.00027)]:
            z=.013-t*(.06+h)
            x=lerp(x0,x1,t*t)+curl*t**6*side
            y=lerp(y0,y1,t**1.45)+.014*t**6
            rows.append((z,r,.91*r,x,y))
        lathe('Bell • contour',layers[j%2],inbetweens(rows[::-1]),n=12)
        if j%2==0 or edge>.74:
            y=y0+.002
            x=x0
            tube('Kiss curl',layers[2],[(x,y,-.032),(x*.97,y+.01,-.082),
                 (x*1.124,y+.025,-.034-h*.68),(x1,y1,-.038-h*.87),
                 (x1+side*(curl+.018),y1+.027,-.052-h+.021*sin(5.3*j))],
                 [.016,.021,.019,.012,.00021],n=10)
    # Integrate a light and two heavier bob lengths. Inertial displacement
    # is expressed in the rotating head frame before it drives the curls.
    last=2117 if fan else 1916
    path={};orient={}
    poscurves=[c for c in a.body.animation_data.action.fcurves if c.data_path=='location']
    for f in range(1741,last+1):
        body=Vector((0,0,1))
        for c in poscurves:body[c.array_index]=c.evaluate(f)
        turn=sample_pose(a.root,f).to_matrix()
        chest=sample_pose(a.body,f).to_matrix()
        orientation=turn@chest@sample_pose(a.head,f).to_matrix()
        orient[f]=orientation
        path[f]=turn@(body+chest@a.head.location)+orientation@Vector((0,.104,.026))
    for i,(rate,damping) in enumerate(((10.2,.58),(8.78,.51),(7.49,.47))):
        displacement=Vector((0,0,0));velocity=displacement.copy()
        for f,centre in path.items():
            acc=900*(path[min(last,f+1)]-2*centre+path[max(1741,f-1)])
            if f==1741 or f==last:acc*=0
            for _ in range(4):
                velocity-=(acc+displacement*rate*rate+velocity*(2*rate*damping))/120
                displacement+=velocity/120
            motion=orient[f].transposed()@displacement
            weight=1 if fan else .74
            pitch=weight*7*tanh(motion.y/.035)
            bank=-weight*10.9*tanh(motion.x/.032)
            key(layers[i],(f-1)/30,r=(pitch,bank,.28*bank))

def lerp(a,b,u):
    return a+(b-a)*u
