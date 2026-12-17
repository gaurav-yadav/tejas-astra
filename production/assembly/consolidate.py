"""Consolidate the user's reviewed P4-r09 in an isolated Blender session.
No import, regeneration, live scene write or changes to the nose assembly.
"""
import bpy,math,sys,json,hashlib,collections,re
from mathutils import Vector as V,Matrix as M
from mathutils.bvhtree import BVHTree
from pathlib import Path
source=Path(bpy.data.filepath)
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0]
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
oldsha='144f12f8f794bdddd9aad1129a62747e421f736971a68ae7850773e9cc9c4298'
assert bpy.app.background and source.name=='Tejas-P4-r09.blend' and digest(source)==oldsha
assert mode.isalnum()
base=source.parent if mode=='candidate' else source.parent.parent/'.research/consolidate-17/trials'/mode
revision='P4-r10'
save=base/('Tejas-'+revision+'.blend')
out=base/'evidence'/revision
assert not save.exists() and not out.exists()
s=bpy.context.scene
s.frame_set(1)
root=s.objects['TJ • Root']
def obj(name):return s.objects['SM_TJ_'+name]
def ctrl(name):return s.objects['CTRL_TJ_'+name]
def verts(a):
    if a.type=='MESH':return list(a.data.vertices)
    if a.type=='CURVE':return [p for sp in a.data.splines for p in sp.points]
    return []
def setpos(pt,v):
    if len(pt.co)==3:pt.co=v
    else:pt.co=(*v,pt.co[3])
def smooth(t):
    t=min(1,max(t,0))
    return t*t*(3-2*t)
def under(o,names):
    while o and o!=root:
        if o.name.startswith(names):return True
        o=o.parent
    return False
def front(o):return under(o,('CTRL_TJ_Front','CTRL_TJ_Light','SM_TJ_FrontWell','SM_TJ_FrontField','SM_TJ_FrontSill'))
def snapshot():
    group=sorted([o for o in s.objects if front(o)],key=lambda o:o.name)
    pixel=hashlib.sha256()
    for o in group:
        pixel.update(o.name.encode())
        for p in verts(o):pixel.update(str(tuple(round(k,7) for k in p.co)).encode())
    mats=hashlib.sha256()
    for f in [1,145,157,169,181,193,217,241,265,277,289,301,304,313,325,337,469,517,565,601]:
        s.frame_set(f)
        for o in group:mats.update(str(tuple(round(k,6)for row in o.matrix_world for k in row)).encode())
    s.frame_set(1)
    return dict(objects=len(group),geometry=pixel.hexdigest(),sampled_transforms=mats.hexdigest())
locked=snapshot()
# Static art changes, no animation of size. The hub centre moves with the
# revised radius so the ring still touches the original ground plane.
factor=.922
thickness=.921
hub=.965
dz=(1-factor)*.377
for sign,side in ((1,'_L'),(-1,'_R')):
    wheel=ctrl('MainWheel'+side)
    wr=wheel.location.copy()
    wheel.location.z-=dz
    for a in wheel.children:
        assert a.data.users==1
        f=factor if 'Tyre' in a.name else hub
        for v in verts(a):
            rel=v.co.xyz-wr
            setpos(v,wr+V((rel.x*f,rel.y*thickness,rel.z*f)))
        if a.type=='MESH':a.data.update()
        elif a.type=='CURVE':a.data.bevel_depth*=f
    for k in ('Axle','Leg','Cuff','BrightCore','MainLink','MainLinkUpper','MainBoss'):
        a=obj(k+side+('.001' if k=='MainBoss' else ''))
        for v in verts(a):
            t=1 if k in ('Axle','MainBoss') else 1-smooth((v.co.z-.435)/.26)
            v.co.z-=dz*t
        if a.type=='MESH':a.data.update()
    # Both sides of the seam are redrawn together on the existing skin.
    # Infer skin height by interpolating the rows already on the r09 plate.
    # Keep the top lip and pivot independent of the small change at its foot.
    def meet(y):
        return -1.547+.108*(y-.45)+.019+.063*(1-smooth((y-.157)/.048))+.022*smooth((y-.802)/.065)
    def trim(y):
        return (.112+.082*(1-smooth((y-.155)/.17)))*(1-smooth((y-.648)/.175))+.006
    a=obj('MainDoor'+side)
    b=obj('MainLeaf'+side)
    def outer(a):
        p=[x.co.copy() for x in a.data.vertices[:345]]
        return [p[i:i+23]for i in range(0,345,23)]
    rows=[r+q for r,q in zip(outer(b),outer(a))]
    def zrow(r,x):
        for i in range(1,len(r)):
            if r[i].x>=x:
                lo,hi=r[i-1],r[i]
                return lo.z+(hi.z-lo.z)*((x-lo.x)/(hi.x-lo.x))
        return r[-1].z
    def height(x,y):
        k=max(0,min(14,(abs(y)-.0395)*14/.878))
        i=min(13,int(k))
        return (1-(k-i))*zrow(rows[i],x)+(k-i)*zrow(rows[i+1],x)
    for k in ('MainDoor','MainLeaf'):
        for layer in ['','Inset','Edge']:
            a=obj(k+layer+side)
            margin=.038 if layer else .0075
            for v in verts(a):
                x,y,z=v.co.xyz
                y0=abs(y)
                if k=='MainDoor':
                    w=1-(x-meet(y0)-margin)/(-.345-meet(y0)-margin*2)
                else:
                    w=(x+2.408-margin)/(meet(y0)+2.408-margin*2)
                xx=x+trim(y0)*w
                v.co.z+=height(xx,y)-height(x,y)
                v.co.x=xx
            if a.type=='MESH':a.data.update()
    # Return ends stay against the back of the moving cover.
    a=obj('MainCoverReturn0'+side)
    for v in a.data.vertices[4:]:
        x,y,z=v.co
        xx=x+trim(abs(y))+.022
        v.co.x=xx
        v.co.z+=height(xx,y)-height(x,y)
    a.data.update()
    # Name the old duplicate support cap by its actual role.
    obj('MainBoss'+side+'.001').name='SM_TJ_MainInnerCap'+side

