"""Re-run the exact seated camera and checks on the new finish."""
from pathlib import Path
import hashlib
p=Path('production/flight/visual/r18/review/arc.py')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='f9dc9a031da68e77da8f93d2c67536910f18787689f1b5807f44b77fa0c1c267'
exec(compile(p.read_text().replace('M_TJ_V18_MovingGlass','M_TJ_V19_MovingGlass'),str(p),'exec'))
