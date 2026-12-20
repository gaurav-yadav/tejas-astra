"""Selected r21, one local change on the handhold."""
import bpy
import thumb

PARENT='b3448e1fab019f2a014a25a5a3d0be101e621e9718b42c5b29e3ab3d06997e94'
SCOPE='Shallower rounded grip face. The rest of the grip, displays, camera and all animations carry forward. Visual only.'

def apply():
    assert bpy.context.scene['Mac study']=='mac-visual-r21'
    return thumb.revise()

def validate(a,b):
    result={}
    for k,v in a.items():
        if k!='shapes':assert b[k]==v,k
        if not isinstance(v,dict):continue
        assert set(v)==set(b[k])
        changed=sorted(n for n,x in v.items()if b[k][n]!=x)
        assert changed==([thumb.NAME]if k=='shapes'else []),(k,changed)
        result[k]=dict(changed=changed,new=[],removed=[])
    return result
