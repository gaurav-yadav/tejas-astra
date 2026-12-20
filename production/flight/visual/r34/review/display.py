"""Recheck seven display selections after reshaping *lower* cheeks in 34.
Compare the retained upper faces by their actual coordinates and UV
corners. The whole-mesh digests and vertex counts of 27 no longer apply.
Keep the historical check unchanged beside its historical source.
"""
import sys,json,hashlib,bpy
from pathlib import Path
origin=Path(__file__).resolve().parent
ev=Path('production/evidence')
src=Path(bpy.data.filepath)
digest=lambda raw:hashlib.sha256(raw).hexdigest()
H=lambda p:digest(p.read_bytes())
load=lambda p:json.loads(p.read_text())
v34=ev/'mac-visual-r34'
approved=load(v34/'study.json')
assert approved['sha256']=='62044b5eb23e187aaa3c4757b8d4eec5c43ade5ae8f48dc827f3f25a9f13cda2'
current=load(src.with_name('study.json'))
assert current['sha256']==H(src)
chain={}
a=current
while True:
    path=ev/a['revision']
    assert H(path/a['file'])==a['sha256']
    chain[a['revision']]=a
    if a['revision']=='mac-visual-r26':break
    b=load(Path(a['direct_parent']).with_name('study.json'))
    assert a['direct_parent_sha256']==b['sha256'] and a['before']==b['after']
    if a['revision']!='mac-visual-r28':assert a['before']['actions']==a['after']['actions']
    else:assert a['delta']['actions']==dict(changed=['AN_TJ_BraceSilhouette','AN_TJ_Roll_Front_L','AN_TJ_Roll_Front_R'],new=[],removed=[])
    a=b
assert chain['mac-visual-r34']==approved
assert current['after']['actions']==approved['after']['actions']
# Remove from the digest input only the additions independently checked
# below. They remain installed throughout the actual playback.
packed={im.name:digest(im.packed_file.data)for im in bpy.data.images if im.packed_file}
def packed_sha(items):return digest(json.dumps(items,sort_keys=True,ensure_ascii=False).encode())
assert packed_sha(packed)==current['after']['packed']==approved['after']['packed']
adds={}
for num in (32,31,27):
    record=chain['mac-visual-r'+str(num)]
    assert len(record['new_data_maps'])==1 and packed_sha(packed)==record['after']['packed']
    name,code=next(iter(record['new_data_maps'].items()))
    assert packed.pop(name)==code and packed_sha(packed)==record['before']['packed']
    adds[name]=code
assert len(packed)==45 and packed_sha(packed)==chain['mac-visual-r26']['after']['packed']
source27=chain['mac-visual-r27']
# Get the upper face comparison used in the local clearance report.
check=origin/'clear.py'
report=load(v34/'panel-check.json')
assert report['source']==approved['sha256'] and H(check)==report['script']
text=check.read_text()
block=text[:text.index('if record[\'sha256\']==art.PARENT:')]
ns={'__file__':str(check)}
exec(compile(block,str(check),'exec'),ns)
kept=ns['protected']()
assert kept==report['retained_upper']
for part,edit in approved['changes']['faces'].items():
    assert len(bpy.context.scene.objects[part].data.vertices)==edit['retained']+edit['added']
mesh=bpy.context.scene.objects['SM_TJ_In_ShoulderKeys_R'].data
paint=bpy.data.materials['M_TJ_V27_RightSurround']
assert paint.users==1 and not paint.animation_data and not paint.node_tree.animation_data
p=paint.node_tree.nodes['Principled BSDF']
tx=p.inputs['Base Color'].links[0].from_node
assert tx.image.users==1 and adds[tx.image.name]==source27['changes']['bitmap']
assert tx.inputs[0].links[0].from_node.uv_map=='Right detail'
assert not p.inputs['Emission Color'].is_linked and p.inputs['Emission Strength'].default_value==0.
art27=origin.parents[1]/'r27'
assert H(art27/'surround.png')==adds[tx.image.name] and H(art27/'marks.js')==source27['changes']['draw']
seen34=[]
uv=mesh.uv_layers['Right detail']
for f in mesh.polygons:
    if mesh.materials[f.material_index]!=paint:continue
    assert len(f.vertices)==8
    x=[uv.data[i].uv.x*768 for i in f.loop_indices]
    y=[(1-uv.data[i].uv.y)*384 for i in f.loop_indices]
    rect=[min(x),min(y),max(x)-min(x),max(y)-min(y)]
    assert max(abs(v-round(v))for v in rect)<.001
    seen34.append(list(map(round,rect)))
assert len(seen34)==4 and sorted(seen34)==sorted(d['rectangle']for d in source27['changes']['paint'].values())
# The four upper and three main surfaces keep their original image and
# timing checks. Require the exact new left vertex count as well.
origin26=origin.parents[1]/'r26/review/display.py'
assert H(origin26)=='1a2a5d89de984dc8357036b60a5d0bccf8c77f9faf45f47be821d9aef84db9a5'
def substitute(s,a,b):
    assert s.count(a)==1
    return s.replace(a,b)
code=origin26.read_text()
code=substitute(code,'here=Path(__file__).parent','here=origin26.parent')
code=substitute(code,"assert study['after']['actions']==read(v21/","assert chain['mac-visual-r28']['before']['actions']==read(v21/")
code=substitute(code,"assert study['after']['packed']==read(v26/","assert packed_sha(packed)==read(v26/")
code=substitute(code,'len(bm.verts)==492','len(bm.verts)==892')
code=substitute(code,'result=dict(upper_right=',"result=dict(original_test=H(origin26),upper_right=")
exec(compile(code,str(origin26),'exec'))
data=dict(source=current['sha256'],script=H(Path(__file__)),historical=source27['sha256'],also_verified=adds,
      retained_upper=kept,mapped_rectangles=seen34,material=paint.name,emission=False,
      limit='Compared retained upper positions, material names, winding and UV corners. Lower geometry changed in 34. Nominal printed details remain provisional.')
src.with_name('paint-check.json').write_text(json.dumps(data,indent=1)+'\n')
