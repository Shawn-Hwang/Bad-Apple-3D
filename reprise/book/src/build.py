import sys,os,importlib,random
sys.path.insert(0,os.path.abspath('src'))
import stage
for name in sys.argv[sys.argv.index('--')+1:]:
    stage.with_mirror=name in ('autumn','finale')
    stage.seq=name;stage.takes.clear();random.seed(150)
    importlib.import_module(name).build()
    stage.finish()
