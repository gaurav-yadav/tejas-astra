"""Verify the evaluated node inputs in the selected binary, including changes at
leg boundaries and the return to frame 1. No playback driver or external image.
"""
import bpy
import hashlib,json,sys
from pathlib import Path
from bisect import bisect_right

s=bpy.context.scene
p=Path(bpy.data.filepath)
d=json.loads(p.with_name('study.json').read_text())
sha=lambda q:hashlib.sha256(Path(q).read_bytes()).hexdigest()
assert bpy.app.background and sha(p)==d['sha256'] and s.frame_current==1
assert sha(d['direct_parent'])==d['direct_parent_sha256']
flight=Path.cwd()/'production/flight/cockpit/instruments'
data=Path.cwd()/'.research/mac-visual-r13/art'
if p.with_name('manifest.json').exists():data=p.parent
assert sha(data/'manifest.json')==d['changes']['manifest']
manifest=json.loads((data/'manifest.json').read_text())
assert sha(data/'inputs.json')==manifest['inputs']
frames=json.loads((data/'inputs.json').read_text())['keys']
assert [f['f'] for f in frames]==manifest['samples']
for k,v in manifest['source'].items():assert sha(flight/k)==v
sides=['left','centre','right']
support={'left':'MainSupport_L','right':'MainSupport_R','nose':'FrontSupport'}
def support_poses(t):
    s.frame_set(t)
    return {k:s.objects['CTRL_TJ_'+v].matrix_local.copy() for k,v in support.items()}
down=support_poses(241)
up=support_poses(337)
s.frame_set(1)
def difference(a,b):
    return max(abs(x-y)for u,v in zip(a,b)for x,y in zip(u,v))
images={}
trees={}
for side in sides:
    obj=s.objects['SM_TJ_In_Display_'+side]
    assert list(obj.data.uv_layers.keys())==['Face']
    assert [tuple(v.uv)for v in obj.data.uv_layers.active.data]==[(0,0),(1,0),(1,1),(0,1)]
    tree=obj.material_slots[0].material.node_tree
    trees[side]=tree
    spec=manifest['displays'][side]
    c=tree.nodes['Study 02 • Film']
    im=c.image
    assert hashlib.sha256(im.packed_file.data).hexdigest()==spec['sha256']
    assert c.extension=='EXTEND' and im.colorspace_settings.name=='sRGB'
    assert tree.nodes['Emission'].inputs[0].links[0].from_node==c
    assert c.inputs[0].links[0].from_node==tree.nodes['Study 02 • Offset']
    assert tree.nodes['Study 02 • Offset'].inputs[0].links[0].from_node==tree.nodes['Study 02 • Frame size']
    assert tree.nodes['Study 02 • Frame size'].inputs[0].links[0].from_node==tree.nodes['Study 02 • Screen UV']
    assert tree.nodes['Study 02 • Screen UV'].uv_map=='Face'
    assert not tree.animation_data.drivers
    action=tree.animation_data.action
    bag=action.layers[0].strips[0].channelbag(tree.animation_data.action_slot)
    assert len(bag.fcurves)==2
    assert all(pt.interpolation=='CONSTANT' for fc in bag.fcurves for pt in fc.keyframe_points)
    assert list(im.size)==spec['extent']
    images[side]=dict(sha256=spec['sha256'],size=spec['extent'],art=spec['count'],keyframes=len(spec['frames']))
records={}
mismatches=[]
max_pixel_error=0
events=[]
prior=None
seen={k:set() for k in sides}
for t in list(range(1,674))+[517,289,373,337,25,657,1]:
    actual=support_poses(t)
    frame=frames[bisect_right(manifest['samples'],t)-1]
    gear=frame['gear']
    if 241<=t<=565:
        for leg in support:
            kind='down' if difference(actual[leg],down[leg])<1e-6 else (
                'up' if difference(actual[leg],up[leg])<1e-6 else 'transit')
            if gear[leg]!=kind:mismatches.append([t,leg,gear[leg],kind])
    if t not in records and gear!=prior:
        events.append([t,gear])
        prior=gear
    indices={}
    for side in sides:
        tree=trees[side]
        spec=manifest['displays'][side]
        w,h=spec['extent']
        sx,sy,_=tree.nodes['Study 02 • Frame size'].inputs[1].default_value
        dx,dy,_=tree.nodes['Study 02 • Offset'].inputs[1].default_value
        tile=spec['drawings'].index(frame['tiles'][side])
        i,j=tile%spec['grid'][0],tile//spec['grid'][0]
        m=spec['margin'];n=spec['tile'];stride=n+2*m
        delta=max(abs(sx*w-n),abs(sy*h-n),abs(dx*w-i*stride-m),abs((1.-dy)*h-j*stride-m-n))
        assert delta<.001,(t,side,tile,delta)
        max_pixel_error=max(max_pixel_error,delta)
        indices[side]=tile
        seen[side].add(tile)
    if t in records:
        assert records[t]==indices
    else:
        records[t]=indices
for k in sides:assert len(seen[k])==images[k]['art']
print('REVIEW',len(records),'frames. Largest pixel residual',max_pixel_error)
print('GEAR',events[:12],len(mismatches),mismatches[:8])
assert not mismatches and s.frame_current==1 and sha(p)==d['sha256']
report=dict(source=sha(p),test=sha(__file__),sample_source=manifest['inputs'],
            checked=len(records),shuffled_repeats=[517,289,373,337,25,657,1],images=images,
            largest_mapping_error_pixels=max_pixel_error,observed_pose_changes=events,
            mismatches=mismatches,bookmarks={f:records[f]for f in [1,73,217,251,265,289,316,373,397,403,421,491,493,517,542,556,589,673]},
            limit=('Full local transform endpoint comparisons apply to the support artwork between frames 241 and 565. '
                   'No lock state, viewport update rate, flight data or simulator behaviour is implied.'))
with p.with_name('display-check.json').open('x') as fp:
    json.dump(report,fp,indent=1)
    fp.write('\n')
