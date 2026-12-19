"""Pose and parent check on actual saved animation artwork.
Re-use the display audit without reauthoring any frames, and verify new motion cues.
"""
from pathlib import Path
import json,math,sys,hashlib
from bisect import bisect_right

import bpy
import numpy as np

file=Path(bpy.data.filepath)
source=json.loads(file.with_name('study.json').read_text())
sha=lambda q:hashlib.sha256(Path(q).read_bytes()).hexdigest()
s=bpy.context.scene
assert s.frame_current==1 and bpy.app.background and sha(file)==source['sha256']
folder=Path.cwd()/'production/evidence/mac-visual-r13'
orig=json.loads((folder/'study.json').read_text())
assert orig['sha256']==source['direct_parent_sha256']==sha(folder/orig['file'])
assert source['after']['packed']==orig['after']['packed']
data=json.loads((folder/'inputs.json').read_text())['keys']
times=[k['f'] for k in data]
root=s.objects['TJ • Root']
def shape(k):return s.objects['SM_TJ_'+k]
def ctrl(k):return s.objects['CTRL_TJ_'+k]
def pose(a):return np.asarray(ctrl(a).matrix_local.copy(),dtype='d')


supports={'left':'MainSupport_L','right':'MainSupport_R','nose':'FrontSupport'}
s.frame_set(241)
down={k:pose(v)for k,v in supports.items()}
s.frame_set(337)
up={k:pose(v)for k,v in supports.items()}
s.frame_set(1)
gear=source['changes']
refs={};coordinates={}
for side in 'LR':
    support=ctrl('MainSupport_'+side)
    cover=ctrl('MainDoor_'+side)
    assert cover.parent==support and not cover.animation_data
    assert ctrl('MainLeaf_'+side).parent==root
    assert all(ctrl(x+'_'+side).parent==root for x in ('FrontDoor','FrontLeaf'))
    assert ctrl('MainWheel_'+side).parent==support
    assert ctrl('FrontWheel_'+side).parent==ctrl('FrontCarrier')
    assert ctrl('FrontCarrier').parent==ctrl('FrontSupport')
    assert ctrl('Light_'+side).parent==ctrl('FrontSupport')
    assert all(shape('Light'+k+'_'+side).parent==ctrl('Light_'+side) for k in ['Frame','Mask','Face','Glass'])
    for n in ['LightGlass_'+side,'MainDoor_'+side]:
        ob=shape(n);p=ctrl('FrontSupport') if n.startswith('Light') else support
        refs[n]=(p,ob,np.asarray(p.matrix_world.inverted()@ob.matrix_world))
    for group in ('Front','Main'):
        wheel=ctrl(group+'Wheel_'+side)
        tyre=shape(group+'_'+side+'Tyre')
        assert tyre.parent==wheel
        e=tyre.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh()
        coordinates[tyre.name]=np.array([list(v.co) for v in m.vertices])
        e.to_mesh_clear()
events=[];mismatch=[];record={};prior=None
slip=0
max_floor=0
roll=[[],[]]
samples=0
for f in range(1,674):
    s.frame_set(f)
    observed={}
    for k,part in supports.items():
        a=pose(part)
        if 241<=f<=565:
            observed[k]='down' if np.max(abs(a-down[k]))<1e-6 else ('up' if np.max(abs(a-up[k]))<1e-6 else 'transit')
        else:observed[k]='down'
    screen=data[bisect_right(times,f)-1]['gear']
    if observed!=screen:mismatch.append([f,observed,screen])
    if observed!=prior:events.append([f,observed]);prior=observed
    for name,(parent,obj,initial) in refs.items():
        transform=parent.matrix_world.inverted()@obj.matrix_world
        slip=max(slip,float(np.max(abs(initial-np.asarray(transform)))))
    lights=[shape('LightGlass_'+side).active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value for side in 'LR']
    assert lights[0]==lights[1] and -.00001<=lights[0]<=6.00001
    if f in [145,565,601,641]:assert lights[0]==6
    if f in [1,169,217,251,314,337,491,542,554,653,673]:assert lights[0]==0
    for i,w in enumerate(['Main','Front']):
        a,b=[math.degrees(ctrl(w+'Wheel_'+side).rotation_euler.y) for side in 'LR']
        assert abs(a-b)<.0001
        roll[i].append(a)
    assert abs(roll[0][-1]*1.5-roll[1][-1])<.002
    if f<=250 or f>=556:
        for name,vertices in coordinates.items():
            z=np.asarray(s.objects[name].matrix_world[2])
            dist=float(np.min(vertices@z[:3]+z[3]))
            max_floor=max(max_floor,abs(dist))
            samples+=1
    if f in [1,145,157,169,181,193,205,217,233,241,251,265,289,306,314,316,337,469,491,493,500,517,542,556,565,577,581,589,601,625,641,653,657,673]:
        record[f]=dict(roll_degrees=[round(series[-1],5)for series in roll],
           turn=round(math.degrees(ctrl('FrontCarrier').rotation_euler.z),5),
           lights=lights[0],state=observed,
           leg_cover_edge=[round(a,6) for a in (ctrl('MainDoor_L').matrix_world.translation[:])],
           front_leaf=pose('FrontLeaf_L').round(6).tolist(),main_leaf=pose('MainLeaf_L').round(6).tolist())
s.frame_set(1)
print('SYNC',events,'MISMATCH',len(mismatch),mismatch[:2])
print('RIGID',slip,'FLOOR',max_floor,'ROLL VECTORS',[(np.diff(row).min(),np.diff(row).max()) for row in roll])
assert not mismatch and max_floor<.001 and slip<5e-6
assert all(np.min(np.diff(a))>-.0002 for a in roll)
assert sha(file)==source['sha256']
report=dict(sha256=sha(file),test=sha(__file__),legs_vs_indications=events,mismatch=mismatch,samples=673,
            largest_attachment_error=slip,max_tread_floor_offset=max_floor,contact_samples=samples,
            maxima_degrees_per_frame=[round(float(np.diff(a).max()),4) for a in roll],observations=record,
            notes='Model-space proportions and synthetic cues only. The support endpoint check spans 241–565. Contact measures evaluated tread samples in the studio. No lock or weight switch is inferred.')
with file.with_name('link-check.json').open('x') as fp:json.dump(report,fp,indent=1);fp.write('\n')
