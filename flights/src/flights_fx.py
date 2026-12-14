"""Flight uses its own modelled star trails. Keep the body sharp."""
def trail(f,exposure):
    if 532<=f<750:return (.173,.18,.064) if 640<f<663 else (0,)
    if 750<=f<767:return (.136,.22,.09)
def defocus(f,blur):
    if 532<=f<778:return min(blur,.34)
    return blur if blur>=9 else min(blur,.34)+max(0,blur-1)*.13
