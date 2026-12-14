"""Map each 60 Hz exposure to one original render. Never generate interpolation frames."""
from pathlib import Path
import os,sys,json
base='reprise'
revisions=[(421,732,'apple'),(733,888,'flights'),(889,1062,'apple'),(1063,1710,'flights'),(2181,3480,'scarlet'),(3481,5080,'middle'),(7187,8400,'middle'),(8401,13146,'closing')]
comparison=[(1,13146,'../v6')]
def plan(takes):
    return [next((root for a,b,root in takes if a<=n<=b),base) for n in range(1,13147)]
def link(name,takes):
    dest=Path('.cache')/name
    dest.mkdir(parents=True,exist_ok=True)
    missing=[]
    for n,root in enumerate(plan(takes),1):
        p=dest/f'{n:05d}.png'
        target=(Path('.cache/reprise') if root=='reprise' else Path(root)/'.cache/hd')/p.name
        if not target.exists() or target.stat().st_size<500:missing.append(n)
        if p.is_symlink():
            if p.resolve()==target.resolve():continue
            p.unlink()
        p.symlink_to(os.path.relpath(target,dest))
    print(name,len(missing),'missing',missing[:3],missing[-3:])
    if '--check' in sys.argv: assert not missing
if __name__=='__main__':
    link('prior',comparison);link('hd',revisions)
    Path('notes/cuts.json').write_text(json.dumps(dict(revisions=revisions,comparison=comparison,base=base),indent=2))
