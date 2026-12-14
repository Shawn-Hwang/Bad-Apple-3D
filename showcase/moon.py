"""Second camera for the lunar sequence, F2356–4200.

Rails are authored in unscaled set coordinates. The performer at the tip
of the tablet, the theatre inside the moon, the steep courtyard and the
closing eye all have distinct local units. All geometry, including the
shapekeys at each handoff, comes from the saved animation at frame f.
"""
from studio import *

JUDGE = 'Court of judgement'
TABLET = 'Jade • uninterrupted loft'
PHOENIX = 'Phoenix • at tablet tip'
HISTORIES = 'Celestial centrifuge • full volume'
ORB = 'Harvest moon • cyclorama'
PALACE = 'Palace terrace'
TRIO = 'Prismriver • chamber of the moon'
CAST = ['Lyrica • Root', 'Suspended clavier', 'Merlin • Root','Lunasa • Root']
RELAY = ['Chen • Root', 'Ran • Root', 'Tewi • Root', 'Reisen • Root']
COURT = 'Courtyard'
LID = 'Eyelid cradle'

def rail(f, *path):
    """Monotone Hermite interpolation on the timing of each axis.
    Endpoints rest, intermediate poses carry their incoming velocity.
    """
    if f <= path[0][0]:return path[0][1:]
    if f >= path[-1][0]:return path[-1][1:]
    j=next(k for k in range(len(path)-1) if f<path[k+1][0])
    a,b=path[j:j+2]
    d=b[0]-a[0]
    u=(f-a[0])/d
    def slope(k,r):
        if not 0<k<len(path)-1:return 0
        x,y,z=path[k-1:k+2]
        left=(y[r]-x[r])/(y[0]-x[0])
        right=(z[r]-y[r])/(z[0]-y[0])
        return 2*left*right/(left+right) if left*right>0 else 0
    return tuple((1-u)**2*((1+2*u)*a[r]+d*u*slope(j,r))+
        u**2*((3-2*u)*b[r]-d*(1-u)*slope(j+1,r)) for r in range(1,len(a)))

def take(m,f,anchor,include,*poses,local=False,exclude=None):
    x,y,z,span,yaw,pitch=rail(f,*poses)
    return look(m,anchor,(x,y,z),span,yaw,pitch,
                include=include,exclude=exclude,local=local)

def verdict(m,f):
    # The tablet rises above the crown. Counterturn as it reverses and
    # look along the arm, then follow the solid tip into the next set.
    if f<2541:
        return take(m,f,JUDGE,JUDGE,
            (2350, .01,0,1.11,3.49,  56,18),
            (2396, .03,0,1.118,3.21,  18, 9),
            (2425, .02,.05,1.164,3.58,  33, 3),
            (2443, .03,.08,1.411,4.163,46,7),
            (2456, .04,.09,1.401,4.186,31, 9),
            (2476,-.03,.04,1.407,4.116, 1,18),
            (2492,-.27,-.24,1.247,3.537,-49,24),
            (2507,-.48,-.06,1.44,2.48,-40,14),
            (2529,-.66,-.11,1.633,1.69,-11,12),
            (2535,-.81,-.68,1.81,1.09, -5, 5),
            (2542,-.807,-1.42,2.028,.69, -3, 7))
    if f<2601:
        return take(m,f,PHOENIX,[PHOENIX,TABLET],
            (2542,0,0,1.166,3.59,-3,7),
            (2566,-.02,0,1.144,3.33,-44,19),
            (2605,-.199,0,1.46,2.39,-124,15))
    if f<2640:
        # A close hand view before and after ignition.
        return take(m,f,PHOENIX,PHOENIX,
            (2594,-.39,.14,1.398,1.50,-161,19),
            (2617,-.564,.218,1.314,.817,-153,27),
            (2644,-.634,.184,1.493,1.12,-134,23))
    return take(m,f,PHOENIX,PHOENIX,
            (2637,-.14,.095,1.47,2.72,-34,22),
            (2668,.018,.05,1.114,3.407,-12,13),
            (2694,.10,.04,1.249,3.649,36,11),
            (2728,0,-.05,1.539,4.408,17,21),
            (2764,0,-.08,1.539,4.795,-18,34))

