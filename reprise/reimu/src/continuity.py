"""Check decoded MP4 frame continuity and audio, without involving the player UI."""
from pathlib import Path
import numpy as np
from PIL import Image
import json,subprocess
p=Path('.cache/decode')
v=[np.asarray(Image.open(p/f'{i:05d}.png'),dtype=np.int16) for i in range(1,421)]
delta=np.array([np.abs(b-a).mean() for a,b in zip(v,v[1:])])
first=next(j+1 for j,m in enumerate(v) if m.max()>8)
out={'first_frame_gray_above_8':first,'duplicates_after_reveal':[int(i+2) for i in np.nonzero(delta==0)[0] if i+1>=first],'most_change_during_pullback':int(delta[:179].argmax()+2),'most_change_during_two_beats':int(179+2+delta[179:393].argmax()),'most_change_during_stop':int(393+2+delta[393:].argmax())}
def sound(file):
    b=subprocess.check_output(['.tools/ffmpeg','-v','error','-i',str(file),'-vn','-t','7','-ac','1','-ar','44100','-f','f32le','-'])
    return np.frombuffer(b,dtype='<f4')[:44100*7]
a=sound('media/Seven.wav')
for f in Path('output').glob('*.mp4'):
    out[f.name]=float(np.corrcoef(a,sound(f))[0,1])
print(out)
Path('review/continuity.json').write_text(json.dumps(out,indent=2))
