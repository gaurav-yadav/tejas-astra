"""The full 16 challenge battery, now including the fixed curved cap,
the side lips and the two small glints against all moving rear pieces."""
from pathlib import Path
import hashlib
source=Path('production/flight/visual/r16/review/combined.py')
assert hashlib.sha256(source.read_bytes()).hexdigest()=='57cf0e016f5e17054da98e180af10d5a4784bf24a03842c6b5f569ea2d24ce2f'
src=source.read_text().replace("fixed=['Body'","fixed=['FinCap','CapStrip_L','CapStrip_R','FinGlint_L','FinGlint_R','Body'")
src=src.replace("record=dict(sha256=","record=dict(original_challenge=digest(source),sha256=")
exec(compile(src,str(source),'exec'))
