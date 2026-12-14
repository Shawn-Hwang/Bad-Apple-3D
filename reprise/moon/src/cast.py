"""Articulated characters. All profiles and pattern pieces are in object space."""
from stage import *
from types import SimpleNamespace
from finish_mesh import turn as turned,lock as hair_lock

styles={
 'reimu':(.65,.53,'shrine','bow'),'marisa':(.62,.52,'puff','witch'),
 'patchouli':(1.05,.94,'bell','mob'),'remilia':(.335,.53,'puff','mob'),
 'sakuya':(.37,.50,'puff','ribbon'),'flandre':(.36,.46,'puff','mob'),
 'youmu':(.32,.48,'puff','ribbon'),'yuyuko':(.47,.96,'bell','cap'),
 'komachi':(.40,.72,'bare','none'),'mokou':(1.05,0,'long','none'),
 'eirin':(.91,.93,'puff','none'),'kaguya':(1.32,.95,'bell','none'),
 'aya':(.36,.5,'puff','none'),'suika':(1.15,.5,'bare','none'),
 'yukari':(1.06,.94,'bell','none'),'alice':(.4,.59,'puff','none'),
 'yuuka':(.37,.93,'puff','none'),'nitori':(.35,.45,'puff','none'),
 'elly':(.56,.88,'puff','none'),
}
def flounce(name,parent,rows,c,waves=16,depth=.055,fall=.008):
    vs=[];n=waves*8
    for j,row in enumerate(rows):
        z,w,d,*cc=row
        for i in range(n):
            a=tau*i/n;k=(1-j/len(rows))**1.7
            ripple=k*depth*(sin(a*waves+j*.12)+.36*cos(5*a)+.45*sin(3*a))
            vs.append((w*cos(a)*(1+ripple),d*sin(a)*(1+ripple)+(cc[0] if cc else 0),z+fall*k*(sin(waves*a)+.55*sin(a*4))))
    return bridge(name,parent,vs,n,c)

def bow(parent,c,p,size=1,r=(0,0,0),tails=False):
    knot=node('Butterfly',parent,p,r,size)
    ball('Sash • knot',knot,(0,0,0),(.086,.069,.082),c)
    for i in [-1,1]:
        # Variable section fabric loop along X.
        vs=[];n=34
        for u,w in [(0,.03),(.24,.102),(.51,.125),(.80,.132),(.96,.119),(1,.092)]:
            for j in range(n):
                a=j*tau/n
                f=.279*u+.039+.022*u*sin(a)+.005*u*sin(a*15)
                vs.append((i*f,.018*u+.062*(.48+.6*u)*cos(a)+.012*sin(3*a)*u,w*sin(a)+.054*u))
        bridge('Gathered loop',knot,vs,n,c)
        if tails:
            lathe('Ribbon tail',knot,[(-.23,.009,.009,i*.26,.01),(-.165,.083,.022,i*.19,0),(-.11,.076,.028,i*.15,0),(.04,.045,.026,0,.01)],c,14)
    return knot

