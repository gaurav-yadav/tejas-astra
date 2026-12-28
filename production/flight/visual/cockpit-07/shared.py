"""Shared appearance layers. Run only on an isolated input in background Blender."""
from pathlib import Path
import hashlib
import sys
import bpy

base=Path.cwd()
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'cockpit-06'),str(here.parent/'hardware-h01')]
master=base/'Tejas-Mk1.blend'
expected='09a1efb917f54a9d3ef37ce353ba898576f469ca8cb1d5eb27523da11dc327dd'
out=base/'.research/phase7'
source=Path(bpy.data.filepath).resolve()
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def protect():
    assert bpy.app.background and source.is_relative_to((base/'.research').resolve())
    assert not source.samefile(master) and sha(master)==sha(source)==expected
    assert out.resolve()==out
    out.mkdir(parents=True,exist_ok=True)
protect()

def apply(revision):
    import finishes,cabin,daylight,accents,wear
    assert revision in ('satin','controls')
    finishes.apply('r2')
    cabin.apply()
    daylight.apply()
    accents.apply(False)
    wear.apply(True)
    if revision!='satin':
        import contact
        contact.apply()
