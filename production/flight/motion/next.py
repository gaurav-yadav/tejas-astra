"""Use the unchanged 11–19 recorder for 30–39. Keep historical script hashes valid."""
from pathlib import Path
import hashlib

base=Path(__file__).with_name('study.py')
raw=base.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='b0192adb84cf88bd9e92ccaac0c11fa5c5e1acf6b2ceb7dbebcacc53cd846f9a'
guard_text='11<=int(code)<=19'
assert raw.decode().count(guard_text)==1
exec(compile(raw.decode().replace(guard_text,'30<=int(code)<=39'),str(base),'exec'))
