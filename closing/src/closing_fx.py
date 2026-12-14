"""Expose short, discrete geometrical echoes, leaving the lead silhouette sharp."""
def defocus(f,blur):
    if 5550<=f<=5659:return 0.
    # Preserve flat field changes. Never use a focus pull for fast movement.
    return min(blur,.23)

def trail(f,shutter):
    if 6272<=f<6283:return (.235,.36,.195,.087)
    if 6283<=f<6286:return (.185,.245,.115)
    if 6286<=f<6302:return (.165,.121)
    if 6302<=f<6321:return (.187,.151,.072)
    if 4436<=f<4476:return (0,)
    if 4477<=f<4511:return (.29,.27,.155,.069)
    if 4541<=f<4556:return (.38,.27,.13,.052)
    if 4556<=f<4564:return (.21,.16)
    if 4564<=f<4578 or 4590<=f<4607:return (.163,.263,.124)
    if 4784<=f<4798:return (.21,.19,.08,.021)
    if 4798<=f<4830:return (.173,.19,.068)
    if 4958<=f<5044:return (0,)
    # Keep direct light on the runner. Stronger echoes only at the
    # fast crossings of the hands, fading before the open palm.
    if 5327<f<5379:
        # A rising elbow leaves a longer train than an open hand.
        # During the whip the knuckles lead across the white field.
        def rise(a,b):
            t=min(1.,max(0.,(f-a)/(b-a)))
            return t*t*(3-2*t)
        def pulse(a,b,c,d):return rise(a,b)*(1-rise(c,d))
        v=max(.34*pulse(5327,5328,5329,5332),pulse(5331,5334,5337,5339),
              .77*pulse(5338,5341,5344,5347),.9*pulse(5344,5346,5348,5350),
              .92*pulse(5351,5354,5358,5359),.61*pulse(5361,5363,5373,5379))
        if v<.02:return (0,)
        return (.136+.043*v,.64*v,.43*v,.25*v,.117*v)
    if 5267<f<=5327:
        def smooth(a,b):
            t=min(1.,max(0.,(f-a)/(b-a)))
            return t*t*(3-2*t)
        rapid=max(smooth(5281,5286)*(1-smooth(5290,5295)),
                  smooth(5297,5302)*(1-smooth(5304,5308)),
                  smooth(5308,5311)*(1-smooth(5315,5319)),.73*smooth(5317,5321)*(1-smooth(5323,5328)))
        base=smooth(5267,5273)*(1-smooth(5323,5336))
        if rapid<.01:return (.211,.248*base,.102*base)
        return (.174+.023*rapid,.248*base+.404*rapid,.102*base+.315*rapid,.247*rapid,.11*rapid)
    if 5594<=f<5603:return (.243,.23,.088)
    if 5609<=f<5615:return (.26,.272,.13,.046)
    if 5577<=f<5654:return (0,)
    if 5654<=f<5677:return (.23,.168,.057)
    if 5690<=f<5712:return (.24,.2,.093,.046)

    if 6389<=f<6405:return (0,)
    if 6469<=f<6474:
        u=max(0,min((f-6469)*1.3,1,(6474-f)*.5))
        return (.168,.37*u,.24*u,.15*u,.073*u)
    if 6106<=f<6130:return (0,)
    if 6130<=f<6147:return (.238,.193,.069,.022)
    if 6147<=f<6171:return (0,)
    if 6171<=f<6188:return (.245,.163,.077)
    if 6188<=f<6250:return (0,)
    if 6250<=f<6264:return (.153,.128,.057)

def polarity(f,bright):
    # The final dark hand and fruit use a white studio inside a dark world.
    # The lead silhouette must be opaque even as the cuff moves rapidly up.
    return False if f>=6465 else bright
