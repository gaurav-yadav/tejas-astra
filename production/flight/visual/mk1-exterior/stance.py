"""V20 • Visual main-wheel stance for this game model.

The two runway views and a parked front view motivate the down pose.
The intermediate poses are an artistic blend. The old key paths, wheel
roll and fully stowed cover positions remain intact. No physical model.
"""
import bpy
from math import radians
from mathutils import Vector, Quaternion, Euler
from audit import fcurve,sig

# Distances in the existing art scene. The correction decreases as the
# existing movement carries each wheel inward, reaching zero before stow.
INWARD=.195
AFT=.106
TILT=(3.5,3.25,17.55)
TRAVEL=.351


def bag(ob):
    ad=ob.animation_data
    assert ad.action.users>=1 and len(ad.action.layers)==1
    layer=ad.action.layers[0]
    assert len(layer.strips)==1
    return layer.strips[0].channelbag(ad.action_slot)


def apply_side(scene,side,sign):
    arm=scene.objects['CTRL_TJ_MainSupport_'+side]
    wheel=scene.objects['CTRL_TJ_MainWheel_'+side]
    assert arm.rotation_mode=='QUATERNION' and wheel.rotation_mode=='XYZ'
    assert wheel.parent==arm and arm.parent.name=='TJ • Root'
    assert arm.matrix_parent_inverse.is_identity
    assert not arm.constraints and not wheel.constraints
    original={}
    for ob in (arm,wheel):
        curves=bag(ob).fcurves
        assert not any(f.data_path.startswith('delta_')for f in curves)
        original[ob.name]=sig([fcurve(f)for f in curves])
    armcurves=bag(arm).fcurves
    turns=[armcurves.find('rotation_quaternion',index=j)for j in range(4)]
    moves=[armcurves.find('location',index=j)for j in range(3)]
    times=[float(p.co.x) for p in moves[0].keyframe_points]
    assert all([float(p.co.x)for p in c.keyframe_points]==times for c in turns+moves)
    scene.frame_set(1)
    rel=arm.matrix_world.inverted()@wheel.matrix_world
    assert rel.to_3x3().is_identity or rel.to_quaternion().angle<.0001
    centre=rel.translation.copy()
    down=arm.location.y+centre.y
    assert abs(down-sign*1.353)<.00002
    # A turn about the centre moves the upper cover away from the belly
    # while keeping its original painted rim and the two braces together.
    # The opposite wheel rotation retains the tyre axis and spin.
    samples=[]
    for i,t in enumerate(times):
        q=Quaternion(tuple(c.keyframe_points[i].co.y for c in turns)).normalized()
        y=moves[1].keyframe_points[i].co.y+(q@centre).y
        d=max(0.,(down-y)*sign)
        blend=max(0.,1.-d/TRAVEL)**1.78
        x,y,z=TILT
        local=Euler(tuple(radians(x*blend)for x in (sign*x,y,sign*z))).to_quaternion()
        extra=(q@local@q.inverted()).normalized() if blend else Quaternion()
        motion=q@(centre-local@centre)-Vector((AFT,sign*INWARD,0.))*blend
        samples.append((t,(*motion,*extra,*local.inverted().to_euler())))
    # Hold constant stretches with their end keys.
    use=[a for i,a in enumerate(samples)
         if i==0 or i==len(samples)-1 or not samples[i-1][1]==a[1]==samples[i+1][1]]
    channels=[(arm,'delta_location',i)for i in range(3)]
    channels+=[(arm,'delta_rotation_quaternion',i)for i in range(4)]
    channels+=[(wheel,'delta_rotation_euler',i)for i in range(3)]
    for j,(ob,path,index) in enumerate(channels):
        curve=bag(ob).fcurves.new(path,index=index)
        curve.keyframe_points.add(len(use))
        for p,(t,row) in zip(curve.keyframe_points,use):
            p.co=(t,row[j])
            p.interpolation='BEZIER'
            p.handle_left_type=p.handle_right_type='AUTO_CLAMPED'
        curve.update()
    for ob in (arm,wheel):
        assert original[ob.name]==sig([fcurve(f)for f in bag(ob).fcurves
                                        if not f.data_path.startswith('delta_')])
    return dict(offset=INWARD,aft=AFT,lean=TILT,keys=len(use),existing=original,
                actions=[ob.animation_data.action.name for ob in (arm,wheel)])


def edge_relief(scene,side,sign):
    # Keep the two loops clear of the tyre in both the new down view
    # and the old tucked view. Move complete cross sections, including
    # the small clip. The returns at each end retain their seats.
    arc=scene.objects['SM_TJ_V4_MainLine_'+side].data
    assert len(arc.vertices)==284 and arc.users==1
    def shift(i,n,x,y,z):
        for v in arc.vertices[i:i+n]:
            v.co+=Vector((x,sign*y,z))
    for i,offset in enumerate((
            (.000,0.,.000),(.000,0.,.000),(.000,0.,.000),
            (.004,-.006,.004),(-.004,-.023,.003),(-.013,-.058,.000),
            (-.024,-.049,-.002),(-.020,-.022,-.003),(-.005,-.004,.000))):
        shift(10*i,10,*offset)
    for i,offset in enumerate((
            (.000,0.,.000),(.000,0.,.000),(.000,0.,.000),
            (-.001,-.007,.002),(-.005,-.022,.001),(-.013,-.032,0.),
            (-.024,-.034,.000),(-.019,-.021,.000),(.000,0.,.000))):
        shift(100+8*i,8,*offset)
    shift(172,32,-.004,-.022,.002)
    # Hide the turn inside the original inner cap. Keep the centre
    # almost concentric at both ends of the animated movement.
    axle=scene.objects['SM_TJ_Axle_'+side].data
    assert len(axle.vertices)==32 and axle.users==1
    for v in axle.vertices:
        v.co.x-=.024
        v.co.z+=.004
    # The buried ends at the cap nearly coincide under roll. Recess
    # just the tyre-facing face of the non-spinning inner sleeve.
    cap=scene.objects['SM_TJ_MainInnerCap_'+side].data
    assert cap.users==1 and len(cap.splines)==1
    a,b=cap.splines[0].points
    assert abs((b.co.xyz-a.co.xyz).length-.121)<.004
    b.co=b.co.lerp(a.co,.031)
    for mesh in (arc,axle):
        mesh.update()
        assert not mesh.validate()


def apply():
    s=bpy.context.scene
    for side,sg in [('L',1),('R',-1)]:
        edge_relief(s,side,sg)
    result={side:apply_side(s,side,sign) for side,sign in [('L',1),('R',-1)]}
    s.frame_set(2)
    s.frame_set(1)
    return result
