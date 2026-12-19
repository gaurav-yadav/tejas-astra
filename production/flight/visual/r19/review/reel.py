"""Re-encode the same rigorous 121-frame check on the 19 source renders."""
from pathlib import Path
import hashlib
p=Path('production/flight/visual/r18/review/reel.py')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='75ae317adee55638b9b0bcb0b71772bc116cc4d5fee8521e93b766fbc9353412'
exec(compile(p.read_text().replace('mac-visual-r18','mac-visual-r19').replace('visual-r18.blend','visual-r19.blend'),str(p),'exec'))
