"""Local second pass, started from the previous integrated file. Run in background
Blender on the original H01-V1 study from this folder with -- label module ... .
Only label v1b writes to the top level. The other labels are separate studies.
"""
import bpy,json,sys,hashlib,importlib,re
from pathlib import Path
C=Path(__file__).resolve().parent
E=C.parents[2]/'evidence'/'h01-v1'
P=E.parents[2]
sys.path.insert(0,str(C))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
src=Path(bpy.data.filepath).resolve()
study=json.loads((E/'study.json').read_text())
assert src==E/study['file'] and bpy.app.background
assert sha(src)==study['sha256']==json.loads((E/'reopen.json').read_text())['sha256']
assert sha(P/'Tejas-Mk1.blend')==study['direct_parent_sha256']
for f,h in study['scripts'].items():assert sha(C/f)==h
s=bpy.context.scene
tag,*mods=sys.argv[sys.argv.index('--')+1:]
assert re.fullmatch(r'[a-z]+[a-z0-9-]*',tag)
allowed='cavities slot_art drape_art nose_paint cheek_ink conform'.split()
assert mods and set(mods)<=set(allowed) and len(set(mods))==len(mods)
approved=tag=='v1b'
out=E if approved else E/'iterations'/tag
out.mkdir(exist_ok=True,parents=True)
file=out/('Tejas-Mk1-H01-V1b.blend' if approved else study['file'])
doc=out/('study-b.json' if approved else 'study.json')
assert not file.exists() and not doc.exists()
study['upstream_sha256']=study.pop('direct_parent_sha256')
study.update(study=tag,revision='H01-V1b',parent=src.name,direct_parent_sha256=sha(src),
             file=file.name,polish=mods)
study['scripts']['revise.py']=sha(Path(__file__))
for n in mods:
    print('Applying',n,flush=True)
    m=importlib.import_module(n)
    assert Path(m.__file__).parent==C and s.frame_current==1
    study['scripts'][n+'.py']=sha(C/(n+'.py'))
    study['notes'][n]=m.apply()
    bpy.context.view_layer.update()
    assert s.frame_current==1 and len(bpy.data.actions)==32 and len(s.objects)==study['objects']
    assert s.camera.name=='Review • Eye' and not bpy.data.libraries
    assert bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair'].exclude
    json.dumps(study)
s['Exterior study']='H01-V1b / '+tag+' / independent review follow-up to V1'
bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
assert sha(src)==study['direct_parent_sha256'] and sha(P/'Tejas-Mk1.blend')==study['upstream_sha256']
study['sha256']=sha(file)
doc.write_text(json.dumps(study,indent=2,ensure_ascii=False)+'\n')
print('SAVED',file,study['sha256'])
