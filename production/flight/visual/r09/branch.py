"""Run the unchanged Mac branch guards on the last saved aircraft.
Checkpoints 07 and 08 inspect 06. Neither creates a new model.
Usage in background Blender, -- 09 trial a, -- 09 verify, -- 09 select.
"""
import hashlib,sys
from pathlib import Path
assert sys.argv[sys.argv.index('--')+1]=='09'
frozen=Path(__file__).resolve().parents[1]/'finish_branch.py'
assert hashlib.sha256(frozen.read_bytes()).hexdigest()=='ea0ce19cf69031d1a2b33e9eff7c7e08b3580b9bc06a1fd2319a3a5e23a187ae'
body=frozen.read_text()
old="prior='%02d'%(int(code)-1)"
assert body.count(old)==1
exec(compile(body.replace(old,"prior='06'"),str(frozen),'exec'))
