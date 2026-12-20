"""Repeat the band-height comparison at the crown of the visible lip.
Project the same rim ring on both versions. Trace a vertical through the
uppermost point and locate the visible wing underside, also in alternate
camera fits. These are projected art proportions and sensitivity tests.
"""
from pathlib import Path
import json,hashlib,bpy
from mathutils import Vector as V,Matrix as M
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
src=Path(bpy.data.filepath)
study=json.loads(src.with_name('study.json').read_text())
assert study['sha256']==h(src) and bpy.app.background
rev=int(study['revision'][-2:])
assert rev in (38,39)
s=bpy.context.scene
root=s.objects['TJ • Root']
direc=Path('production/evidence/mac-visual-r39')
poses=direc/'poses.json'
bank=json.loads(poses.read_text())
assert h(Path(__file__).with_name('angles.py'))==bank['script']
table={}
for key,record in bank['views'].items():
    side='L'if key in ('meena','singapore')else 'R'
    rim=s.objects['SM_TJ_Lip_'+side]
    s.frame_set(record['frame'])
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    body=root.matrix_world.inverted()@rim.matrix_world
    crown=[body@p.co for p in rim.data.vertices[80:120]]
    modes={}
    for method,fit in record['fits'].items():
        p=fit['v']
        mat=M(fit['basis'])
        cen=V(fit['origin'])
        depth=fit['range_art']
        scale=p[3]
        def project(v):
            pt=mat@(v-cen)
            mag=-depth/pt.z if p[6]else 1.
            return p[4]+scale*mag*pt.x,p[5]-scale*mag*pt.y
        ring=[project(q)for q in crown]
        x,top=min(ring,key=lambda point:point[1])
        base=max(v+(x-u)/(a-u)*(b-v) for (u,v),(a,b)in zip(ring,ring[1:]+ring[:1])
                 if (u<=x<a)or(a<=x<u))
        assert base-top>scale*.31,(key,method,base,top)
        def first(y):
            delta=V(((x-p[4])/scale,(p[5]-y)/scale,0))
            if p[6]:
                start=cen
                delta.z=-depth
                axis=mat.transposed()@delta
            else:
                # For parallel rays the start distance is arbitrary.
                # Begin inside the distant review backdrop.
                delta.z=24.-depth
                start=cen+mat.transposed()@delta
                axis=mat.transposed()@V((0,0,-1))
            ok,q,n,ix,obj,_=s.ray_cast(dg,root.matrix_world@start,(root.matrix_world.to_3x3()@axis).normalized())
            return obj.name.removeprefix('SM_TJ_') if ok else 'empty'
        # Starting at the crown, look up for the first visible wing skin.
        step=scale*.003
        y=top
        while y>top-.6*scale and first(y)!='Wing_'+side:y-=step
        if first(y)!='Wing_'+side:
            modes[method]=dict(visible=False,upper_hit=first(top),explanation='This projected column misses the wing.')
            continue
        lo,hi=y,y+step
        for _ in range(9):
            m=(lo+hi)*.5
            if first(m)=='Wing_'+side:lo=m
            else:hi=m
        edge=.5*(lo+hi)
        modes[method]=dict(native=[round(q,3)for q in (x,edge,top,base)],
            ratio=round((top-edge)/(base-top),4),visible=True,upper_hit=first(top),
            lower_hit=first(base),view_above=first(top-scale*.025))
    print(key,' '.join(k+' '+str(v.get('ratio'))for k,v in modes.items()),modes['weighted'])
    table[key]=modes
assert h(src)==study['sha256']
report=dict(source=h(src),script=h(Path(__file__)),poses=h(poses),views=table,
            limits='The second turn after the outer join is used for the rim. Extreme points on a projected ring need not be a visible photographic edge. Each version has its own local column. Ratio is wing-to-upper-rim height divided by mouth height in the same image. Other fits are sensitivity checks, not surveyed lenses.')
dest=direc/f'band-{rev}.json'
if dest.exists():assert json.loads(dest.read_text())==report
else:dest.write_text(json.dumps(report,indent=1)+'\n')
