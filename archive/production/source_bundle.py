"""Source-only distribution. Keep the five movies beside the project."""
import zipfile
from pathlib import Path
out=Path('output/Bad_Apple_v8_Project.zip')
with zipfile.ZipFile(out.with_suffix('.partial'),'w',zipfile.ZIP_STORED) as z:
    for folder in ['.','apple','closing','middle','scarlet','flights','reprise/reimu','reprise/book','reprise/ember','reprise/trio','reprise/moon']:
        pats='*.sh src/*.py src/*.c src/*.html project/*.blend project/*.json media/*.m4a originals/*.blend'
        if folder=='.':pats+=' README.md TODO.md notes/*.json notes/*.md showcase/*.py showcase/*.sh showcase/*.c review/Detail*.png review/Contact*.png review/geometry.json review/ranges8.json output/Review.html output/Poster.png'
        for pat in pats.split():
            for p in sorted(Path(folder).glob(pat)):
                if p.is_file() and not p.is_symlink() and p.name!='v7_fingerprint.json':z.write(p,'v8/'+str(p))
with zipfile.ZipFile(out.with_suffix('.partial')) as z:
    assert z.testzip() is None
    print(len(z.namelist()),flush=True)
out.with_suffix('.partial').replace(out)