def coiffure(a,nm,length,c):
    head=a.head
    rand=random.Random(sum(map(ord,nm)))
    q=rand.uniform
    # Rounded fringe dome, fine tapering tresses, distinct temporal locks.
    turned('Crown',head,[(-.035,.165,.115,0,.074),(.025,.201,.202,0,.013),(.08,.207,.211,0,.01),(.111,.201,.207,0,.01),(.135,.189,.197,0,.009),(.174,.159,.171,0,.012),(.205,.112,.121,0,.015),(.222,.074,.082,0,.014),(.23,.025,.031,0,.017)],c,64)
    for j in range(23):
        u=(j-11)/11;theta=u*1.48
        end=q(-.059,.018)-.068*abs(u)**4
        delta=q(-.16,.05)+u*.075
        rows=[]
        for f,rad,depth,wd in [(0,.153,.152,.038),(.34,.199,.201,.039),(.63,.205,.21,.032),(.85,.196,.203,.016),(1,.192+q(0,.028),.219+q(-.019,.022),.0007)]:
            az=theta+delta*f
            rows.append((.14*(1-f)+end*f,wd,wd*.7,rad*sin(az),.001-depth*cos(az)))
        hair_lock('Bangs',head,rows[::-1],c,j,theta,front=True)
    a.hair=node('Occipital • swing',head)
    # Full hair shell behind cranium. Stagger the tips around the nape.
    back=a.hair
    loose=nm in ('marisa','komachi','youmu','sakuya','remilia','flandre','aya','alice','nitori','yuuka')
    wind=.20 if nm=='marisa' else .018
    base=.225-length
    turned('Back • volume',back,[(base+.075,.132,.06,0,.146+wind),(.105-.61*length,.173,.091,0,.13+.45*wind),(-.035,.194,.115,0,.104),(.076,.194,.139,0,.074),(.158,.135,.121,0,.039)],c,48)
    for j in range(27):
        az=(j/26-.5)*3.48;dx=sin(az);dy=cos(az)
        e=q(.88,1.12)*length
        sx=q(-.048,.048);curl=q(.038,.114) if loose else q(-.012,.048)
        rows=[]
        for f,rad,wd in [(0,.134,.055),(.25,.168,.053),(.54,.175,.044),(.78,.172,.037),(.92,.165,.017),(1,.167,.0008)]:
            t=max(0,f-.60)*2.5
            x=dx*(rad+t*t*curl)+sx*f
            y=.062+.077*f+dy*(rad*.54+curl*t*t)+wind*f*f
            rows.append((.137-(e-.08)*f,wd,wd*.90,x,y))
        hair_lock('Layered tress',back,rows[::-1],c,j,az,loose)
    for i in [-1,1]:
        p=i*.17
        if nm=='reimu':
            tube('Trailing cord',a.body,[(i*.06,.09,.53),(i*.052,.157,.465),(i*.041,.267,.306),(i*.053,.318,.135),(i*.073,.374,-.05),(i*.058,.388,-.20)],[.024,.022,.024,.023,.019,.013],c)
            turned('Temple ribbon',head,[(-.35,.002,.002,p,-.116),(-.257,.024,.028,p,-.122),(-.248,.039,.031,p,-.123),(-.157,.026,.025,p,-.125),(-.151,.036,.035,p,-.125),(-.116,.035,.032,p,-.105),(.028,.043,.038,p,-.085)],c,20)
        if nm in ('flandre','komachi','nitori') and (nm!='flandre' or i==1):
            bow(head,c,(.175*i,.10,.024),.3,(0,35*i,0))
            for j in range(10):
                v=j*tau/10
                end=q(-.435,-.32)
                lathe('Side ponytail',head,[(end,.001,.001,i*(.32+.08*cos(v)),.095+.12*sin(v)),(-.244,.047,.039,i*(.271+.067*cos(v)),.105+.065*sin(v)),(-.115,.054,.05,i*(.29+.051*cos(v)),.102+.046*sin(v)),(.012,.028,.024,.17*i,.093)],c,9)
        if nm in ('marisa','sakuya','eirin'):
            for j in range(9):
                ball('Plait',head,(p+.013*sin(j*2),-.093+.007*j,-.135-.031*j),(.03-.001*j,.031,.034),c,n=10)
            bow(head,c,(p,-.078,-.392),.16)

def headdress(a,nm,h,c):
    a.hat=o=node('Headwear',a.head)
    if h=='bow':
        b=bow(o,c,(0,.106,.171),1,(0,-3,0),True);b.scale=(1.14,1.65,.91)
    elif h=='witch':
        flounce('Wide brim',o,[(.108,.48,.50),(.12,.50,.515),(.14,.492,.51),(.155,.262,.285),(.177,.225,.247)],c,7,.03,.019)
        lathe('Felt • bent crown',o,[(.135,.245,.238),(.205,.209,.211),(.29,.166,.176,0,.028),(.35,.143,.136,0,.086),(.382,.094,.094,0,.141),(.40,.022,.024,0,.178)],c)
        tube('Folded point',o,[(0,.137,.309),(.01,.239,.327),(.02,.312,.319),(.025,.405,.26),(.029,.504,.237)],[.089,.063,.046,.025,.001],c,20)
        bow(o,c,(.032,-.208,.187),.66,(5,5,0),True)
    elif h in ('mob','beret','cap'):
        flounce('Ruffled band',o,[(.015,.234,.254),(.043,.252,.269),(.067,.19,.197),(.095,.187,.197)],c,19,.055,.019)
        lathe('Soft cap',o,[(.058,.194,.208),(.105,.227,.234),(.164,.213,.214),(.217,.147,.148),(.235,.062,.067),(.239,.001,.001)],c)
        if nm=='patchouli':
            for i in (-1,1):bow(o,c,(i*.218,0,.073),.36,(0,55*i,0),True)
            tube('Crescent',o,[(0,-.232+.062*sin(x),.217+.052*cos(x)) for x in [j*.45 for j in range(12)]],[.003,.011,.014,.018,.019,.019,.02,.018,.016,.013,.011,.003],c)
        elif nm=='yuyuko':
            lathe('Peak',o,[(.06,.109,.043,0,-.2),(.128,.093,.039,0,-.212),(.274,.003,.005,0,-.164)],c,4)
        else:bow(o,c,(.194,.07,.125),.54,(0,-12,37),True)
    elif h=='ribbon':
        for j in range(-6,7):
            v=j*.23
            ball('Frill',o,(.20*sin(v),.015,.198*cos(v)),(.042,.061,.064),c,(0,degrees(v),0),n=10)
        if nm=='youmu':bow(o,c,(.109,.091,.19),.38,(0,-42,55))
    return o

