from studio import *
def shot(m,f):
    ink='XI • Ink'
    if f<6299:
        pair=['Reimu • Root','Marisa • Root']
        t=ease(f,6106,6186)
        z=ease(f,6230,6290)
        # Keep the actors in the same group, while turning around the base plane.
        if f<6171:
            p=ease(f,6106,6139)
            q=ease(f,6145,6171)
            return look(m,ink,(0,-.02,.11-.18*p),6.42-1.45*p+3.00*q,55-74*t,10+6*t,pair,local=True)
        settle=ease(f,6241,6284)
        reach=ease(f,6261,6286)
        aim=(0,0,.038*sin(pi*settle))
        w=lerp(7.97-4.75*z,1.42,settle)
        w=lerp(w,.636,reach)
        align=ease(f,6272,6285)
        if f>=6286:pair+=['Turning seal']
        w+=.109*ease(f,6288,6299)
        yaw=lerp(55-74*t+38*ease(f,6200,6289),5,settle)
        tilt=lerp(16-13*z,1.8,settle)
        return look(m,ink,aim,w,yaw*(1-align),tilt*(1-align),pair,local=True)
    if f<6408:
        t=ease(f,6299,6407)
        return look(m,'Printing plane',(0,.30,0),2.98+2.03*ease(f,6299,6316),18*ease(f,6299,6316)+38*sin(pi*t),7*ease(f,6299,6316)+12*t,'Turning seal',local=True)
    if f<6454:
        t=ease(f,6408,6454)
        p=pos(m,'Departure',(0,0,1.06))
        anchor=obj(m,'Release').matrix_world.inverted_safe()@p
        pt=Vector((.26,0,0)).lerp(anchor,ease(f,6408,6424))
        width=.71+(.32+.025*t)*ease(f,6411,6423)+1.12*ease(f,6430,6454)
        return look(m,'Release',pt,width,18-56*t,18-5*t,['Seed of light','Departure'],local=True)
    t=ease(f,6454,6490)
    p=obj(m,'Final catch').matrix_world.inverted_safe()@pos(m,'Orchard apple')
    pt=p.lerp(Vector((0,0,1.11)),ease(f,6472,6532))
    s=ease(f,6488,6573)
    return look(m,'Final catch',pt,1.02+2.37*ease(f,6472,6524),-31+60*t-125*s,13+8*sin(pi*s),['Orchard apple','Final catch'],local=True)
