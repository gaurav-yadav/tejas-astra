"""Repeat the 14 surface probe and add both loaded transitions at every
half frame. Run clean or paired on the saved descendant, e.g. -- pair full .
The larger per-frame matrix dump remains in local scratch.
"""
from pathlib import Path
import hashlib,sys,bpy
test=Path('production/flight/visual/r14/review/probe.py')
assert hashlib.sha256(test.read_bytes()).hexdigest()=='db2da95a268cddebf5fc016b16688c993b83640e9cd7236c3f51230e6a8a5e8d'
p=Path(bpy.data.filepath)
which,detail=sys.argv[sys.argv.index('--')+1:]
assert which in ('clean','pair')and detail=='full'
layer=bpy.context.view_layer
extra=layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair']
assert extra.exclude
visible={o.name[6:] for o in extra.collection.all_objects if o.name.startswith('SM_TJ_') and not o.hide_render}
if which=='pair':
    extra.exclude=False
    layer.update()
code=test.read_text().replace("'.research/mac-visual-r14'","'.research'/doc['revision']")
code=code.replace("hits=defaultdict(list)","""frames=sorted(set(frames+[i*.5 for a,b in [(193,217),(577,601)] for i in range(2*a,2*b+1)]))
hits=defaultdict(list)""").replace("base/(label+'.json')","base/(label+'-'+doc['sha256'][:8]+'.json')")
exec(compile(code,str(test),'exec'))
in_region=visible.intersection(static)
assert bool(in_region)==(which=='pair')
record=dict(result)
record.pop('measurements')
record.update(earlier_probe=sha(Path('production/flight/visual/r14/review/probe.py')),
    scope='Evaluated visual triangles, each moving gear group against fixed neighbours and the other independent groups. Skips contacts within a rigid group. Includes both settles and gear strokes. A sampled screen for possible visible overlap only.',
    tanks=not extra.exclude,optional_in_region=sorted(in_region),nposes=len(frames))
assert not hits,list(hits)[:8]
with p.with_name('tank-check.json' if which=='pair'else 'surface-check.json').open('x')as fp:
    json.dump(record,fp,indent=1)
    fp.write('\n')