def turning(m,f):
    pairs=[HISTORIES,HISTORIES+' • original cast','Umbra • tapering sickle']
    if f<2858:
        return take(m,f,'Lunar court',pairs,
            (2752,0,0,1.22,4.17,52,23),
            (2794,0,0,1.17,3.82,31,15),
            (2846,0,0,1.137,3.69,-19,7),
            (2862,0,0,1.466,2.21,-26,16))
    if f<2888:
        return take(m,f,'Lunar court',pairs,
            (2853,0,-.032,1.42,1.42,32,23),
            (2874,0,-.03,1.415,1.03,20,31),
            (2894,0,-.006,1.43,1.70,-21,24))
    return take(m,f,'Lunar court',pairs,
            (2882,0,0,1.13,3.63,-41,25),
            (2912,0,0,1.14,3.62,-35,23),
            (2931,0,0,1.106,4.039,-26,10),
            (2945,0,0,1.268,3.826,11,13),
            (2965,0,0,1.58,1.977,21,17))

def terrace(m,f):
    if f<3113:
        return take(m,f,PALACE,'Eirin • Root',
            (2956,1.25,0,1.04,3.22,-151,19),
            (2991,.442,0,1.083,3.05,-121,15),
            (3020,.056,0,1.23,2.88,-84,17),
            (3054,-.217,0,1.54,1.85,-38,22),
            (3094,-.22,0,1.535,1.947,-19,10),
            (3122,.035,0,1.484,2.37,23,3))
    if f<3279:
        # Preserve both actors on the terrace during the lateral truck.
        return take(m,f,PALACE,PALACE if f<3182 else "Kaguya • Root",
            (3107,.173,0,1.12,3.45,-31,16),
            (3130,-1.512,0,1.118,4.49,-56,10),
            (3143,-1.687,0,1.118,4.34,-59,8),
            (3156,-3.274,0,1.10,3.56,-41,16),
            (3197,-2.66,0,1.135,3.18,-52,12),
            (3244,-2.672,0,1.54,1.91,-107,7),
            (3285,-2.681,0,1.416,2.32,-148,22))
    # Keep the fingertip in profile. At the reveal, the moon is still
    # eight metres behind the hand. Near-zero azimuth re-aligns the pair.
    if f<3304:
        return take(m,f,PALACE,'Kaguya • Root',
            (3274,-2.534,0,1.454,1.95, 47,31),
            (3294,-2.482,.069,1.70,1.516, 18,25),
            (3304,-2.452,.114,1.759,1.328,-1,14))
    return take(m,f,PALACE,['Kaguya • Root',ORB],
            (3304,-2.452,.114,1.759,1.328,-1,14),
            (3317,-2.261,.152,1.926,2.415,-4,-1),
            (3326,-1.95,.569,2.23,2.826,-4.5,-1),
            (3328,-1.77,1.31,2.333,5.746,-6,1),
            (3330,-1.45,3.971,2.401,10.98,-9,4),
            (3334,-.121,10.71,3.031,22.6,-16,9))

def musicians(m,f):
    # Pull into each instrument from the ensemble, without the planar
    # projection duplicates that serve as shadows in the film.
    if f<3458:
        return take(m,f,TRIO,CAST,
            (3320,0,.23,1.128,5.16,62,29),
            (3362,0,.21,1.131,5.28,32,19),
            (3403,-.046,.17,1.196,5.31,-13,13),
            (3435,-.036,.09,1.181,5.19,-34,21),
            (3465,1.42,.046,1.39,2.34,-58,19))
    if f<3510:
        return take(m,f,TRIO,CAST[-1],
            (3453,1.413,-.101,1.496,2.45,49,21),
            (3484,1.462,-.161,1.593,2.098,14,39),
            (3519,1.404,-.096,1.521,2.24,-44,26))
    if f<3544:
        return take(m,f,TRIO,CAST[2],
            (3503,.09,.515,1.536,2.28,-59,12),
            (3549,.16,.51,1.532,2.26,34,34))
    return take(m,f,TRIO,CAST[:2],
        (3538,-1.461,-.103,1.36,2.32,-128,28),
        (3564,-1.542,-.117,1.421,2.392,-81,36),
        (3596,-1.436,-.167,1.467,2.286,-21,18))

def ears(m,f):
    # The four dancers enter at distinct depths. Fly past their successive
    # stations and follow the delayed ear arcs down to the last gesture.
    if f<3685:
        # As the next station becomes visible, narrow the yaw, then
        # widen again before the previous head fully clears the lens.
        group=RELAY[0:2] if f<3623 else RELAY[1:3] if f<3649 else RELAY[2:]
        return take(m,f,'Relay',group,
            (3583,.38,10.08,1.036,2.364,-47,12),
            (3597,0,10.08,1.713,1.747,-36,9),
            (3608,.01,10.02,1.712,1.96,-39,7),
            (3616,.00,8.548,1.632,3.12,-26,3),
            (3624,.00,6.766,1.787,1.946,-39,7),
            (3635,.00,6.654,1.737,1.955,-41,6),
            (3642,.00,5.128,1.636,3.036,-26,4),
            (3649,.00,3.508,1.693,2.056,-43,9),
            (3660,.00,3.21,1.649,2.021,-42,6),
            (3669,.00,1.733,1.663,3.288,-27,2),
            (3677,.00,.076,1.764,2.319,-54,7),
            (3688,.01,0,1.718,2.38,-52,11))
    return take(m,f,'Relay',[RELAY[-1],'Beam'],
        (3685,.01,0,1.72,2.393,-52,12),
        (3706,0,0,1.208,3.83,-68,18),
        (3733,0,0,1.212,3.93,-118,20),
        (3756,-.34,-.134,1.37,3.577,-157,11))

