"""V47+ · Identify two nearly opposite tyre dots and one warm wheel-face spot.

Run in a clean Blender process, -P nose_turn.py -- <proof series>
Uses the original plate coordinates (production/assembly/paint.py and
production/flight/motion/final36/turn36.py) and the saved mesh itself.
Reports projected pixel coordinates for available hub47L/R frames.
"""
from pathlib import Path
from math import radians, degrees, atan2, cos, sin, remainder
import sys
import json
import re

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from motion_test import schedule, sha


def locate(tyre, wheel, sign, sheet, angle):
    # Two sides share these UVs. Intersect the outboard triangles only.
    t=radians(angle)
    uv=Vector((.5+.376*cos(t)/1.04,.5+.376*sin(t)/1.04))
    width,height=sheet.size
    off=(int(uv.x*width)+width*int(uv.y*height))*4
    r,g,b,a=sheet.pixels[off:off+4]
    assert r>g>b and .3<a<.46
    mesh=tyre.data
    mesh.calc_loop_triangles()
    picks=[]
    xf=wheel.matrix_world.inverted()@tyre.matrix_world
    layer=mesh.uv_layers['UV_Wheels'].data
    for tri in mesh.loop_triangles:
        x,y,z=[layer[j].uv.copy() for j in tri.loops]
        det=(y-x).cross(z-x)
        if abs(det)<1e-10:continue
        v,w=(uv-x).cross(z-x)/det,(y-x).cross(uv-x)/det
        weights=(1.-v-w,v,w)
        if min(weights)<-1e-5:continue
        p=sum((mesh.vertices[j].co*h for j,h in zip(tri.vertices,weights)),Vector())
        if (xf@p).y*sign<=0:continue
        mat=tyre.material_slots[tri.material_index].material
        assert any(n.type=='TEX_IMAGE' and n.image==sheet for n in mat.node_tree.nodes)
        picks.append(p)
    assert len(picks)==1
    return picks[0]


def angle(v):
    return degrees(atan2(v.z,v.x))


def identify(scene,side):
    wheel=scene.objects['CTRL_TJ_FrontWheel_'+side]
    tyre=scene.objects['SM_TJ_Front_'+side+'Tyre']
    face=scene.objects['SM_TJ_V3_NoseLeg_Lip_'+side]
    assert face.parent==tyre.parent==wheel
    assert not any(o.modifiers or o.data.shape_keys for o in (face,tyre))
    sheet=bpy.data.images['TJ • Wheels • LA-5097']
    sign=1 if side=='L' else -1
    points={k:(tyre,locate(tyre,wheel,sign,sheet,n)) for k,n in [('A',31),('B',210)]}
    # Last ring belongs to the small cap in nose_rim.part47.
    spot=sum((v.co for v in face.data.vertices[-6:]),Vector())/6
    centre=wheel.matrix_world.inverted()@face.matrix_world@spot
    target=-1.033 if sign==1 else 2.225
    assert abs(centre.x-.059*cos(target))<.00001 and abs(centre.z-.059*sin(target))<.00001
    points['spot']=(face,spot)
    return wheel,points


def project(record,pt):
    p=Matrix(record['pose']).inverted()@pt
    w,h=record['pixels']
    assert p.z<0 and not record.get('sensor_shift')
    f=w*record['lens']/36.
    return [round(w*.5-f*p.x/p.z,1),round(h*.5+f*p.y/p.z,1)]


def check():
    series,=sys.argv[sys.argv.index('--')+1:]
    assert re.fullmatch('[a-zA-Z0-9_-]+',series)
    home=Path(__file__).resolve().parents[4]/'.research/mk1-exterior'
    source=Path(bpy.data.filepath).resolve()
    assert source.is_relative_to(home/'models') and bpy.app.background
    digest=sha(source)
    folder=home/'proofs'/series
    out=home/'tests'/(source.stem+'-roll.json')
    scene=bpy.context.scene
    root=scene.objects['TJ • Root']
    scene.frame_set(1)
    marks={side:identify(scene,side) for side in 'LR'}
    sample=sorted(set(schedule('full'))|set(range(1,674)))
    result=dict(source=digest,series=series,samples=len(sample),sides={})
    for side in marks:
        result['sides'][side]=dict(angles={},max_drift_deg=0.,projections={})
    for f in sample:
        scene.frame_set(int(f),subframe=f-int(f))
        dg=bpy.context.evaluated_depsgraph_get()
        for side,(wheel,marks3) in marks.items():
            report=result['sides'][side]
            roll=wheel.evaluated_get(dg)
            hub=roll.matrix_world.translation
            base=wheel.parent.evaluated_get(dg).matrix_world.to_3x3().inverted()
            world={k:o.evaluated_get(dg).matrix_world@p for k,(o,p) in marks3.items()}
            angles={k:angle(base@(p-hub)) for k,p in world.items()}
            if f==1:report['angles']=angles
            for k,value in angles.items():
                err=remainder(value-report['angles'][k]+degrees(roll.rotation_euler.y),360)
                report['max_drift_deg']=max(report['max_drift_deg'],abs(err))
                assert abs(err)<.002,(side,f,k,err)
            if f!=int(f):continue
            name='hub47'+side+('' if f==1 else '-'+str(int(f)))
            file=folder/(name+'.json')
            if not file.is_file():continue
            data=json.loads(file.read_text())
            assert data['frame']==f and data['source']==digest
            assert data['image']==sha(file.with_suffix('.png'))
            local=root.evaluated_get(dg).matrix_world.inverted()
            report['projections'][str(int(f))]={k:project(data,local@p) for k,p in world.items()}
    for side,report in result['sides'].items():
        assert report['projections']
        print(side,report,flush=True)
    with out.open('x') as stream:json.dump(result,stream,indent=2)


if __name__=='__main__':check()
