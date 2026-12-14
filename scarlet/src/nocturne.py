"""Twin fans of scalloped, bowed fabric, posed around the scapulae."""
from stage import *
from overlap import smooth

def surface(side):
    from scarlet import shell
    # Leading edge defined by cubic spans between the knuckles. Each
    # trailing cusp supports one rib. The short next-to-last rib creates
    # the small double notch just below the highest corner.
    def profile(x):
        spans=[(.021,.059,-.06),(.205,.062,.12),(.282,.06,-.096),
               (.368,.062,.24),(.493,.134,.725),(.576,.175,.43),
               (.627,.207,.41),(.691,.145,-.97),(.768,.068,-.81),
               (.868,-.025,-.74),(.972,-.116,-.68)]
        for (a,z,h),(b,z1,h1) in zip(spans,spans[1:]):
            if x<=b+1e-7:
                u=max(0,(x-a)/(b-a))
                return z+(z1-z)*u*u*(3-2*u)+u*(1-u)*(b-a)*((1-u)*h-u*h1)
        return -.109
    ribs=[(.06,.005,.002),(.343,-.095,.031),(.513,-.072,.025),
          (.614,-.056,.013),(.665,-.054,.022),(.761,-.078,.031),(.972,-.116,.036)]
    front=[];rear=[];lines=[]
    for index,((start,z,lift),(end,z1,_)) in enumerate(zip(ribs,ribs[1:])):
        n=16
        for k in range(1 if index else 0,n+1):
            u=k/n
            x=start+(end-start)*u
            top=profile(x)
            bottom=z+(z1-z)*u+lift*sin(pi*u)**.73
            lo=min(bottom,top-.0015)
            line=[];a=[];b=[]
            for j in range(13):
                v=j/12
                arch=.069*sin(pi*v)*min(1,(top-lo)/.2)
                curve=.052*x+.046*sin(x*3.1)+.018*sin(u*pi)*v
                forward=.023*sin(pi*v)*sin(x*4)
                tip=.008*abs(x-.615)
                s=side*(x+.014*v*sin(pi*x)+forward)
                t=curve+arch
                h=top+(lo-top)*v
                line.append((s,t,h))
                a.append((s,t-.009+tip,h));b.append((s,t+.009-tip,h))
            front.append(a);rear.append(b)
            if k==n:lines.append(line)
    return shell(front,rear),lines

def fan(a,i):
    armature=node('Rib • unfolding '+str(i),a.body,(.084*i,.106,.379))
    patch,ribs=surface(i)
    wing=mesh('Velvet • scalloped sail',armature,*patch)
    rod('Scapula • hinge',a.body,(.066*i,.059,.365),(.139*i,.116,.393),.042,.032)
    ball('Scapula • knuckle',armature,(.066*i,.034,.03),(.043,.047,.036),n=20)
    tube('Scapula • strut',armature,[(.04*i,.023,.034),(.134*i,.046,.035),
         (.20*i,.047,.039),(.269*i,.059,.046),(.344*i,.066,.05),(.417*i,.075,.069)],
         [.039,.031,.029,.024,.013,.003],n=16)
    tube('Crest • hooked tip',armature,[(.542*i,.073,.139),(.584*i,.069,.161),
         (.619*i,.069,.18),(.632*i,.076,.204),(.634*i,.081,.234)],
         [.018,.02,.022,.013,.00038],n=18)
    for row in ribs[:-1]:
        tube('Tension • rib',armature,row,[.007+.006*sin(pi*j/14) for j in range(13)],n=9)
    # The short toss of a wing is a bend of the membrane in local space.
    for part in armature.children:
        if part.type!='MESH' or not part.name.startswith(('Velvet','Crest','Tension')):continue
        part.shape_key_add(name='Arched')
        fold=part.shape_key_add(name='Tension in flight')
        for point in fold.data:
            x=abs(point.co.x)
            t=smooth((x-.248)/.702)
            point.co.y+=.097*t
            point.co.z-=.112*t
        for f,v in [(1090,.737),(1102,.099),(1114,.297),(1128,.105),(1138,.498),
                    (1152,.14),(1166,.39),(1178,.61),(1186,.282),(1198,.51),(1219,.36)]:
            fold.value=v
            fold.keyframe_insert('value',frame=f+i*1.42)
    return armature

def flutter(bats):
    for i,wing in bats:
        # First turn from the hand, then a softer counter-rotation behind
        # the head while both wrists take the weight of the cup.
        for f,u,v,z in [(1088,12,11,26),(1094,11,9,22),(1099,-6,6,18),
               (1102,-1,4,16),(1109,2,-1,15),(1114,-2,-3,14),
               (1122,2,5,11),(1134,4,-2,13),(1146,-4,3,17),
               (1155,2,-2,13),(1165,4,3,15),(1171,0,-6,19),
               (1178,-11,7,21),(1185,-7,21,10),(1190,-11,24,13),
               (1197,2,29,25),(1209,-7,29,21),(1221,-3,24,24)]:
            yaw=(z+3 if i<0 else z-1)*i
            if f<1114 and i==-1:
                yaw={1088:-26,1094:5,1099:31,1102:19,1109:-10}[f]
            pitch=(u if i<0 else v)*i
            key(wing,(f-1)/30,r=(.8*i,pitch,yaw))
        if i<0:
            for f,r in ((1096,38),(1105,2)):
                key(wing,(f-1)/30,r=(0,-3,r))
        for f,weight in [(1090,.28),(1095,.71),(1101,.98),(1114,1),(1163,1),(1178,.95),(1194,.972)]:
            key(wing,(f-1)/30,s=(.96*weight,1,.94*(.66+.34*weight)))
