"""Create a portable offline archive of this production, excluding tools and caches."""
from pathlib import Path
import hashlib, os, zipfile, json
os.chdir(Path(__file__).resolve().parents[1])
base=Path('.')
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def manifest(paths):
    return ''.join(f'{digest(p)}  {p.as_posix()}\n' for p in paths)
def index():
    names='灵梦与苹果 抛向天空 星夜飞行 苹果核与反相 魔法书 红魔馆的茶杯 碎瓷 时间加速 掠过的光 水晶双翼 半灵与弧光 西行妖 幽幽子与折扇 渡船与分界 黑白两侧 掌心起火 双人合掌与卷旋 月下伸手 三人合奏 兔耳接力 枫叶转场 接住落叶 山神相遇 睁眼 境界之扇 双人旋转 侧面对望 取材与记录 旋转的笔 葫芦与水滴 提起人偶 跑动与坠落 花雨和阳伞 弧形转场 水花与涟漪 灵梦回身 镜像双人 太极旋转 扫帚返场 接住苹果'.split()
    rows=['# v5 分镜表','','第二列可打开独立 Blender 文件。两种帧号都从 1 开始，起止均含，时间从第一幅画面算起。','','| 镜号 | 独立分镜 | 分镜 30 Hz | 总工程 60 Hz | 时间 | 对象 | 章节 |','|---|---|---|---|---|---|---|']
    j=0;last=0
    for n in ('overture','scarlet','lunar','autumn','finale'):
        for d in json.loads(Path('project/'+n+'.json').read_text()):
            a,b=d['start'],d['end']
            assert a==last+1
            t=(a-1)/30
            rows.append(f"| {j+1:02} | [{names[j]}](../project/{d['file']}) | {a}–{b} | {2*a-1}–{2*b} | {int(t//60):02}:{t%60:06.3f} | {d['objects']} | [{n}](../src/{n}.py) |")
            j+=1;last=b
    assert j==40 and last==6573
    Path('notes/SHOTS.md').write_text('\n'.join(rows)+'\n')
def package():
    index()
    read=lambda p:json.loads(Path('review/'+p+'.json').read_text())
    movies=read('movies_validation')
    assert all(digest(Path(m))==v['sha256'] for m,v in movies.items())
    r=read('metrics')
    assert r['reconstruction']['duration']==r['reference']['duration']
    assert r['reference']['audio_adts_sha256']==r['reconstruction']['audio_adts_sha256']
    assert r['reconstruction']['video_frames']==13146
    assert r['reconstruction']['sha256']==digest(Path('output/Bad_Apple_3D.mp4'))
    assert len(read('native_validation')['native_cycles_frames'])==40
    assert len(read('master_validation'))>=384 and all(p['max']==0 for p in read('master_validation').values())
    assert len(read('handles_validation'))==35 and all(x['identical'] for x in read('handles_validation').values())
    assert read('clean_build')['png_sha256_identical']==read('clean_build')['frames_tested']>=80
    assert not read('clean_build')['metadata_differences'] and not read('clean_build')['reference_video_present']
    assert read('pins_validation')['In the palm']['max_position_gap_mm']<.01
    assert Path('src/review.html').read_bytes()==Path('output/Review.html').read_bytes()
    paths=set()
    for pat in ['.gitignore','README.md','*.sh','notes/*.md','src/*.py','src/*.c','src/*.html','src/*.js','output/Review.html','media/music.m4a','media/presentation.json','project/*.json','project/*.blend','review/metrics.json','review/*validation.json','review/clean_build.json','review/Comparison.jpg','review/motion_*.jpg','review/motion_*.json','review/paired_*.jpg','review/orbit_*_49.jpg','review/native_sample.jpg','review/worst.jpg','review/jumps.jpg','review/lun5/ears_*.jpg','review/lun5/*.json']:
        paths.update(base.glob(pat))
    paths.update(map(Path,movies))
    assert len([p for p in paths if p.suffix=='.blend'])==41
    path=Path('output/Bad_Apple_Project_v5.zip')
    tmp=path.with_suffix('.tmp')
    listing=manifest(sorted(paths))
    Path('manifest.sha256').write_text(listing)
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for p in sorted(paths | {Path('manifest.sha256')}):
            method=zipfile.ZIP_STORED if p.suffix in ('.blend','.mp4','.m4a','.jpg') else zipfile.ZIP_DEFLATED
            z.write(p,'Bad_Apple_3D/'+p.as_posix(),compress_type=method)
    with zipfile.ZipFile(tmp) as z:
        for line in listing.splitlines():
            sha,name=line.split('  ',1)
            assert hashlib.sha256(z.read('Bad_Apple_3D/'+name)).hexdigest()==sha
        print(len(z.namelist()),'verified files',tmp.stat().st_size,'bytes')
    tmp.replace(path)
    Path('output/checksums.sha256').write_text(manifest([*map(Path,movies),Path('project/Bad_Apple_Master.blend'),path]))
if __name__=='__main__':package()
