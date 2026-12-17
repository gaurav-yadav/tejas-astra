"""Branch the reviewer correction from the saved P5-r03 file. Background use only.
Rework only the optional linked blend. Hold the shell, positions, all existing
UV values and the entire clean aircraft. The contours are visual estimates.
"""
from pathlib import Path
import json,bpy,math,sys,hashlib,bmesh
from mathutils import Vector as V
rootdir=Path.cwd()
prod=rootdir/'production'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
src=Path(bpy.data.filepath)
assert bpy.app.background and src==prod/'Tejas-P5-r03.blend'
parent=json.loads((prod/'evidence/P5-r03/study.json').read_text())
assert sha(src)==parent['sha256']=='675621234a542a35066794a5a1404a581df55d7fad5f11eefa2a33ab4fa51190'
arg=sys.argv[sys.argv.index('--')+1:];tag=arg[0]
rev='P5-r04'
assert tag.isalnum()
folder=prod if tag=='candidate' else rootdir/'.research/exterior-17/trial'/tag
dest=folder/f'Tejas-{rev}.blend';ev=folder/'evidence'/rev
assert not dest.exists() and not ev.exists()
s=bpy.context.scene
s.frame_set(1)
root=s.objects['TJ • Root']
assert root['revision']=='P5-r03'
lc=bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair']
assert lc.exclude and len(lc.collection.objects)==6
lc.exclude=False;bpy.context.view_layer.update()
def ob(n):return s.objects['SM_TJ_'+n]
def mat(n):return bpy.data.materials['M_TJ_'+n]
a=ob('TankBlend_L')
m=a.data
assert m==ob('TankBlend_R').data and len(m.vertices)==9*12 and m.users==2
wing=ob('Wing_L');shell=ob('TankShell_L')
def surf(o,xyz,dir):
    h,p,*_=o.ray_cast(V(xyz),V(dir))
    assert h
    return p.z
def uvhash(m):
    return hashlib.sha256(str([tuple(a.uv) for a in m.uv_layers['UV_Base'].data]).encode()).hexdigest()
uv=uvhash(m)
# Read the short contact shadow in AW21_0242 and the narrow neck in V05.
# One tapered section, integrated into the same cosmetic blend. The wing
# side spreads a little more than the dark return just above the tank.
xc=-1.341
width=1.0
for j,(r,w) in enumerate([(-1,.10),(-.959,.64),(-.823,.912),(-.596,.977),
               (-.081,1.),(.567,.958),(.798,.79),(.955,.429),(1,.092)]):
    row=[]
    for sign in (1,-1):
        half=[]
        for k,(length,offset,halfwidth,h) in enumerate([(.369,.090,.079,-.026),(.385,.084,.059,.015),
                      (.376,.086,.035,.055),(.553,.049,.046,.134-.048*r),(.726,-.059,.063,None)]):
            x=xc+length*r+offset
            y=sign*halfwidth*width*w
            if h is not None:
                z=surf(shell,(x,y,1.2),(0,0,-1))+h
            else:
                z=surf(wing,(x,y+a.location.y,.3),(0,0,1))-a.location.z+.026
            half.append((x,y,z))
        if sign==1:
            x=xc+.731*r-.059
            row=half+[(x,0,surf(wing,(x,a.location.y,.3),(0,0,1))-a.location.z+.038)]
        else:row+=list(reversed(half))+[(xc+.366*r+.090,0,.293)]
    for i,p in enumerate(row):m.vertices[12*j+i].co=p
# Thin step from airframe paint into the darker shell contact. It is one
# continuous surface shared by the two optional shells.
m.materials.append(mat('ReturnGrey'))
m.materials.append(mat('TankJoin'))
for p in list(m.polygons)[:-2]:
    k=p.index%12
    p.material_index=1 if k in (1,8) else 2 if k in (0,9,2,7) else 0
m.update()
bm=bmesh.new();bm.from_mesh(m)
assert bm.calc_volume(signed=True)>0 and all(e.is_manifold and e.is_contiguous for e in bm.edges)
bm.free()
assert not m.validate() and uvhash(m)==uv
for n in ('TankBlend_L','TankBlend_R'):ob(n)['Artwork']=rev
lc.exclude=True
root['revision']=rev;root['source']=src.name
note=bpy.data.texts['START HERE • Tejas Mk1']
note.from_string(note.as_string().replace('P5-r03',rev))
s.frame_set(1);bpy.context.view_layer.update()
assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=True,packed=False,local=True)
ev.mkdir(parents=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
record=dict(parent)
record.update(revision=rev,source=src.name,source_sha256=sha(src),sha256=sha(dest),original='Tejas-P5-r02.blend',
   added_since_hold=[],changed_since_hold=['SM_TJ_TankBlend_L','SM_TJ_TankBlend_R'],blend_uv_sha256=uv)
record['changes']['tanks'].append('Following review, narrowed and shortened the single, shared visual junction and added a short shaded return. Retained shell position and all original coordinates on the clean aircraft.')
(ev/'study.json').write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n')
assert sha(src)==parent['sha256']
print('SAVE',dest,record['sha256'])
