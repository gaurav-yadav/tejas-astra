"""Photograph visual 09 and 10, setting an unkeyed angle only in the disposable process.
Use -- 10 previewname preview day plateR raisedPlateR. The 'review' tag is for saved selections.
"""
from pathlib import Path
import bpy,sys,json,hashlib
assert bpy.app.background and sys.argv[sys.argv.index('--')+1]=='10'
entry_point=Path(__file__)
survey_file=entry_point.resolve().parents[2]/'r08/survey.py'
sourcetext=survey_file.read_text()
sourcetext=sourcetext[:sourcetext.rindex('exec(compile(recipe,')]
sourcetext=sourcetext[:sourcetext.index('prior=')]+"prior='09'\n"+sourcetext[sourcetext.index('src=Path('):]
try:
    __file__=str(survey_file)
    exec(compile(sourcetext,str(survey_file),'exec'))
finally:
    __file__=str(entry_point)
near=Path.cwd()/'production/evidence/mac-visual-r08/near/registration.json'
profile_keys=json.loads(near.read_text())['views']
matches.update(profile_keys)
landing=Path.cwd()/'production/evidence/mac-visual-r10/brakes/registration.json'
pass_keys=json.loads(landing.read_text())['views']
matches.update(pass_keys)
for side in 'LR':
    q=profile_keys['run'+side]
    bbox=[220,1440,960,648] if side=='R' else [824,211,288,194]
    x,y,w,h=bbox
    matches['crop'+side]=dict(q,crop_xywh=bbox,span=w/q['scale'],
        shift=[(x+.5*w-q['translation'][0])/w,(q['translation'][1]-y-.5*h)/w])
matches['sunCropR']=matches['cropR']
lenses_09=depth_lenses
angles={}
def depth_lenses(inside,outside,open_views):
    lenses_09(inside,outside,open_views)
    for side,sg in [('L',1),('R',-1)]:
        p=(-4.67,sg*.586,2.424)
        near_lenses={
          'plate'+side:((.069,sg,.457),p,1.633,1640,1040),
          'ports'+side:((.025,sg,.817),(-4.62,sg*.553,2.364),.986,1488,1116),
          'late'+side:((-.913,sg,.161),(-4.94,sg*.636,2.458),2.53,1776,1096),
          'broad'+side:((.243,sg,.07),(-4.811,sg*.564,2.418),3.692,1832,972),
          'glanceAft'+side:((.833,sg,.64),p,2.196,1616,1056),
          'aftQuarter'+side:((-1,sg*.596,.215),(-.426,sg*.115,2.043),12.118,1804,1040),
          'streak'+side:((-.405,sg,.065),(-.31,0,2.141),14.514,1984,843)}
        outside.update(near_lenses)
    outside.update(tailAxis=((-1,0,.113),(-4.92,0,2.351),3.74,1640,976),
        tailRoof=((-1.,0,1.387),(-4.66,0,2.48),3.954,1696,1080))
    for k,v in list(outside.items()):
        if k.startswith(('plate','ports','crop','sunCrop','pass1','pass2','run','late','broad','glanceAft','aftQuarter','streak','tailAxis','tailRoof','rearJoin','whole','back','front','rearHi','rise')):
            for tag,ang in [('raised',50.),('part',24.),('low',40.),('high',60.)]:
                name=tag+k[0].upper()+k[1:]
                outside[name]=v
                angles[name]=(k,ang)
def activate(k):
    lens,angle=angles.get(k,(k,0.))
    for side in 'LR':
        plate_ob=bpy.context.scene.objects.get('SM_TJ_AirBrake_'+side)
        if plate_ob is None:
            assert angle==0.
        else:
            assert not plate_ob.animation_data
            plate_ob.rotation_euler.x=radians(angle)
    return lens,angle
fix('    key = paired.get(key,key)','    key = paired.get(key,key)\n    key,brake_pose=activate(key)')
fix('return dict(frame=frame, light=light,','return dict(frame=frame, light=light, air_brakes=brake_pose,')
fix("w,h=(z*(1 if key=='p21' else 2) for z in match['crop_xywh'][2:])","""w,h=(z*(1 if key=='p21' else 2) for z in match['crop_xywh'][2:])
        if key in ('runR','runL','cropR','cropL','sunCropR') or key in pass_keys:
            assert s.frame_current==1 and abs(eye.parent.matrix_world.translation.z+.086)<.00001
            eye.location=eye.parent.matrix_world.inverted() @ Vector(match['eye'])
            if key in ('runR','runL'):w,h=[int(z*(2/match['display_divisor']))for z in match['crop_xywh'][2:]]
            if key=='cropL':w,h=[int(z*6)for z in match['crop_xywh'][2:]]
            if key in pass_keys:w,h=[int(z*3)for z in match['crop_xywh'][2:]]
        if (key=='sunCropR' or key in pass_keys) and light=='day':
            # A harder shadow to check the open slots and the light in the recess.
            # This is an inspection light. No reconstruction of the original sun.
            hard=key=='sunCropR'
            for name in lights:s.objects[name].data.energy*=.09 if hard else .15
            studio.node_tree.nodes['Background'].inputs[1].default_value=.46 if hard else .56
            gradient=studio.node_tree.nodes['Studio falloff'].color_ramp
            gradient.elements[0].color,gradient.elements[1].color=((.665,.717,.807,1),(.35,.39,.48,1))
            sun.rotation_euler=(-Vector((.445,-.338,.965) if hard else (.22,-.19,.789))).to_track_quat('-Z','Y').to_euler()
            sun_data.energy=5.35 if hard else 4.46
            sun_data.angle=radians(.77 if hard else 2.2)""")
fix('bank_registration=sha(plate),','bank_registration=sha(plate),near_registration=sha(near),pass_registration=sha(landing),survey=sha(survey_file),')
exec(compile(recipe,str(base),'exec'))
