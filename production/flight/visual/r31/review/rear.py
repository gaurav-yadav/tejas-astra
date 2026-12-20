"""Retain the independent 21 rear camera through the same illustrated
paired deflections on 31. Use -- aftcheck 1152 6 detail:349,373,397,421,445.
Run the original 20 studio script for the additional close and wide views.
"""
from pathlib import Path
import hashlib
base31=Path('production/flight/motion/combined/shoot.py')
assert hashlib.sha256(base31.read_bytes()).hexdigest()=='36ed41e6557e2f2eff401aec52b032e01c69bf16b7a34fc069f68027558db2c9'
text31=base31.read_text()
assert text31.count("c.info['revision']=='mac-visual-r21'")==1
exec(compile(text31.replace("c.info['revision']=='mac-visual-r21'","c.info['revision']=='mac-visual-r31'"),str(base31),'exec'))
