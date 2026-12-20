"""Crops in the existing M, P21 and V09 cameras, rendered at a higher pixel density.
Use -- 10 review medium day detailM@337 detailP@337 detailV. No new alignment.
"""
from pathlib import Path
import bpy,sys,hashlib
source_capture=Path(__file__).with_name('capture.py')
assert hashlib.sha256(source_capture.read_bytes()).hexdigest()=='420472fc47e135ec588d57668b05334b9f6ec50c27e8a43a7c62a8412e44eb22'
code_capture=source_capture.read_text()
exec(compile(code_capture[:code_capture.rindex('exec(compile(recipe,')],str(source_capture),'exec'))
cameras={
   'detailM':('bank',(0,0,4000,2668),(2825,1150,507,394),3),
   'detailP':('p21',(1050,100,2200,2100),(1574,1526,455,410),3),
   'detailV':('v09',(266.13861386138615,0,3516.831683168317,1843.960396039604),(1550,604,900,560),2)}
before_crop=depth_lenses
def depth_lenses(inside,outside,open_views):
    before_crop(inside,outside,open_views)
    for name in cameras:outside[name]=outside['plateR']
fix('    key,brake_pose=activate(key)','''    refcrop=cameras[key] if key in cameras else None
    key,brake_pose=activate(refcrop[0] if refcrop else key)''')
fix("    if quality == 'preview':","""    if refcrop:
        assert d.type=='ORTHO'
        name,(x,y,width,height),(u,v,a,b),multiple=refcrop
        d.shift_x=(d.shift_x*width+u+a*.5-x-width*.5)/a
        d.shift_y=(d.shift_y*width+y+height*.5-v-b*.5)/a
        d.ortho_scale*=a/width
        w,h=a*multiple,b*multiple
    if quality == 'preview':""")
fix('base_recipe=sha(base),','base_recipe=sha(base),source_capture=sha(source_capture),')
fix('return dict(frame=frame, light=light,','return dict(frame=frame, light=light,source_inset=refcrop,')
exec(compile(recipe,str(base),'exec'))
