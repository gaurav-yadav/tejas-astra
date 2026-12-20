"""Portable close inspection light for the already saved poses.
This is an inspection rig only. All surfaces and obstructions stay in place.
A light at the camera and a close perspective lens give a view into the bay.
"""
from pathlib import Path
import bpy
assert bpy.app.background
base=Path(__file__).with_name('photograph.py')
def inspection_lenses(inside, frames, inspection):
    def put(name,origin,target,fov,frame,power,width):
        inside[name]=(origin,target,fov,1552,1068)
        frames[name]=frame
        inspection[name]=power,width
    for side,y in [('L',1),('R',-1)]:
        put('foot'+side,(3.032,.139*y,2.361),(3.383,.135*y,2.168),50,1,1.34,.105)
        put('upper'+side,(-1.48,.431*y,1.243),(-1.736,.483*y,1.932),91,274,6.9,.31)
        put('slot'+side,(-1.421,.489*y,1.196),(-.788,.537*y,1.673),87,265,6.3,.24)
        put('backDoor'+side,(-2.231,.566*y,1.043),(-1.012,.692*y,.995),83,241,10.5,.45)
        put('leaf'+side,(-1.462,.506*y,1.755),(-1.855,.383*y,1.089),92,274,4.6,.23)
        put('inset'+side,(-1.754,.885*y,1.271),(-.974,.655*y,.989),94,241,3.9,.255)
        put('noseInset'+side,(2.958,-.127*y,1.12),(2.433,.197*y,1.322),86,241,2.8,.21)
    put('frontRoof',(1.776,.028,.809),(2.898,0,1.673),76,245,12,.43)
    put('frontIn',(3.425,-.04,.719),(3.534,0,1.749),78,246,9,.32)
frames={}
inspection={}
recipe=base.read_text()
def hook(point,extra):
    global recipe
    assert recipe.count(point)==1
    recipe=recipe.replace(point,extra)
hook('for item in jobs:split_job(item)','inspection_lenses(inside,frames,inspection)\nfor item in jobs:split_job(item)')
hook('if pose is not None:frame=pose','frame=frames.get(key,frame)\n    if pose is not None:frame=pose')
hook("    if quality == 'preview':","""    assert key in inspection and light=='day'
    sky_data.energy,sky_data.size=inspection[key]
    sky_data.size_y=sky_data.size*.62
    window.location=eye.location.copy()
    window.rotation_euler=eye.rotation_euler.copy()
    if quality == 'preview':""")
hook("return dict(frame=frame, light=light,","return dict(frame=frame, light=light,inspection_lamp='on lens',lamp_rectangle=[sky_data.size,sky_data.size_y],")
hook('script=sha(Path(__file__)),quality=quality','script=sha(Path(__file__)),base_recipe=sha(base),quality=quality')
exec(compile(recipe,str(base),'exec'))
