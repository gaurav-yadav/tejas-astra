"""Repeat the 21 integrated scene checks against the 28 aircraft.
Blender -- clean, -- pair, -- combos or -- photos tag width samples cases...
Both short rear edges reuse their neighbouring door action. Check all
evaluated object transforms while counting shared action curves once.
"""
from pathlib import Path
import sys,hashlib,json,bpy
shared=Path('production/flight/motion/combined')
sys.path.insert(0,str(shared.resolve()))
digest=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
imports={'cases':'1c03cb9cf800ae0fafcf67ee957e4c6461ed43b382a136c565054f243a8b11d2',
         'scrub':'a2ac7c2fa4f22cd75162faf7a67689918a6061e7ab7073620b1dbad307435ae2',
         'crosscheck':'53283f9719a670b2ba03b9c8f64fce4e5d6fafc8dc657f95306e4d78ee9c0418',
         'mix':'6bd988fac8911618734d5c269d76fe0d1d6d1097274dd4a03a9c847def7525c2'}
for part,sig in imports.items():assert digest(shared/(part+'.py'))==sig
i=sys.argv.index('--')+1
job=sys.argv[i]
script={'photos':'mix','combos':'crosscheck','clean':'scrub','pair':'scrub'}[job]
if script=='mix':sys.argv.pop(i)
scene=bpy.context.scene
aircraft=Path(bpy.data.filepath)
root28=aircraft.parent
study28=json.loads((root28/'study.json').read_text())
assert digest(aircraft)==study28['sha256'] and study28['revision']=='mac-visual-r28'
assert study28['direct_parent_sha256']=='fe8325460a39cd2f06ddb0d5df525cb5200765e01a73d335e5fb5c7cebf9b1bc'
users28={}
for side28 in 'LR':
    lead=scene.objects['CTRL_TJ_FrontDoor_'+side28]
    other=scene.objects['CTRL_TJ_FrontReturn_'+side28]
    a=lead.animation_data
    b=other.animation_data
    assert a.action==b.action and a.action_slot==b.action_slot
    assert lead.parent==other.parent==scene.objects['TJ • Root']
    users28[a.action.name]=sorted([lead.name,other.name])
fn=shared/(script+'.py')
code=fn.read_text().replace('mac-visual-r21','mac-visual-r28')
code=code.replace('production/evidence/mac-combined-21','production/evidence/mac-visual-r28')
code=code.replace('str(Path(__file__).resolve().parent)','str(shared.resolve())')
code=code.replace('script=sha(__file__),','script=sha(__file__),baseline=imports[script],shared_actions=users28,')
if script=='scrub':
    original='        assert action.name not in actions'
    change="""        if action.name in actions:
            assert action.name in users28
            assert sorted([actions[action.name]['owner'],owner.name])==users28[action.name]
            continue"""
    assert code.count(original)==1
    code=code.replace(original,change)
    code=code.replace("('MainLeaf','FrontLeaf','FrontDoor')","('MainLeaf','FrontLeaf','FrontDoor','FrontReturn')")
    code=code.replace("returns={}","returns={'FrontBrace':endpoint(body[:,index['SM_TJ_FrontBrace']],241,565)}")
if script=='crosscheck':
    original="'MainSupport','MainLeaf','FrontLeaf','FrontDoor'"
    assert code.count(original)==1
    code=code.replace(original,original+",'FrontReturn'")
exec(compile(code,str(fn),'exec'))
