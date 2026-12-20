"""Port rim and loop from the seat, the ground and a pair of lower
camera positions. See the full W projection for the reference comparison.
The two lower cameras are diagnostic alternatives, never a new match."""
from pathlib import Path
import math,json,hashlib,sys
import bpy
from mathutils import Vector,Matrix
where=Path('production/flight')
sys.path[:0]=[str((where/k).resolve()) for k in ['cockpit','motion']]
import views
sha=lambda x:hashlib.sha256(Path(x).read_bytes()).hexdigest()
views.LOOKS.update(port=(47,-29,68),close=(47,-31,33),lift=(38,18,95),
                   hinge=(-47,-29,68),across=(-32,20,102))
j=sys.argv.index('--')+4
work=sys.argv[j:]
sys.argv[j:]=['forward:1']
import capture as c
from capture import cam,root,s,r,out
r.use_persistent_data=False
c.lenses.update(
    seam=((-.12,1,.27),(3.23,.40,2.423),1.18),
    seamR=((- .12,-1,.27),(3.23,-.40,2.423),1.18),
    profile=((.64,.86,-.21),(3.13,-.379,3.113),1.29),
    edge=((.43,.97,-.06),(2.897,-.374,3.106),1.755),
    back=((.55,-1,-.46),(3.07,-.365,3.08),1.64),
    leftWide=((.33,1,-.035),(3.1,-.07,2.772),3.344),
    rightWide=((.33,-1,-.035),(3.1,-.07,2.772),3.344))
# Preserve these two diagnostic cameras across both studies. Refit framing
# to ten approximate WAC landmarks under fixed elevation and perspective
# assumptions. Use these only to show how sight lines can change, retaining
# the original W and Wflat projections as the primary comparisons.
test={'low':[.9811,-.28,-.005,1120.9898,868.9834,490.9075,.46],
      'below':[.9941,-.38,.0313,1121.1289,875.0932,464.5331,.46]}
def lower(label,f):
    assert f==73
    s.frame_set(f)
    s.camera=cam
    c.light(False,False)
    c.tanks.exclude=True
    d=cam.data
    a,e,t,scale,x,y,depth=test[label]
    sin,cos=math.sin,math.cos
    normal=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
    right=Vector((cos(a),sin(a),0))
    up=normal.cross(right)
    rot=Matrix([cos(t)*right+sin(t)*up,-sin(t)*right+cos(t)*up,normal]).transposed()
    cam.location=Vector((3.50,-.56,2.76))+normal/depth
    cam.rotation_euler=rot.to_euler()
    d.sensor_fit='HORIZONTAL'
    d.type='PERSP'
    d.lens=36*scale/(depth*1496)
    d.shift_x=(748-x)/1496
    d.shift_y=(y-552)/1496
    r.resolution_y=2*round(c.width*1104/1496/2)
    bpy.context.view_layer.update()
    path=out/(label+'-%04d.png'%f)
    assert not path.exists()
    r.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    record=dict(source=c.info['sha256'],image=sha(path),lens=label,frame=f,samples=s.cycles.samples,
        size=[r.resolution_x,r.resolution_y],projection=d.type,shift=[d.shift_x,d.shift_y],
        span=None,lens_mm=d.lens,transform=[list(row) for row in root.matrix_world.inverted()@cam.matrix_world],
        capture=sha(c.__file__),parameters=test[label],purpose='Sensitivity to viewpoint only')
    r.resolution_y=c.width*9//16
    d.shift_x=d.shift_y=0.
    path.with_suffix('.json').write_text(json.dumps(record,indent=1)+'\n')
for spec in work:
    label,words=spec.split(':')
    for number in words.split(','):
        f=int(number)
        if label in test:lower(label,f)
        else:c.capture(label,f)
        k=label.replace('!','Rake')+'-%04d'%f
        path=out/(k+'.json')
        record=json.loads(path.read_text())
        assert record['source']==c.info['sha256'] and record['image']==sha(path.with_suffix('.png'))
        assert record['frame']==f and record['lens']==label.rstrip('!')
        if label in views.LOOKS:record.update(eye=views.EYE,angles=views.LOOKS[label])
        record.update(port_script=sha(__file__),view_script=sha(views.__file__))
        path.write_text(json.dumps(record,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
