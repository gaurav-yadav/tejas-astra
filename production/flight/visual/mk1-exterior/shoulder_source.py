"""Extract only our original R04 text mask for the V74 artwork pass.

Run on the saved V73 file in background. Never save the source here.
"""
from pathlib import Path
import hashlib
import bpy

art=Path(__file__).resolve().parents[4]/'.research/mk1-exterior/art'
mask=bpy.data.images['TJ • V04 • No-step']
assert bpy.app.background and tuple(mask.size)==(1024,256)
name=art/'V74-source.png'
blob=mask.packed_file.data
if name.exists():
    assert name.read_bytes()==blob
else:
    name.write_bytes(blob)
print('Existing game lettering',hashlib.sha256(blob).hexdigest())
