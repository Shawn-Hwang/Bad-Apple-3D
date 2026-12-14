"""Reconstruct the entire edit without the delivered master or any image cache.
Use from the production directory once the ZIP is present. Only tools are shared.
"""
from pathlib import Path
import hashlib, subprocess, json, tempfile, zipfile
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
src=Path.cwd()
archive=src/'output/Bad_Apple_v8_Project.zip'
with tempfile.TemporaryDirectory(prefix='assembly-',dir=src/'.cache') as temp:
    root=Path(temp)
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            path=Path(info.filename)
            if not path.parts[0]=='v8' or '..' in path.parts:continue
            if path.name=='Bad_Apple_Master.blend' or path.parts[1] in ['review','output']:continue
            z.extract(info,root)
            if path.suffix=='.sh':(root/path).chmod(0o755)
    folder=root/'v8'
    assert not list((folder/'project').glob('*.blend')) and not (folder/'bad_apple_original.mp4').exists()
    (folder/'.tools').symlink_to((src/'.tools').resolve(),target_is_directory=True)
    def run(*args):
        subprocess.run(args,cwd=folder,check=True)
    run('./master.sh','--out','project/Assembled.blend')
    shots=json.loads((folder/'notes/edit.json').read_text())
    probes=sorted(set([(x['first']+x['last']) for x in shots if x['take']==x['first']]+[7541,10060,10061,10679,11523,12595]))
    run('./print.sh','--master','project/Assembled.blend','--frames',*map(str,probes),'--out','assembly')
    result={}
    for d in probes:
        f=f'{d:05d}.png'
        result[d]=sha(folder/'assembly'/f)
        assert result[d]==sha(src/'renders/master'/f),d
    print('Reassembled edit from',len(set(x['take']for x in shots)),'takes and',len(shots),'strips,',len(probes),'samples agree',flush=True)
    (src/'review/reassembled.json').write_text(json.dumps(dict(delivered_master_used=False,source_takes=15,strips=len(shots),samples=result),indent=2))
