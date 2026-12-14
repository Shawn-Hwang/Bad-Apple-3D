"""Offline check of our own release ZIP. Test in a fresh directory without any cached pictures.
Only the local Blender, FFmpeg, compiler and Python dependencies are shared.
"""
from pathlib import Path
import zipfile,subprocess,os,hashlib,json,sys,tempfile
ROOT=Path.cwd()
movie='Bad_Apple_v8_Project.zip'
def test():
    path=ROOT/'output'/movie
    probes=[587,1009,1157,1314,1913,2647,2949,3358,3442,3540,4042,4699,4772,5568,6041,6979,7489,7505,7525,7539,7553,8050,8858,9050,9570,9912,9974,10012,10051,10060,10066,10087,10262,10478,10623,10647,10676,10708,10720,11228,11440,11521,11574,11617,12402,12787,12939,12941,12988,13146]
    probes+= [9935,9961,11761,11762,11763,12555,12568,12570,12571,12572,12574,12577,12599,12609,12629]
    def run(directory,args):
        subprocess.run(args,cwd=directory,check=True)
    with tempfile.TemporaryDirectory(dir=ROOT/'.cache',prefix='unpack-') as tmp:
        base=Path(tmp);folder=base/'v8'
        with zipfile.ZipFile(path) as z:
            assert all(not Path(k).is_absolute() and '..' not in Path(k).parts for k in z.namelist())
            manifest=z.read('SHA256SUMS').decode().splitlines()
            assert len(manifest)+1==len(z.infolist())
            for row in manifest:
                digest,name=row.split('  ',1)
                assert hashlib.sha256(z.read(name)).hexdigest()==digest,name
            print('Verified SHA256SUMS for',len(manifest),'files',flush=True)
            for info in z.infolist():
                name=Path(info.filename)
                if len(name.parts)<2 or name.parts[1] not in ['src','project','media','print.sh','compile.sh','prepare.sh','notes','showcase'] and not ('project' in name.parts and name.suffix in ('.json','.blend')):continue
                z.extract(info,base)
                if name.suffix=='.sh':(base/name).chmod(0o755)
        (folder/'.tools').symlink_to((ROOT/'.tools').resolve(),target_is_directory=True)
        assert not (folder/'bad_apple_original.mp4').exists()
        assert not (folder/'.cache/hd').exists()
        run(folder,['./compile.sh'])
        run(folder,['./print.sh','--frames',*map(str,probes),'--out','clean'])
        result={}
        for frame in probes:
            name=f'{frame:05d}.png'
            target=folder/'clean'/name
            expected=ROOT/'renders/master'/name
            data=target.read_bytes()
            result[frame]=hashlib.sha256(data).hexdigest()
            assert data==expected.read_bytes(),name
        views=[11762,12555,12571,12580,12609,721,1709,2647,3801,4349,5791,6711,6815,6927,7535,7547,7569,7587,8912,9961,10059,10066,10088,10092,10676,11220,11531,11945,12551,12950]
        run(folder,['./showcase/compile.sh'])
        run(folder,['./showcase/run.sh','--frames',*map(str,views)])
        model={}
        for d in views:
            for cam in ('frames','orbit'):
                name=Path('.cache/studio',cam,f'{d:05d}.png')
                assert (ROOT/name).is_file(),name
                data=(folder/name).read_bytes()
                if data!=(ROOT/name).read_bytes():raise ValueError(name)
                model[str(name)]=hashlib.sha256(data).hexdigest()
        print('Verified the clay and color passes',len(model),flush=True)
        print('ZIP reprint passed',len(result),'of',len(probes),flush=True)
        with path.open('rb') as stream:zip_hash=hashlib.file_digest(stream,'sha256').hexdigest()
        (ROOT/'output'/'Archive_test.json').write_text(json.dumps({'zip':movie,'zip_sha256':zip_hash,'entries':len(manifest),'reference_video':False,'cached_frames':False,'frame_sha256':result,'studio_sha256':model},indent=2))
if __name__=='__main__':test()
