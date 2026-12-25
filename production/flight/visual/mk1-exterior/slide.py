"""V52 · Expose a longer, bright section of the drawn nose leg in flight.

Visual offsets in existing art coordinates. Keep the old wheel path and
nose-turn keys. The split, overlap and timing are illustrative.
"""
from mathutils import Vector, Quaternion
import bpy
from stance import bag
from audit import fcurve, sig

RISE=.153
SWEEP=-.166


def follow(ob,arm,indices):
    assert not ob.modifiers
    hook=ob.modifiers.new('Upper seat','HOOK')
    hook.object=arm
    hook.matrix_inverse=arm.matrix_world.inverted()@ob.matrix_world
    hook.vertex_indices_set(indices)
    hook.falloff_type='NONE'


def write(ob,points):
    curves=bag(ob).fcurves
    assert ob.animation_data.action.users==1
    assert not any(f.data_path.startswith('delta_')for f in curves)
    old=sig([fcurve(f)for f in curves])
    for i in (0,2):
        curve=curves.new('delta_location',index=i)
        curve.keyframe_points.add(len(points))
        for k,(t,v) in zip(curve.keyframe_points,points,strict=True):
            k.co=t,v[i]
            k.interpolation='BEZIER'
            k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
        curve.update()
    assert old==sig([fcurve(f)for f in curves if not f.data_path.startswith('delta_')])
    return dict(name=ob.animation_data.action.name,preserved=old,count=len(points))


def apply():
    s=bpy.context.scene
    arm=s.objects['CTRL_TJ_FrontSupport']
    car=s.objects['CTRL_TJ_FrontCarrier']
    assert arm.parent==s.objects['TJ • Root'] and car.parent==arm
    assert arm.rotation_mode=='QUATERNION' and not arm.constraints and not car.constraints
    assert car.matrix_parent_inverse.to_quaternion().angle<.00001
    # The four upper rings stay inside the original collar. One
    # continuous strip of polished metal lengthens below them.
    shaft=s.objects['SM_TJ_V3_NoseStroke']
    assert len(shaft.data.vertices)==724 and shaft.parent==car
    follow(shaft,arm,list(range(7*28,11*28)))
    # Retain a small step over the .071 radius upper post, behind
    # the open returns. The original collar clips the moving edges.
    band=s.objects['SM_TJ_NoseBand4'].data
    assert band.users==1 and abs(band.bevel_depth-.089)<1e-6
    band.bevel_depth=.076
    for sd in 'LR':
        # The top of each diagonal stays on the collar as the bright
        # sleeve appears. The lower endpoint stays on its wheel carrier.
        ob=s.objects['SM_TJ_UpperFork_'+sd]
        assert len(ob.data.splines[0].points)==2 and ob.parent==car
        follow(ob,arm,[1])
    channels=bag(arm).fcurves
    q=[channels.find('rotation_quaternion',index=j)for j in range(4)]
    z=channels.find('location',index=2)
    # Follow the original unloaded displacement, and draw the telescoping
    # portion back inside its sleeve as the leg turns into the opening.
    upper=[];lower=[]
    times=[193,217]+[i/2. for i in range(528,573)]+[i/2. for i in range(1040,1085)]+[577,601]
    for t in times:
        r=Quaternion(tuple(f.evaluate(t)for f in q)).normalized()
        amount=min(1.,max(0.,(1.743-z.evaluate(t))/.236))
        u=min(1.,max(0.,(abs(r.y)-.002)/.253))
        d=RISE*amount*(1.-u*u*(3.-2.*u)) if t not in (193,601) else 0.
        offset=Vector((SWEEP*d,0,d))
        upper.append((t,r@offset))
        lower.append((t,-offset))
    data=dict(upper=write(arm,upper),lower=write(car,lower),
              shift=RISE,sweep=SWEEP)
    s.frame_set(2)
    s.frame_set(1)
    return data
