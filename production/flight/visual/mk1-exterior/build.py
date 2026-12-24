"""Branch an exact local save in background Blender.
Use build.py -- new-name parent-sha256 module [module ...] in a fresh process.
No live scene or input is written. The project histories record the reviewed files.
"""
import bpy
from pathlib import Path
import sys, os, hashlib, json, importlib, re
from datetime import datetime, timezone

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
WORK=ROOT/'.research'/'mk1-exterior'
MODELS=WORK/'models'
sys.path.insert(0,str(HERE))
sys.dont_write_bytecode=True
def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()

def run():
    label,parent,*sections=sys.argv[sys.argv.index('--')+1:]
    assert __debug__ and bpy.app.background and bpy.app.version==(5,1,1)
    assert re.fullmatch(r'[a-z][a-z0-9-]*',label) and sections and len(set(sections))==len(sections)
    src=Path(bpy.data.filepath).resolve(strict=True)
    assert src.is_relative_to(ROOT) and src.suffix=='.blend' and sha(src)==parent
    out=MODELS/(label+'.blend')
    record=out.with_suffix('.json')
    assert not out.exists() and not record.exists()
    root=ROOT/'Tejas-Mk1.blend'
    starting=sha(root)
    s=bpy.context.scene
    tanks=bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair']
    def guard():
        assert (s.frame_current,s.frame_start,s.frame_end)==(1,1,673)
        assert s.render.fps==24 and len(bpy.data.actions)==32 and s.camera.name=='Review • Eye'
        assert tanks.exclude and not bpy.data.libraries
        return dict((a.name,a.parent.name if a.parent else None) for a in s.objects)
    init=guard()
    data=dict(tag=label,parent=src.name,upstream=parent,file=out.name,blender=bpy.app.version_string,
              modules=sections,changes={},hashes={'build.py':sha(Path(__file__))})
    for mod in sections:
        assert re.fullmatch('[a-z][a-z0-9_]*',mod)
        path=HERE/(mod+'.py')
        assert path.is_file()
        loaded=importlib.import_module(mod)
        assert Path(loaded.__file__).resolve()==path
        print('Applying',mod,flush=True)
        data['changes'][mod]=loaded.apply()
        bpy.context.view_layer.update()
        guard()
    for mod in list(sys.modules.values()):
        f=getattr(mod,'__file__',None)
        if f and Path(f).parent==HERE and str(f).endswith('.py'):
            data['hashes'][Path(f).name]=sha(Path(f))
    final=guard()
    assert all(final.get(k,'__missing')==v for k,v in init.items())
    data['added']=sorted(set(final)-set(init))
    assert all(n.startswith('SM_TJ_')and final[n] for n in data['added'])
    for n in data['added']:
        obj=s.objects[n]
        if obj.type=='MESH':
            assert obj.data.uv_layers.active,n
    data['objects']=len(final)
    data['saved_utc']=datetime.now(timezone.utc).isoformat()
    s['Exterior study']=label+' / LA-5097 / exterior art'
    json.dumps(data,allow_nan=False)
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
    assert sha(src)==parent and sha(root)==starting
    data['sha256']=sha(out)
    record.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print('SAVED',out.name,data['sha256'],data['objects'],'objects')

if __name__=='__main__':
    run()
