"""Optional numerical mask authoring. The result is a reviewable source set in
scratch. It never overwrites published source art. Run against r45 in background.
"""
import bpy, hashlib,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import fields,livery

source=Path.cwd()/'Tejas-Mk1.blend'
assert bpy.app.background and Path(bpy.data.filepath)==source
assert hashlib.sha256(source.read_bytes()).hexdigest()=='4ecc6ab7d798943d5d62cf6757e0e5c3bbd5b6f4d576543ca705380c385a9d67'
dest=Path.cwd()/'.research/texture-t01/drawing'
def write(file,data):
    path=dest/file
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_bytes(data)
    print(file,len(data))
for generate in (fields.wings,fields.stencils,fields.flank,fields.petals,fields.keypad,fields.surrounds):
    im=generate()
    write(livery.MASKS[im.name.removeprefix(livery.LABEL)],im.packed_file.data)
for key,src in livery.TRIM.items():
    if key not in ('Covers','Tail'):
        write('Textures/IAF/'+key+'.png',bpy.data.images[src].packed_file.data)
