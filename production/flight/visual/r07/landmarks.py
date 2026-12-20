"""Take visible landmarks and bounds from the saved model, in aircraft space.
Only the disposable capture process shows the tank layer. No Blender file is written.
"""
import bpy,os,json,hashlib
assert bpy.app.background
from mathutils import Vector
from pathlib import Path
def digest(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
source=Path(bpy.data.filepath)
assert digest(source)==json.loads((source.parent/'study.json').read_text())['sha256']
w=Path.cwd()/'.research/mac-visual-r07'
s=bpy.context.scene
s.frame_set(1)
root=s.objects['TJ • Root']

layer=bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair']
layer.exclude=False
bpy.context.view_layer.update()
inv=root.matrix_world.inverted()
def pts(name):
 o=s.objects['SM_TJ_'+name]
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 m=e.to_mesh()
 result=[(inv@e.matrix_world)@v.co for v in m.vertices]
 e.to_mesh_clear()
 return result
def mid(v):
 return (sum(v,Vector())/len(v))
def avg(n,idx,d,th=.003):
 v=pts(n);u=max(d*p[idx]for p in v)
 return mid([p for p in v if u-d*p[idx]<th])
points={
 'point':avg('NoseFine',0,1),'radome':avg('Nose',0,1),'rim':avg('Rim',0,-1),
 'fin':avg('Fin',2,1,.001),'canopy':avg('Canopy',2,1,.002),
 'bow':avg('Bow',2,1,.002),'tip':mid(pts('BentCapFace')),
 'elbow':mid(pts('ElbowJoint')),'aft':avg('FinBase',0,-1),'spine':avg('Spine',2,1),
 'fin_lead':max(pts('Fin'),key=lambda v:v.x),'collar':mid(pts('Collar')),
 'upper':avg('AftFrame',2,1,.002),'wheels':Vector((2.725,0,.311)),
 'landing':Vector((2.786,0,.814))}
for side,sg in [('R',-1),('L',1)]:
 for label,name in [('lamp','TipGlass_'),('finBar','FinStrip_'),('bar','ForwardStrip_'),('aftBar','AftStrip_'),('glint','AftLip_')]:
    points[label+side]=mid(pts(name+side))
 for label,name in [('nose','Front_'),('main','Main_')]:
    p=pts(name+side+'Tyre');points[label+side]=Vector([(min(w)+max(w))/2 for w in zip(*p)])
 points['tank'+side]=avg('TankShell_'+side,0,1)
 points['tankEnd'+side]=avg('TankShell_'+side,0,-1)
 points['tipA'+side]=avg('TipCap_'+side,0,-1)
 points['tipF'+side]=avg('TipCap_'+side,0,1)
 points['round'+side]=Vector((3.115,sg*.511,2.058))
 points['flag'+side]=Vector((-4.968,sg*.085,3.118))
 points['break'+side]=Vector((4.82,sg*.46,1.891))
d={n:[round(q,6)for q in v]for n,v in points.items()}

def extents(names):
    v=[p for name in names for p in pts(name)]
    return [[min(a),max(a)]for a in zip(*v)]
ends={
  'nose to nozzle':['Nose','Rim'],
  'nose with fine point to last return':['NoseFine','Rim','RimEdgeReturns','RimInnerRoll'],
  'wing panels':['Wing_L','Wing_R'],
  'wing with caps':['Wing_L','Wing_R','TipCap_L','TipCap_R','TipGlass_L','TipGlass_R'],
  'contact to fin':['Front_LTyre','Main_LTyre','Front_RTyre','Main_RTyre','Fin','FinRear'],
  'canopy':['Canopy'],
  'body only':['Body']}
for side in ('L','R'):
 for name in ('Front_'+side+'Tyre','Main_'+side+'Tyre','ForwardStrip_'+side,'AftStrip_'+side,'FinStrip_'+side):
    ends[name]=[name]
measure={}
for label,names in ends.items():
    dims=extents(names)
    measure[label]=dict(meshes=names,bounds=dims,spans=[b-a for a,b in dims])
    print(label,*[round(b-a,4)for a,b in dims])
assert digest(source)==json.loads((source.parent/'study.json').read_text())['sha256']
result=dict(file=source.name,sha256=digest(source),recipe=digest(__file__),frame=s.frame_current,
  note='Evaluated artwork in model units at parked pose. Endpoints selected by object name. No physical measurements. The displayed height uses tyre contact as zero.',
  root_transform=[list(row) for row in root.matrix_world],extents=measure,
  proxy_points=['roundL','roundR','flagL','flagR','breakL','breakR','wheels','landing'],
  notes='The proxy points estimate visible marks in art coordinates. All other picks are centres of vertices or extreme-point samples on model components. The apparent contour moves with the camera and is not necessarily at that point.')
(w/'measures.json').write_text(json.dumps(result,indent=2)+'\n')
(w/'picks.json').write_text(json.dumps(d,indent=2)+'\n')
