"""Integrate the visual extension in background Blender, only from the accepted packed file.
Run at the project root. Supply an unused trial tag or 'candidate' and a new P5 revision.
"""
import bpy, bmesh, math, sys, json, hashlib, re, runpy
import numpy as np
from mathutils import Vector as V
from pathlib import Path

project=Path.cwd()
prod=project/'production'
scripts=prod/'exterior'
tmp=project/'.research/exterior-17'
src=Path(bpy.data.filepath)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
parent='P5-r02'
assert bpy.app.background and src==prod/'Tejas-P5-r02.blend'
srcsha=sha(src)
assert srcsha=='abd2fcee7301d58e6002cc2767d862b5c18a31eefb4613115f470e4cd7bcd281'
args=sys.argv[sys.argv.index('--')+1:]
tag,rev=args[:2]
assert re.fullmatch('P5-r[0-9]{2}',rev) and tag.isalnum()
official=tag=='candidate'
folder=prod if official else tmp/'trial'/tag
output=folder/f'Tejas-{rev}.blend'
ev=folder/'evidence'/rev
assert not output.exists() and not ev.exists(),str(output)
sc=bpy.context.scene
sc.frame_set(1)
root=sc.objects['TJ • Root']
def ob(n):return sc.objects['SM_TJ_'+n]
def mat(n):return bpy.data.materials['M_TJ_'+n]
def collection(i):return next(c for c in bpy.data.collections if c.name.startswith('%02d  |'%i))
def log(*a):print(*a,flush=True)
def mesh(o):return o.data
def update():bpy.context.view_layer.update()
def tuples(a):return [[round(float(x),6) for x in v]for v in a]
def value(c):
    s=c/255
    return s/12.92 if s<.04045 else ((s+.055)/1.055)**2.4
def colour(hx):return tuple(value(int(hx[k:k+2],16)) for k in (0,2,4))+(1,)
def finish(name,hx,roughness,metallic=0):
    assert 'M_TJ_'+name not in bpy.data.materials
    a=bpy.data.materials.new('M_TJ_'+name)
    a.use_nodes=True
    bs=a.node_tree.nodes['Principled BSDF']
    a.diffuse_color=colour(hx)
    bs.inputs['Base Color'].default_value=a.diffuse_color
    bs.inputs['Roughness'].default_value=roughness
    bs.inputs['Metallic'].default_value=metallic
    return a
def packed():
    return {im.name:hashlib.sha256(im.packed_file.data).hexdigest()for im in bpy.data.images if im.packed_file}
prior=packed()
assert len(prior)==8
existing={o.name for o in sc.objects}
edits={}
def record(group,desc):edits.setdefault(group,[]).append(desc)
def link(data,name,c,par):
    full='SM_TJ_'+name
    assert full not in sc.objects,full
    a=bpy.data.objects.new(full,data)
    c.objects.link(a)
    a.parent=par
    return a
def surf(o,origin,direction):
    hit,p,n,k=o.ray_cast(V(origin),V(direction))
    if not hit:raise ValueError((o.name,origin,direction))
    return p
def curvepoints(n):return ob(n).data.splines[0].points
def bevel(a,width):
    b=a.modifiers.new('Edge catch','BEVEL')
    b.width=width;b.segments=3;b.limit_method='ANGLE'
    b.angle_limit=math.radians(24);b.harden_normals=True
    w=a.modifiers.new('Face normals','WEIGHTED_NORMAL');w.keep_sharp=True
def solid(a,width,offset=0):
    b=a.modifiers.new('Thin return','SOLIDIFY')
    b.thickness=width;b.offset=offset
    return a
