"""Print any inclusive span or selection from the actual 60 Hz .blend timeline."""
import os,sys,hashlib
sys.path.insert(0,os.path.abspath('src'))
from render import *
from PIL import ImageStat
p=argparse.ArgumentParser()
p.add_argument('--start',type=int,default=1)
p.add_argument('--end',type=int,default=13146)
p.add_argument('--frames',type=int,nargs='+')
p.add_argument('--out',type=Path)
p.add_argument('--width',type=int,default=1440)
p.add_argument('--test',action='store_true')
p.add_argument("--skip",action="store_true",help="Omit frames already printed to this destination")
p.add_argument('--master',default='project/Bad_Apple_Master.blend')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
if a.out is None:
    a.out = Path('review/test' if a.test else 'renders/master')
a.out.mkdir(parents=True,exist_ok=True)
if not Path(a.master).is_file():
    raise SystemExit('Missing master. Extract the v8 project ZIP from Releases first.')
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.master),load_ui=False,use_scripts=False)
master=bpy.context.scene
ss=sorted([o for o in master.sequence_editor.strips if o.type=='SCENE'],key=lambda o:o.frame_final_start)
stats={'cuts':len(ss),'objects':len(bpy.data.objects),'actions':len(bpy.data.actions),'libraries':len(bpy.data.libraries),'video':len(bpy.data.movieclips),
       'tracks':[s.type for s in master.sequence_editor.strips if s.type!='SCENE'],'images':[x.name for x in bpy.data.images if x.source in ('FILE','SEQUENCE','MOVIE')],
       'audio_bytes':sum(x.packed_file.size for x in bpy.data.sounds if x.packed_file),'frames':master.frame_end,'samples':{}}
# Sound is optional. No rendering path depends on a local soundtrack or reference movie.
assert stats['tracks'] in ([], ['SOUND']) and not stats['libraries'] and not stats['video'] and not stats['images']
assert stats['cuts']==(25 if a.master.endswith('partial.blend') else 42) and stats['frames']==13146
if a.width < 16 or a.width % 4: raise SystemExit('Width must be a multiple of four and at least 16.')
if not a.test and not a.frames and not (1 <= a.start <= a.end <= stats['frames']):
    raise SystemExit('Use an inclusive range within 1..13146.')
if a.frames and not all(1 <= d <= stats['frames'] for d in a.frames):
    raise SystemExit('Each frame must be within 1..13146.')
shutters=json.loads(Path('project/shutter.json').read_text())
requested=set(a.frames if a.frames else range(a.start,a.end+1))
if a.test:
    if a.width!=1440:raise SystemExit("Test at 1440 pixels wide")
    baseline=Path('project/v8_fingerprint.json')
    fingerprints=json.loads(baseline.read_text()) if baseline.exists() else {}
    stats.update(comparable=0,hash_diff=[])
    requested={1,168,417,420,421,587,610,708,717,732,754,887,889,901,989,1009,1018,1062,1063,1091,1120,1121,1277,1309,1423,1520,1598,1602,1603,
               1711,1765,1865,2077,2180,2181,2259,2354,2414,2551,2628,2636,2649,2664,2778,2870,2946,2949,2951,2971,3200,3358,3439,3480,3481,3514,
               3600,3658,3858,3963,4055,4379,4473,4508,4664,4760,5080,5081,5532,5703,5919,6026,6221,6514,6557,6648,6649,6707,6708,6793,6976,7050,7160,7186,
               7187,7356,7432,7457,7507,7526,7539,7560,7915,8015,8048,8399,8401,8809,8877,9007,9089,9103,9531,9570,9591,9956,10001,10199,
               10442,10488,10526,10560,10938,11171,11221,11287,11307,11405,11487,11962,12332,12444,12603,12902,13146}
    requested.update([9897,9941,9961,9964,9983,10041,11665,11752,11761,11762,11763,11767,11827,12547,12561,12568,12571,12572,12575,12579,12590,12598,12601,12609,12620,12634,12658,12721,12787,12788])
    requested.update([7503,7519,7533,7547,7561,9889,9951,9985,10047,10058,10060,10061,10062,10090,10639,10661,10676,10701,10715,10729,11477,11511,11527,11587,11615])
    requested.update((o.frame_final_start+o.frame_final_end)//2 for o in ss)
    requested.update(map(int, fingerprints))
stats["expected"]=len([d for d in requested if d<ss[-1].frame_final_end])
last=0
for strip in ss:
    low=strip.frame_final_start;high=strip.frame_final_end
    assert low==last+1
    last=high-1
    frames=[n for n in range(low,high) if n in requested]
    if a.skip and not a.test:frames=[d for d in frames if not (a.out/f'{d:05d}.png').exists()]
    if not frames: continue
    s=strip.scene
    assert s.frame_start==strip.frame_start and s.render.fps==60 and s['display_rate']==60
    bpy.context.window.scene=s
    key=s['exposure_table']
    model=Model(a.width,a.width*3//4,3 if key in ('reprise/reimu/reimu','apple/offer','apple/bite') else 2)
    for d in frames:
        shutter=max([v for l,r,v in shutters[key] if l<=(d-1)/60<=r]+[0.])
        img=model.frame((d+1)/2,0,shutter,True)
        name=f'{d:05d}.png'
        target=a.out/name
        assert not target.is_symlink(),str(target)
        img.save(target,compress_level=1)
        if a.test:
            if str(d) in fingerprints:
                stats['comparable']+=1
                if hashlib.sha256(img.tobytes()).hexdigest()!=fingerprints[str(d)]:stats['hash_diff'].append(d)
            source=Path('renders/master')/name
            if source.exists() and target.resolve()!=source.resolve():
                mae=ImageStat.Stat(ImageChops.difference(img,Image.open(source).convert('L'))).mean[0]
                stats['samples'][d]=round(mae,5)
                if mae>.1:print('check',d,mae,flush=True)
    del model
    print(strip.name,len(frames),flush=True)
if a.test:
    output='review/master.json' if stats['samples'] else 'review/local_master.json'
    Path('review').mkdir(exist_ok=True)
    Path(output if len(ss)==42 else '.cache/trial.json').write_text(json.dumps(stats,indent=2))
    if stats['samples']:print('checked',len(stats['samples']),'of',len(requested),'max',max(stats['samples'].values()))
    if stats['comparable']:print('Same raw pixels as v8:',stats['comparable']-len(stats['hash_diff']),'of',stats['comparable'])
