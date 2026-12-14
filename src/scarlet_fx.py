"""Scene-specific multiple exposures. Body and prop are sampled in 3D."""
from arc_light import halo

def layer(m,f,raw):
    if 1712<=f<1741:
        return halo(m,raw,negative=True)
    return raw

def trail(f,shutter):
    if 1318<=f<1321:return (.114,.31,.12)
    if 1321<=f<1373:return (.177,.54,.33,.17)
    if 1471<=f<1473.5:return (.064,.267,.132,.06)
    if 1473.5<=f<1475:return (.151,.5,.352,.206)
    if 1475<=f<=1480.5:return (.138,.453,.267,.151)
    return None
