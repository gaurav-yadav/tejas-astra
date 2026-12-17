"""Focused r07 retest. Improve the inner face of each reveal, preserve all animation."""
import bpy,sys,hashlib,json
from pathlib import Path
src=Path(bpy.data.filepath)
assert bpy.app.background and src.name=='Tejas-P4-r07.blend'
digest=hashlib.sha256(src.read_bytes()).hexdigest()
assert digest=='1188807b6c0e722eea9d0a5e0f25d6e00ac7ccc4163bd59245e63895ae8718cb'
rev='P4-r%02d'%int(sys.argv[-1])
dest=src.parent/('Tejas-'+rev+'.blend')
out=src.parent/'evidence'/rev
assert not dest.exists() and not out.exists()
sc=bpy.context.scene
sc.frame_set(1)
def obj(n):return bpy.data.objects['SM_TJ_'+n]
root=bpy.data.objects['TJ • Root']
down=obj('FrontWell').users_collection[0]
def swatch(n,rgb,level):
    # A small, static camera-only value floor stands in for indirect light
    # in the clay preview. These liner materials cannot cast light onto skin.
    m=bpy.data.materials['M_TJ_Joint'].copy()
    m.name='M_TJ_Well'+n
    m.diffuse_color=(*rgb,1)
    t=m.node_tree
    b=t.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*rgb,1)
    b.inputs['Roughness'].default_value=.58
    b.inputs['Emission Color'].default_value=(*rgb,1)
    ray=t.nodes.new('ShaderNodeLightPath')
    ray.location=(-650,-290)
    k=t.nodes.new('ShaderNodeMath')
    k.location=(-380,-285)
    k.operation='MULTIPLY'
    k.inputs[1].default_value=level
    t.links.new(ray.outputs['Is Camera Ray'],k.inputs[0])
    t.links.new(k.outputs[0],b.inputs['Emission Strength'])
    return m
wall=swatch('Backing',(.249,.306,.361),.147)
edge=swatch('Rim',(.526,.591,.624),.255)
dark=swatch('Inset',(.128,.167,.199),.112)
middle=swatch('Return',(.341,.392,.43),.208)
def patch(n,mat,pts,faces):
    d=bpy.data.meshes.new('TJ • '+n)
    d.from_pydata(pts,[],faces)
    d.update()
    d.materials.append(mat)
    a=bpy.data.objects.new('SM_TJ_'+n,d)
    down.objects.link(a)
    a.parent=root
    return a
def panel(n,sign,y,x0,x1,z0,z1,d,mat,border):
    outline=[(x0,z0+border),(x0+border,z0),(x1-border,z0),(x1,z0+border),(x1,z1-border),(x1-border,z1),(x0+border,z1),(x0,z1-border)]
    pts=[(x,sign*p,z) for p in (y,y+d) for x,z in outline]
    faces=[tuple(range(8)),tuple(range(15,7,-1))]+[(i,i+8,(i+1)%8+8,(i+1)%8) for i in range(8)]
    if d*sign<0:faces=[tuple(reversed(f)) for f in faces]
    a=patch(n,mat,pts,faces)
    e=a.modifiers.new('Edge highlight','BEVEL')
    e.width=.002;e.segments=2
# Both inner main walls, the two front walls and end caps are visible in
# opposite oblique studies. The depth and divisions are visual estimates.
for n in ('Main_LWell','Main_RWell','FrontWell'):
    a=obj(n)
    a.data.materials.clear()
    for m in (wall,edge,dark,middle):a.data.materials.append(m)
    for p in a.data.polygons:
        i=p.index%120
        p.material_index=1 if p.index<120 else (2 if p.index>=240 else (3 if 40<=i<60 or i>=100 else 0))
    obj(n+'Lip').data.materials[0]=edge
for sign,side in ((1,'_L'),(-1,'_R')):
    for key,y,d,xs,z,h in [('Main',.100,.008,[-1.157,-.824,-.352,.127,.734,1.311],1.439,.335),
                            ('Front',.285,-.006,[1.593,2.018,2.504,2.938,3.570],1.563,.246)]:
        for i,(xa,xb) in enumerate(zip(xs,xs[1:])):
            label=key+'Lining'+str(i)
            off=(.014 if i==0 else 0)+(.016 if i==len(xs)-2 else 0)
            panel(label+'Frame'+side,sign,y,xa+.011,xb-.011,z+off,z+h,d,edge,.037)
            panel(label+'Face'+side,sign,y+d*.96,xa+.032,xb-.032,z+off+.023,z+h-.021,d*.64,wall if i%3 else dark,.028)
        panel(key+'LowerReturn'+side,sign,y,xs[0],xs[-1],z-.038,z-.019,d,middle,.007)
        panel(key+'UpperReturn'+side,sign,y,xs[0],xs[-1],z+h+.019,z+h+.045,d,middle,.009)
    for key in ('MainDoor','MainLeaf','FrontDoor','FrontLeaf'):
        a=obj(key+'Inset'+side)
        for j in range(len(a.data.materials)):a.data.materials[j]=wall
        obj(key+'Edge'+side).data.materials[0]=edge
    # Maintain separation between the upper leg silhouette and the backing.
    for key in ('MainReturn','MainCowl'):obj(key+side).data.materials[0]=middle
obj('FrontCowl').data.materials[0]=middle
sc.render.filepath='//evidence/'+rev+'/view_'
sc.frame_set(1)
bpy.context.view_layer.update()
out.mkdir()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
r=json.loads((src.parent/'evidence'/'P4-r07'/'study.json').read_text())
r.update(source=src.name,source_sha256=digest,revision=rev,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
(out/'study.json').write_text(json.dumps(r,indent=2)+'\n')
assert digest==hashlib.sha256(src.read_bytes()).hexdigest()
print('Saved',dest)
