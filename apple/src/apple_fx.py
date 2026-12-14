"""Pose holds, sleeve follow-through and exposure arcs on the whip pan."""
def trail(f,length):
    if 223<=f<321 or 479<=f<528:return (0,)
    if 351.5<f<361.5:return (.116,.50,.34,.205,.10)
    if 458<f<478:return (.147,.48,.26,.115)
    if f>530:return (.123,.203,.095)
    return None
def defocus(f,r):
    return min(r,.215 if 225<f<327 or 480<f<530 else .40)