class Art:
    def __init__(self,c,sheet):
        self.c=c;self.sheet=sheet;self.items=[]
    def obj(self,data,name):
        a=link(data,name,self.c,root)
        self.items.append(a)
        a['Artwork']=rev
        return a
    def mesh(self,name,verts,faces,material,smooth=False,bevel=0.0,indices=None):
        m=bpy.data.meshes.new(name)
        m.from_pydata([tuple(v)for v in verts],[],list(faces));m.update()
        assert len(m.polygons)==len(faces) and not m.validate(verbose=False),name
        a=self.obj(m,name)
        a['Base sheet']=self.sheet
        if isinstance(material,str):material=[material]
        for item in material:m.materials.append(mat(item))
        if indices is not None:assert len(indices)==len(faces) and min(indices)>=0 and max(indices)<len(material),name
        for i,p in enumerate(m.polygons):
            p.use_smooth=smooth
            if indices is not None:p.material_index=indices[i]
            if p.area<1.e-11:raise ValueError((name,i,'tiny face',p.area))
        if bevel:globals()['bevel'](a,bevel)
        return a
    def curve(self,name,points,radius,material,cyclic=False):
        d=bpy.data.curves.new(name,'CURVE')
        d.dimensions='3D';d.resolution_u=2;d.bevel_resolution=1;d.bevel_depth=radius;d.use_fill_caps=True
        spl=d.splines.new('POLY');spl.points.add(len(points)-1)
        for p,v in zip(spl.points,points):p.co=(*v,1)
        spl.use_cyclic_u=cyclic;d.materials.append(mat(material))
        return self.obj(d,name)
    def ring(self,name,rows,material,smooth=True,close=True,bevel=0):
        vs=[v for row in rows for v in row]
        n=len(rows[0]);assert all(len(row)==n for row in rows)
        fs=[(i+j,i+(j+1)%n,i+n+(j+1)%n,i+n+j)for i in range(0,len(vs)-n,n)for j in range(n)]
        if close:fs+=[tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))]
        a=self.mesh(name,vs,fs,material,smooth,bevel)
        if close:
            bm=bmesh.new();bm.from_mesh(a.data)
            if bm.calc_volume(signed=True)<0:a.data.flip_normals()
            bm.free()
            for p in list(a.data.polygons)[-2:]:p.use_smooth=False
        return a
    def tube(self,name,path,material,n=16):
        # Small, closed lathed accents. Each row is (centre, radius).
        axis=(V(path[-1][0])-V(path[0][0])).normalized()
        s=axis.orthogonal().normalized()
        t=axis.cross(s).normalized()
        return self.ring(name,[[V(q)+r*(math.cos(math.tau*i/n)*s+math.sin(math.tau*i/n)*t)for i in range(n)]for q,r in path],material)
def artist(filename,api):
    runpy.run_path(str(scripts/filename))['build'](api)
def module(filename):exec(compile((scripts/filename).read_text(),str(scripts/filename),'exec'),globals())
sides=((1,'_L'),(-1,'_R'))
fore=Art(collection(2),'Accents')
rear=Art(collection(5),'Accents')
small=Art(collection(9),'Accents')
cabin=Art(collection(3),'Cabin')
if 'base' not in args:
    for f in ('shoulder.py','sweep.py','glass.py','aft.py','accents.py','gear.py','options.py'):
        if (scripts/f).exists():module(f)
        else:assert not official
        update()
if official or 'uv' in args:module('uv.py')
if 'OPT' in globals():
    lc=bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children[OPT.name]
    lc.exclude=True
    update()
    root['Optional art']='10  |  Tank pair  •  toggle the collection checkbox in the Outliner'
root['source']=src.name;root['revision']=rev
t=bpy.data.texts['START HERE • Tejas Mk1']
t.from_string(t.as_string().replace(parent,rev).replace('10 editable','11 editable')+"""
10    Tank pair     /  optional visual study, off by default
Expand 01 Tejas Mk1 in the Outliner. Tick the checkbox next to 10 Tank pair
to see both shells in the viewport and renders. Untick for the clean aircraft.
The two shells share the same mesh. Their upper blends are visual estimates.
The cockpit is deliberately empty. All placement and motion are artwork.
""")
sc.frame_set(1);update()
assert set(existing)<=set(o.name for o in sc.objects)
assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=True,packed=False,local=True)
assert prior==packed()
ev.mkdir(parents=True)
bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
meta={'revision':rev,'source':src.name,'source_sha256':srcsha,'sha256':sha(output),'packed':prior,'changes':edits,'added':sorted(set(o.name for o in sc.objects)-existing),'uv':globals().get('sheets',{}),'scope':'Visual study only. All shape and pose refinements are estimates.'}
(ev/'study.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
assert sha(src)==srcsha
log('Saved',output,'added',len(meta['added']),'SHA',meta['sha256'])