def actor(name,c=None,hair=None,skirt=None,sleeve=None,hat=None,hairdresser=coiffure):
    nm=name.lower()
    hair,skirt,sleeve,hat=[v if v is not None else d for v,d in zip((hair,skirt,sleeve,hat),styles.get(nm,(.53,.56,'puff','none')))]
    a=SimpleNamespace()
    a.root=node(name+' • Root')
    a.body=node('Spine',a.root,(0,0,1))
    a.head=node('Head',a.body,(0,0,.815))
    a.skirt=node('Skirt • pivot',a.root,(0,0,1))
    turned('Bodice',a.body,[(-.11,.154,.127,0,.018),(-.055,.189,.138,0,.018),(.036,.185,.13),(.138,.146,.101),(.225,.136,.098),(.313,.147,.114,0,-.009),(.394,.176,.142,0,-.03),(.44,.184,.144,0,-.026),(.518,.199,.105),(.55,.188,.085),(.58,.087,.072)],c,24)
    lathe('Collar',a.body,[(.52,.11,.106),(.578,.083,.083),(.60,.107,.098),(.619,.108,.099)],c)
    rod('Neck',a.body,(0,0,.55),(0,.008,.745),.068,.065,c)
    # Anime profile. Horizontal sections around chin, lips, bridge, brow and crown.
    turned('Face',a.head,[(-.185,.018,.031,0,-.101),(-.176,.054,.062,0,-.081),(-.153,.095,.095,0,-.06),(-.139,.112,.109,0,-.044),(-.124,.126,.119,0,-.042),(-.116,.132,.124,0,-.04),(-.107,.141,.126,0,-.032),(-.088,.148,.138,0,-.024),(-.062,.156,.158,0,-.009),(-.03,.162,.161),(.021,.164,.174),(.086,.158,.166),(.139,.126,.14),(.18,.061,.084)],c,40)
    turned('Nose',a.head,[(-.091,.013,.009,0,-.155),(-.074,.023,.017,0,-.168),(-.068,.022,.018,0,-.169),(-.035,.021,.013,0,-.161),(.006,.015,.01,0,-.158)],c,28)
    for i in (-1,1):ball('Ear',a.head,(.158*i,0,-.065),(.024,.036,.054),c,n=12)
    hairdresser(a,nm,hair,c)
    headdress(a,nm,hat,c)
    if skirt>0:
        w=.37 if skirt<.6 else .446
        if nm=='patchouli':w=.31
        flounce('Dress • pleats',a.skirt,[(-skirt,w,w*.89),(-skirt+.042,.946*w,.841*w),(-.63*skirt,.794*w,.72*w),(-.21*skirt,.234,.189),(.033,.194,.152),(.125,.161,.121)],c,21,.054,.012)
        flounce('Petticoat',a.skirt,[(-skirt-.025,w*.98,w*.864),(-skirt+.013,w*.99,w*.871),(-skirt+.156,w*.67,w*.56)],c,28,.045,.009)
        lathe('Belt',a.skirt,[(.045,.192,.15),(.094,.179,.138),(.121,.164,.126)],c)
    if nm in ('reimu','marisa','sakuya','alice','flandre'):
        bow(a.body,c,(0,.135,.135),.64,(0,-5,0),True)
        bow(a.body,c,(0,-.134,.503),.35,(0,0,0),True)
    for name in ['arm','elbow','hand','finger','leg','knee','foot']:setattr(a,name,{})
    for i in [-1,1]:
        L='.L' if i==1 else '.R'
        a.arm[i]=u=node('Shoulder'+L,a.body,(.20*i,0,.53))
        a.elbow[i]=e=node('Elbow'+L,u,(0,0,-.33))
        a.hand[i]=w=node('Wrist'+L,e,(0,0,-.30))
        ball('Deltoid',u,(0,0,-.024),(.069,.075,.079),c)
        turned('Upper arm',u,[(-.338,.044,.049),(-.236,.049,.055),(-.09,.067,.069),(-.023,.068,.068)],c,24)
        ball('Elbow',e,(0,0,0),(.052,.053,.056),c,n=16)
        turned('Forearm',e,[(-.313,.029,.034),(-.25,.031,.035),(-.108,.049,.055),(-.062,.052,.057),(.007,.044,.049)],c,24)
        if sleeve in ('puff','bell','long'):
            flounce('Puffed silk',u,[(-.183,.069,.073),(-.153,.081,.081),(-.12,.102,.108),(-.052,.112,.114),(.024,.094,.098),(.064,.047,.046)],c,9)
            flounce('Sleeve cuff',u,[(-.2,.087,.085),(-.165,.073,.073),(-.149,.081,.078)],c,12)
        if sleeve=='shrine':
            turned('Detached sleeve',u,[(-.367,.085,.12,0,.016),(-.224,.078,.084),(-.172,.09,.092),(-.148,.105,.107),(-.143,.106,.112)],c,36)
        if sleeve in ('shrine','long','bell'):
            b={'shrine':.165,'long':.085,'bell':.192}[sleeve]
            flounce('Bell sleeve',e,[(-.332,b*.78,b*1.27,b*.30),(-.307,b*.8,b*1.28,b*.30),(-.15,b*.70,b*.94,b*.24),(-.041,.087,.127,.029),(.036,.083,.102,.018)],c,12,.024,.008)
        ball('Wrist',w,(0,0,-.002),(.031,.034,.036),c,n=18)
        turned('Palm',w,[(-.104,.016,.041),(-.089,.022,.048),(-.052,.026,.047),(-.028,.024,.037),(.009,.024,.031)],c,24)
        a.finger[i]=[]
        for k,(y,z,h) in enumerate([(-.031,-.033,.073),(-.034,-.092,.094),(-.011,-.097,.098),(.012,-.095,.09),(.034,-.088,.075)]):
            f=node(['Thumb','Index','Middle','Ring','Little'][k]+L,w,(-.007*i if not k else 0,y,z),(-29 if not k else (k-2)*3,0,0))
            a.finger[i].append(f)
            R=.016 if not k else .0118
            turned('Digit',f,[(-h,.003,.003,-i*.011,0),(-h+.007,R*.72,R*.68,-i*.009,0),(-h*.65,R*.83,R*.82,-i*.004,0),(-h*.45,R*.94,R*.92,-i*.001,0),(-h*.09,R,R),(.006,R*.9,R*.97)],c,14)
        a.leg[i]=l=node('Hip'+L,a.root,(i*.103,0,1))
        a.knee[i]=k=node('Knee'+L,l,(0,0,-.47))
        a.foot[i]=f=node('Ankle'+L,k,(0,0,-.44))
        turned('Thigh',l,[(-.49,.066,.063),(-.354,.075,.079),(-.122,.096,.116),(0,.088,.1)],c,26)
        ball('Patella',k,(0,-.006,0),.067,c,n=12)
        turned('Calf',k,[(-.454,.041,.041),(-.335,.044,.048),(-.179,.068,.068,0,.017),(-.095,.07,.074,0,.012),(.018,.06,.061)],c,24)
        if skirt==0:
            lathe('Trouser',l,[(-.51,.093,.098),(-.215,.108,.129),(-.085,.111,.126),(.055,.084,.119,-.024*i,0)],c,16)
            lathe('Gaiter',k,[(-.423,.064,.066),(-.387,.098,.107),(-.205,.111,.119),(.016,.095,.099)],c,16)
        lathe('Boot',f,[(-.088,.067,.138,0,-.068),(-.056,.071,.14,0,-.067),(-.017,.062,.094,0,-.033),(.039,.051,.051),(.081,.055,.055)],c,20)
    return a
