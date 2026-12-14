"""Read key intervals from the authors' scripts without executing them."""
from pathlib import Path
import ast,json,shutil
windows={}
for group,chapter in [('reprise/reimu','reimu'),('apple','offer bite'),('flights','overture'),('reprise/book','scarlet'),('scarlet','scarlet'),('middle','scarlet lunar'),('reprise/ember','lunar'),('reprise/moon','lunar'),('reprise/trio','lunar'),('closing','autumn finale')]:
    for name in chapter.split():
        tree=ast.parse(Path(group,'src',name+'.py').read_text())
        expr=next(x.value for x in tree.body if isinstance(x,ast.Assign) and getattr(x.targets[0],'id','')=='motion')
        windows[group+'/'+name]=ast.literal_eval(expr)
Path('project/shutter.json').write_text(json.dumps(windows,indent=2))
for folder in ('apple','flights','scarlet','middle','closing'):
    fx=folder+'_fx.py'
    shutil.copyfile(Path(folder,'src',fx),Path('src',fx))
for n in ('arc_light','inertia'):
    shutil.copyfile(Path('middle/src',n+'.py'),Path('src',n+'.py'))
assert Path('middle/src/arc_light.py').read_bytes()==Path('scarlet/src/arc_light.py').read_bytes()