def wind(m,f):
    actor='Wind • Root'
    u=ease(f,3753,3774)
    h=pos(m,'Head.004')
    hand=pos(m,'Stroke • palm centre')
    a=pos(m,actor,(0,0,1.17))
    b=h.lerp(hand,.348)
    # Track the downward arc in profile, looking nearly edge-on at the
    # four fields behind her. Pull back and turn as the surfaces unfold.
    p=a.lerp(b,.19+.22*u)
    leaves=['Quadrant to leaf %d %d'%(x,z) for x in (-1,1) for z in (-1,1)]
    ray=['Stroke • illuminated trace','Stroke • released light','Stroke • recoil']
    cast=[actor]+ray if f<3772 else [actor]+ray+leaves if f<3812 else leaves
    x,y,z,span,yaw,pitch=rail(f,
            (3753,0,-1.86,1.47,3.94,-54,8),
            (3764,0,-1.86,1.47,3.61,-76,10),
            (3772,0,-1.86,1.38,3.63,-92,12),
            (3779,-.02,-1.04,1.23,4.81,-79,16),
            (3786,.08,-.49,1.21,5.36,-51,23),
            (3796,.063,-.14,1.285,4.51,-39,22),
            (3806,0,-.07,1.25,4.12,-15,16),
            (3814,0,-.13,1.209,4.32,16,12),
            (3831,0,-.429,.995,4.99,45,23))
    local=obj(m,'Wind').matrix_world.inverted_safe()@p
    return look(m,'Wind',local.lerp(Vector((x,y,z)),ease(f,3770,3783)),
                span,yaw,pitch,include=cast,local=True)

def gods(m,f):
    extras=['Shadow receiver.003','Pedestal']
    if f<3894:
        return take(m,f,COURT,'Attendant • Kanako',
            (3813,0,-.154,1.022,3.38,-128,29),
            (3846,0,-.142,1.049,3.175,-58,24),
            (3872,0,-.098,1.018,3.083,-28,17),
            (3902,0,-.143,1.306,2.48,9,8),local=True)
    if f<3944:
        return take(m,f,COURT,['Attendant • Kanako','Maple'],
            (3889,-.297,0,1.651,2.07,-64,9),
            (3917,-.35,-.072,1.669,1.64,-36,18),
            (3950,-.364,-.094,1.643,1.61,12,23),local=True)
    if f<4030:
        return take(m,f,COURT,COURT,
            (3937,-.853,-.712,1.34,3.96,37,21),
            (3966,-.404,-1.12,1.542,2.859,16,14),
            (3985,.14,-1.351,1.415,2.643,-1,8),
            (3991,.274,-.685,1.312,2.829,5,10),
            (3995,.218,.075,1.246,2.313,7,10),
            (3999,.017,.924,1.083,1.101,3,11),
            (4003,0,.941,.961,.849,-4,13),
            (4009,0,.941,.865,1.09,-17,16),
            (4021,0,.937,.955,2.356,-35,18),
            (4039,0,.938,1.141,3.26,-53,18),local=True,exclude=extras)
    if f<4182:
        return take(m,f,COURT,'Converging spindle • original cast',
            (4022,0,.928,1.171,3.226,-49,17),
            (4047,.454,.432,1.064,3.63,-18,9),
            (4075,.578,.461,1.073,3.761,-1,13),
            (4114,.527,.452,1.082,3.481,4,22),
            (4152,.472,.457,1.077,3.315,-11,24),
            (4182,.283,.546,1.169,3.178,-41,19),local=True)
    return take(m,f,LID,['Lid','Converging spindle'],
        (4182,0,2.03,-1.071,11.816,-41,19),
        (4191,0,4,0,15.31,11,11),
        (4200,0,4,0,6.50,63,24),local=True)

def shot(m,f):
    if f<2760:return verdict(m,f)
    if f<2960:return turning(m,f)
    if f<3325:return terrace(m,f)
    if f<3594:return musicians(m,f)
    if f<3753:return ears(m,f)
    if f<3826:return wind(m,f)
    return gods(m,f)
