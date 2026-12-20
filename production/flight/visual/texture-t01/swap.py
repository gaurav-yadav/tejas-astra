"""Open a previously built T01 in background Blender, swap its livery only and
save a separate scratch copy. The source stays byte-identical. See README.md.
"""
import bpy,hashlib,json,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import livery

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def data():
    return {i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images
            if i.packed_file and i.name.startswith(livery.LABEL)}

skin,tag=sys.argv[sys.argv.index('--')+1:]
assert bpy.app.background and re.fullmatch('[a-z][0-9]{1,2}',tag)
src=Path(bpy.data.filepath)
path=Path.cwd()/'.research/texture-t01'/tag
target=path/'Tejas-Mk1-texture-t01.blend'
assert src.is_relative_to(Path.cwd()) and not target.exists() and not (path/'study.json').exists()
doc=json.loads((src.parent/'study.json').read_text())
assert doc['study']=='texture-t01' and sha(src)==doc['sha256']
before=data()
assert before==doc['packed_additions']
assert doc['livery']['skin']!=skin
proof=livery.select(skin)
after=data()
assert set(after)==set(before)
changed=sorted(k for k in before if before[k]!=after[k])
assert all(k.startswith(livery.LABEL+'Livery ') for k in changed)
assert all(d==after[k] for k,d in before.items() if k not in changed)
doc.update(livery=proof,packed_additions=after,
           swap=dict(previous=doc['sha256'],from_skin=doc['livery']['skin'],changed_images=changed,
                     script=sha(Path(__file__))))
path.mkdir(parents=True,exist_ok=True)
result=bpy.ops.wm.save_as_mainfile(filepath=str(target),copy=True,compress=True,relative_remap=False,check_existing=False)
assert result=={'FINISHED'} and sha(src)==doc['sha256']
doc.update(sha256=sha(target))
(path/'study.json').write_text(json.dumps(doc,indent=1,ensure_ascii=False)+'\n')
print('Saved',target.name,doc['sha256'],changed)
