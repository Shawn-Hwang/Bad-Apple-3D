"""Build a self-contained offline review guide. Videos stay next to the page."""
from pathlib import Path
import json
from proof import segments,timeline
from language import localize,CUT_ZH,CUE_EN,DETAILS,LANGUAGES,destination

def guide_data():
    cues=json.loads(Path('notes/cues.json').read_text())
    edit=json.loads(Path('notes/edit.json').read_text())
    assert len(cues)==len(CUE_EN)==len(DETAILS)==4 and len(edit)==len(CUT_ZH)==42
    cuts=[]
    for row,name in zip(edit,CUT_ZH):
        n,en=row['name'].split(maxsplit=1)
        cuts.append([row['last']*2,n,name,en])
    assert cuts[-1][0]==13146
    reel=list(timeline())
    Path('notes/proof.json').write_text(json.dumps(reel,ensure_ascii=False,indent=2))
    tracks={}
    for lang in LANGUAGES:
        chapters=localize(segments,lang)
        tracks[lang]=dict(
            files=['Bad_Apple_3D_v8.mp4',destination('Compare',lang).name,destination('3D_Verification',lang).name],
            cues=[[a,b,name if lang=='ZH' else CUE_EN[i]] for i,(a,b,name) in enumerate(cues)],
            chapters=[[*r,stamp['offset']] for r,stamp in zip(chapters,reel)])
    return dict(cuts=cuts,tracks=tracks,details=['../review/Detail_'+key+'.png' for key in DETAILS])

def main():
    Path('output').mkdir(exist_ok=True)
    guide=json.dumps(guide_data(),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    page=Path('src/player.html').read_text().replace('__GUIDE__',guide)
    Path('output/Review.html').write_text(page)
    # The hand silhouette identifies the v8 cut before playback.
    for folder in ['renders/master','.cache/hd']:
        cover=Path(folder,'12574.png')
        if cover.is_file():
            Path('output/Poster.png').write_bytes(cover.read_bytes())
            break
    else:raise FileNotFoundError('Render frame 12574 before generating the poster.')
if __name__=='__main__':main()
