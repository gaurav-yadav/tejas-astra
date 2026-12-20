"""Use the perspective high eye in see.py. The older camera library also has
an orthographic exterior called 'high', which takes precedence in aim().
Unregister it for this single background render. The saved scene stays intact.
Run with -- raised45 960 10 high.
"""
from pathlib import Path
import sys,bpy
assert bpy.app.background and sys.argv[sys.argv.index('--')+1:]==['raised45','960','10','high']
sys.path.insert(0,str(Path('production/flight/cockpit').resolve()))
import views
assert 'high' in views.ORTHO
views.ORTHO.pop('high')
source=Path(__file__).with_name('see.py')
exec(compile(source.read_text(),str(source),'exec'),globals())
assert d.type=='PERSP'and abs(d.lens-18/math.tan(math.radians(34.5)))<1.e-5
