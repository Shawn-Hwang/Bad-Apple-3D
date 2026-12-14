"""Full decode of deliverables and count of displayed pictures, with basic mux checks."""
from pathlib import Path
import subprocess,re,json
report={}
for f in Path('output').glob('*.mp4'):
    p=subprocess.run(['.tools/ffmpeg','-hide_banner','-nostats','-v','info','-progress','pipe:1','-threads','2','-i',str(f),'-map','0:v','-map','0:a','-fps_mode','passthrough','-f','null','-'],capture_output=True,text=True,check=True)
    line=next(r for r in p.stderr.splitlines() if 'Video: h264' in r)
    frames=int(re.findall(r'frame=(\d+)',p.stdout)[-1])
    duration=re.search('Duration: ([0-9:.]+)',p.stderr).group(1)
    assert 'Audio: aac' in p.stderr and '60 fps' in line and frames==420 and duration=='00:00:07.00'
    report[f.name]=dict(duration=duration,frames=frames,fps=60,pixels=re.search(r'\d{3,4}x\d{3,4}',line).group())
assert len(report)==3
print(report)
Path('review/validation.json').write_text(json.dumps(report,indent=2))
