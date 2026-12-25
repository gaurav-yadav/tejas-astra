"""V52 · Follow the upper and lower mesh ends on a reopened game asset.

This is a visual motion regression check in model coordinates. The scene
is evaluated at existing keys and between them. No asset writes here.
"""
from pathlib import Path
import json
import sys
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from audit import fcurve, values, sig, sha
from interfaces import Pose


def original(ob,reference):
    ad=ob.animation_data
    action=ad.action
    layer,=action.layers
    strip,=layer.strips
    bag,=strip.channelbags
    own=[fcurve(c)for c in bag.fcurves if c.data_path!='delta_location']
    extra=[c for c in bag.fcurves if c.data_path=='delta_location']
    assert [c.array_index for c in extra]==[0,2]
    assert all(not c.modifiers and not c.mute for c in extra)
    assert all(len(c.keyframe_points)==94 for c in extra)
    settings=values(action)
    if ob.name.endswith('Carrier'):
        # The automatic action range grows to include the offset.
        # Recover the key range of the one original steering curve.
        assert not action.use_frame_range and settings['frame_range']==[145.,601.]
        keys=[k['co'][0] for c in own for k in c['keys']]
        settings['frame_range']=[min(keys),max(keys)]
        assert settings['frame_range']==[145.,193.]
    digest=sig([settings,[values(layer)],[[layer.name,bag.slot_handle,own]]])
    assert digest==reference[action.name]['digest']
    return digest


def main():
    assert bpy.app.background
    path=Path(bpy.data.filepath)
    home=HERE.parents[3]/'.research/mk1-exterior'
    assert path.parent==home/'models'
    tests=home/'tests'
    s=bpy.context.scene
    g=bpy.context.evaluated_depsgraph_get()
    base=json.loads((tests/'v1c-audit.json').read_text())['actions']
    arm=s.objects['CTRL_TJ_FrontSupport']
    carrier=s.objects['CTRL_TJ_FrontCarrier']
    assert carrier.parent==arm
    shaft='SM_TJ_V3_NoseStroke'
    links=['SM_TJ_UpperFork_'+sd for sd in 'LR']
    for ob in [shaft]+links:
        ref=s.objects[ob]
        mod,=ref.modifiers
        assert ref.parent==carrier and mod.type=='HOOK' and mod.object==arm
        assert mod.show_viewport and mod.show_render and mod.strength==1.
    info=dict(sha256=sha(path),script=sha(Path(__file__)),base=[original(ob,base) for ob in (arm,carrier)])
    visible={o.name for o in arm.children_recursive}
    frames={1,145,157,169,181,337,469,601,625,673}
    for a,b in ((193,287),(519,601)):
        frames.update(i/2 for i in range(2*a,2*b+1))
    for a,b in ((264,286),(520,542)):
        frames.update(i/4 for i in range(4*a+1,4*b,2))
    loose=[];hook_error=drift=0.;travel=[]
    for t in sorted(frames):
        pose=Pose(s,g,t,visible,[])
        body=pose.inverse@arm.evaluated_get(g).matrix_world
        low=pose.inverse@carrier.evaluated_get(g).matrix_world
        fixed=arm.evaluated_get(g)
        # Compare the carrier with the unmodified rotation, keyed
        # location and original rest offset. Steering stays independent.
        expected=fixed.location+fixed.rotation_quaternion.normalized()@Vector((.18,0.,-.893))
        drift=max(drift,(expected-low.translation).length)
        travel.append((body.translation-fixed.location).length)
        tube=pose.surface(shaft)
        assert len(tube.points)==724
        if t==1:
            stationary=[body.inverted()@v for v in tube.points]
            moving=[low.inverted()@v for v in tube.points]
        for i,v in enumerate(tube.points):
            target=body@stationary[i] if 196<=i<308 else low@moving[i]
            hook_error=max(hook_error,(target-v).length)
        leg=pose.surface('SM_TJ_FrontLeg')
        ears=pose.surface('SM_TJ_V3_NoseLeg_Ears')
        for part in links:
            edge=pose.surface(part)
            for other,name in ((leg,'post'),(ears,'foot')):
                if not edge.tree.overlap(other.tree):loose.append([t,part,name])
        if not leg.tree.overlap(tube.tree):loose.append([t,shaft,'head'])
    info.update(samples=len(frames),loose=loose,carrier_drift=drift,shaft_error=hook_error,
                max_extension=max(travel),scope='Visible game art only. Reopened post, fork and carrier samples.')
    s.frame_set(1)
    assert sha(path)==info['sha256']
    print('SLIDE',info['samples'],info['max_extension'],drift,hook_error,len(loose),loose[:3])
    dest=tests/(path.stem+'-slide.json')
    if dest.exists():assert json.loads(dest.read_text())==info
    else:dest.write_text(json.dumps(info,indent=2)+'\n')

if __name__=='__main__':main()
