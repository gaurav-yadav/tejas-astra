"""Use the archived orthographic compositions for M, P, V09, LA-5021 and the
two rollout frames. Hold the camera relative to the body for both files.
Framing of grounded poses follows the 20 stance correction. No photo textures.
"""
from pathlib import Path
import sys,json,bpy
from mathutils import Matrix,Vector
from bpy_extras.object_utils import world_to_camera_view
idx=sys.argv.index('--')+4
jobs=sys.argv[idx:]
sys.argv[idx:]=['plateR:1']
sys.path.insert(0,str(Path.cwd()/'production/flight/motion'))
import capture as c
from capture import r,s,root,cam,sha
r.use_persistent_data=False
path=Path('production/evidence/mac-visual-r10/v10')
ref=Path('References')
files={
    'M':('day-detailM@337','detailM@337',337,'Finish-19/MoD-LA5018-first.jpg',[2825,1150,507,394]),
    'P':('day-detailM@337','detailP@337',337,'Finish-19e/MoD-LA5020.jpg',[1574,1526,455,410]),
    'V':('day-detailM@337','detailV',1,'AviationWall/AW_00-39.jpg',[1550,604,900,560]),
    'R':('day-sunCropR','sunCropR',601,'Finish-19f/AFP-LA5021.jpg',[220,1440,960,648]),
    'L':('day-cropR','cropL',1,'Finish-19f/LA5021-port.jpg',[824,211,288,194]),
    'A':('day-pass18','pass19',601,'Airbrakes-19/Ankit-19.400.png',[149,1017,646,252]),
    'B':('day-pass18','pass21',601,'Airbrakes-19/Ankit-21.400.png',[78,972,592,277])}
dg=bpy.context.evaluated_depsgraph_get()
def picks(side,crop):
    plate=s.objects['SM_TJ_AirBrake_'+side]
    strip=s.objects['SM_TJ_AftStrip_'+side]
    def position(ob,v):return ob.matrix_world@v.co
    def nearest(x,z):
        vertices=plate.data.vertices
        coord=[root.matrix_world.inverted()@position(plate,v) for v in vertices]
        i=min(range(len(coord)),key=lambda i:(coord[i].x-x)**2+(coord[i].z-z)**2)
        return position(plate,vertices[i])
    def project(p):
        v=world_to_camera_view(s,cam,p)
        return [round(v.x*crop[2],3),round((1.-v.y)*crop[3],3)]
    mark=s.objects.get('SM_TJ_AftInset_'+side)
    pts=[nearest(-4.27,2.195),nearest(-5.008,2.194),nearest(-5.008,2.515),
         sum((position(strip,v)for v in strip.data.vertices),Vector())/len(strip.data.vertices)]
    if mark:pts.append(position(mark,mark.data.vertices[-1]))
    return [project(x)for x in pts]
for k in jobs:
    record,orig,f,local,crop=files[k]
    source=path/(record+'.json')
    data=json.loads(source.read_text())['photos'][orig+'-day.png']
    assert data['sha256']==sha(path/(orig+'-day.png'))
    prev=data['recipe']
    assert prev['type']=='ORTHO'
    s.frame_set(f)
    assert prev['frame']==f or (f==601 and prev['frame']==1)
    delta=0 if f==337 else -.18
    assert abs(root.matrix_world.translation.z-(-.03 if f==337 else -.266))<.000002
    c.light(False,False)
    s.camera=cam
    cam.data.type='ORTHO'
    cam.data.ortho_scale=prev['span']
    cam.data.shift_x,cam.data.shift_y=prev['shift']
    adjusted=Matrix.Translation((0,0,delta))@Matrix(prev['transform'])
    cam.matrix_world=adjusted
    bpy.context.view_layer.update()
    assert max(abs(a-b) for u,v in zip(cam.matrix_world,adjusted)for a,b in zip(u,v))<1.e-5
    w,h=prev['resolution']
    r.resolution_x=c.width
    r.resolution_y=2*round(c.width*h/w/2)
    side='L'if cam.location.y>0 else 'R'
    dest=c.out/f'{k}-{f:04d}.png'
    r.filepath=str(dest)
    bpy.ops.render.render(write_still=True)
    meta=dict(lens=k,frame=f,size=[r.resolution_x,r.resolution_y],light='day',source=c.info['sha256'],
              samples=s.cycles.samples,transform=[list(row)for row in cam.matrix_world],offset=delta,
              span=cam.data.ortho_scale,shift=list(prev['shift']),capture=sha(__file__),
              base=sha(c.__file__),image=sha(dest),origin=str(source),registration=sha(source),
              prior_view=orig,photo=local,photo_digest=sha(ref/local),crop=crop,side=side,
              projected=picks(side,crop) if f!=601 else [])
    dest.with_suffix('.json').write_text(json.dumps(meta,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
