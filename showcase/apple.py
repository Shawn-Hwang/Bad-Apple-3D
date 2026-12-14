from studio import *
def shot(m,f):
    walk='Walk • tracking path'

    carrier='Flight rig'
    apple='Orchard apple'
    skin='Pome • continuous skirt lining'
    gravity='Freefall • centre of mass'
    if 211<=f<367:
        t=ease(f,211,354)
        target=pos(m,"Head").lerp(pos(m,"Apple • centre"),.46+.54*ease(f,353,367))
        target.z-=.14*(1.-ease(f,349,364))
        return look(m,None,target,1.87-.74*sin(t*pi)+.18*ease(f,350,366),25+65*t,7+17*sin(t*pi))
    if 445<=f<532:
        t=ease(f,445,512)
        target=pos(m,"Apple • centre").lerp(pos(m,"Head"),.59*t)
        target.z-=.14*ease(f,508,532)
        return look(m,None,target,.79+.34*t+1.32*ease(f,507,532),36+37*t,7+13*sin(pi*t))
    if f<211:
        t=ease(f,1,211)
        return look(m,walk,(0,0,1.045+.04*t),3.37-.17*t,-37-84*t,11+9*sin(t*pi),[walk,skin])
    if f<445:
        t=ease(f,368,445)
        return look(m,None,pos(m,apple),.79-.37*t+.27*ease(f,438,445),-42-98*t,4+10*t,[skin,carrier] if f>=441 else [skin])
    if f<791:
        actors=[carrier,skin]
        t=ease(f,532,748)
        u=ease(f,747,773)
        v=ease(f,773,790)
        marisa='Marisa • Root'
        fruit=pos(m,skin,(0,0,1.15))
        centre=pos(m,marisa,(0,0,1.11)).lerp(pos(m,'Wrist.R.001').lerp(fruit,.42),u).lerp(fruit,v)
        anchor=obj(m,marisa).matrix_world.inverted_safe()@centre
        return look(m,marisa,anchor,4.19+.23*sin(pi*t)-3.39*u-.36*v,144-65*t-11*u-29*v,13+19*sin(pi*t)+13*u,actors,local=True)
    if f<919:
        t=ease(f,791,902)
        return look(m,gravity,(0,0,1.02),5.4-1.3*ease(f,791,810)-.67*t,-18-93*t,18+9*sin(pi*t),[gravity,carrier] if f<=799 else [gravity])
    t=ease(f,919,1090)
    return look(m,gravity,(0,0,1.26+.38*t),2.81-1.52*t,-108+95*t,18-15*t,[gravity])