# Preserve the active animated camera. Drop abandoned review cameras in this copy.
kept=s.camera
obsolete=[c for c in list(s.objects) if c.type=='CAMERA' and c!=kept]
for c in obsolete:
    d=c.data
    bpy.data.objects.remove(c,do_unlink=True)
    if not d.users:bpy.data.cameras.remove(d)
old=list(bpy.data.collections)
def collection(name,parent=None):
    c=bpy.data.collections.new(name)
    (parent or s.collection).children.link(c)
    return c
asset=collection('01  •  Tejas Mk1')
review=collection('02  •  Studio and viewing camera')
work=collection('03  •  Construction')
control_group=collection("00  |  Motion controls",asset)
parts=[collection(n,asset) for n in [
    '01  |  Fuselage and nose','02  |  Intakes and shoulders','03  |  Cockpit and canopy',
    '04  |  Wings and moving edges','05  |  Fin and rear body','06  |  Nose gear and lights',
    '07  |  Main gear • left','08  |  Main gear • right','09  |  Panels and accents']]
def owner(a):
    if a.type in ('LIGHT','CAMERA'):return review
    if a.name=='SM_TJ_CockpitCut':return work
    if a==root:return asset
    if a.type=="EMPTY":return control_group
    if front(a):return parts[5]
    if under(a,('CTRL_TJ_Main','SM_TJ_Main','SM_TJ_PocketBreak')):
        return parts[6] if '_L' in a.name else parts[7]
    n=a.name.split('_TJ_')[-1]
    if under(a,('CTRL_TJ_Canopy',)) or n.startswith(('Tub','Seat','Sill','Bolster','Head','Backrest','Cushion','Screen','Bow','Coaming','Glare','Shelf','Lining','Brow','Deck','AftDeck','AftCoam')):return parts[2]
    if n.startswith(('Wing','InnerEdge','OuterEdge','Leading','TipCap','Seal')):return parts[3]
    if n.startswith(('Fin','Rear','Rim','Collar','Back','AftLip','AftInset','AftStrip','AftSeam')):return parts[4]
    if n.startswith(('Mouth','Cheek','Gap','Shoulder','Lip','Oval')):return parts[1]
    if n.startswith(('Nose','Body','Spine','Projection','End','Tip','Blade')):return parts[0]
    return parts[8]
for a in list(s.objects):
    c=owner(a)
    prev=list(a.users_collection)
    c.objects.link(a)
    for p in prev:p.objects.unlink(a)
for c in old:
    assert not c.all_objects and not c.children,c.name
    bpy.data.collections.remove(c)
s.name='Tejas Mk1 • Exterior'
s.render.filepath='//review/frame_'
root['revision']=revision
root['appearance']='One aircraft. Parked at 1, open at 73, clean at 337.'
kept.name='Review • cut camera'
for a in s.objects:
    if a.type=='EMPTY' and a!=root:a.empty_display_size=min(.072,a.empty_display_size)
    a.select_set(False)
bpy.context.view_layer.objects.active=root
for t in bpy.data.texts:
    if t.name.startswith('START HERE'):
        t.name='START HERE • Tejas Mk1'
        t.clear()
        t.write("""TEJAS Mk1     /     P4-r10     /     Single exterior

The aircraft, its controls and all presentation actions share one timeline.
Collection 01 contains the editable airframe. Collection 02 is for review only.
The hidden construction object in 03 defines the cockpit opening.

   1    Parked             73    Canopy open
 145    Wheel study       217    Extended
 241    Retraction        289    Mid-pose      337    Clean
 349    Edge studies      469    Reverse       601    Parked

The photographed silhouettes guide the artwork. Motion, well outlines and timing
remain estimates. The file is a visual model with no simulator bindings.
""")
newshot=snapshot()
assert locked==newshot,(locked,newshot)
assert [a for a in s.objects if a.type=='CAMERA']==[kept]
assert not bpy.data.libraries
info=dict(source=source.name,source_sha256=oldsha,revision=revision,objects=len(s.objects),source_nose=locked,front_unchanged=locked==newshot,review_cameras_removed=len(obsolete),tyre_diameter_factor=factor,tyre_width_factor=thickness,hub_factor=hub,actions=sorted(a.name for a in bpy.data.actions if a.users),note='Visual estimates only. Parked tyre contact retained. No real travel, size or timing claim.')
out.mkdir(parents=True)
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(save),compress=True)
info['sha256']=digest(save)
(out/'study.json').write_text(json.dumps(info,indent=2)+'\n')
assert digest(source)==oldsha
print('CONSOLIDATED',save,len(s.objects),info['sha256'][:16])

