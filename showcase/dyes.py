import numpy as np
swatches=[
 ('#677689','#e2e8ef'), # linen
 ('#233043','#738197'), # hair
 ('#ab7f6c','#fff1d7'), # skin
 ('#976322','#ffd355'), # metal or fruit
 ('#592e21','#e27c47'), # lacquer
 ('#703851','#e18698'), # silk ribbons
 ('#16212f','#52697d'), # felt
 ('#753c36','#d37164'), # lips
 ('#1b5869','#67bbbd'), # pleats
 ('#26486a','#66c9e9'), # liquid
 ('#2e2457','#9686c9'), # parasol
 ('#453a32','#9e8968')] # travel gear
def rgb(s):return np.array(tuple(bytes.fromhex(s[1:])))
rampcol=np.zeros((256,256,3),'uint8')
for j,(shade,lit) in enumerate(swatches):
    for i in range(256):
        w=max(0,min(1,(i-45)/190))
        rampcol[j,i]=np.floor(rgb(shade)*(1-w)+rgb(lit)*w+.5)
rampcol[255,:]=(232,238,241)
def color(ob):
    n=ob.name
    if n.startswith(('Dark curl','Obsidian','Counterfield • dark')):return 6
    if n.startswith(('Light curl','Ivory','Counterfield • light')):return 3
    if n.startswith('Pearl.') and ob.parent and ob.parent.name.startswith('Seed'):return 5 if ob.parent.name.endswith('001') else 9
    if n.startswith(('Liquid bridge','Meniscus','Tapered thread','Last filament')):return 9
    if n.startswith(('Petal • hull','Petal ferry','Petal • planked','Petal • skiff')):return 11
    if n.startswith(('Petal','Bloom','Sakura','Bud','Plum','Blossom','Flower','Petals','Corolla')):return 5
    if n.startswith(('Orchard','Apple','Pome','Fruit','Red apple')):return 4
    if n.startswith(('Horizon','Cyclorama','Flat','Void','Screen','Mask')):return 0
    if n.startswith(('Quill','Bowstring','Catkin','Broom','Straw','Trumpet','Violin','Bow tip','Key','Lamp','Light','Shine','Star','Moon','Sun','Beam')):return 3
    if n.startswith(('Plank','Trunk','Root','Branch','Bark','Stern','Hull','Boat','Deck','Oar','Timber','Gunwale','Keel','Wood')):return 11
    if n.startswith(('Meniscus','Falling','Liquid','Last sip','Pearl','Drop','Water','Splash','Wave','Foam','Crown splash','Jet')):return 9
    if n.startswith(('Nymph','Leaf','Maple','Hem','Apron','Glove','Folded','Skirt','Corset')):return 8
    if n.startswith(('Apron','Fitted yoke','Silk waist','Doll cape')):return 8
    if n.startswith(('Flask','Bulb')):return 4
    if n.startswith(('Glazed','Link')):return 3
    if n.startswith(('Handle','Crescent')):return 4
    if n.startswith(('Falling sip','Nectar','Final drop','Last drop')):return 9
    if n.startswith(('Philtrum','Sternum','Face','Nasal','Neck','Nose','Ear','Cheek • lips','Thenar','Metacarpal','Elbow',
                     'Forearm','Upper arm','Deltoid','Hand','Index','Thumb','Gripping','Middle',
                     'Ring','Little','Palm','Carpus','Wrist','Digit','Heel','Knuckle','Thigh','Patella','Calf')):return 2
    if n.startswith(('Windblown','Fitted yoke','Bell sleeve','Puffed','Sleeve','Linen','Cuff','Flared','Apron')):return 0
    if n.startswith(('Sash','Ribbon','Gathered','Wind knot','Temple ribbon','Hairband','Trailin','Side cord','Lace','Pom')):return 5
    if n.startswith(('Crown','Fringe','Temple','Bangs','Layered','Back •','Hair','Nape','Accidental','Combed',
                     'Wind layers','Wind lock','Flyaway','Waved','Cheek','Rolled knot','Rolled under','Forelock',
                     'Silkier','Gusset','Ear lock','Tucked','Bob','Framing','Cascad','Loose','Lock','Looped')):return 1
    if n.startswith(('Scalloped silk','Spoke','Wrapped silk','Closure')):return 10
    if n.startswith(('Rolled brim','Straw hat','Peach','Cap ring','Button','Chain','Lacquered')):return 3
    if n.startswith(('Spiral','Twist','Cover','Flourish','Gourd','HYOTAN','Hyotan','Stem','Handle','Coil','Lip band')):return 4
    if n.startswith(('Leeward hem','Felt','Hat point','Tokin','Raven','Wing','Feather','Velvet','Brim','Boater',
                     'Dress','Belt','Boot','Visor','Shadow')):return 6
    if n.startswith(('Bodice','Water','Tunic','Run','Pleat','Ruffled','Layer','Fitted sleeve','Strap')):return 8
    if n.startswith(('Pack','Travel','Canvas','Buckl','Case','Pocket','Satchel','Backpack','Ruck','Leather')):return 11
    return 0
