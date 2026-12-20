"""Track actual sidewall paint on 36 in the two wheel shots.
Use the UVs and evaluated triangles on the saved file. Do not draw
or add any mark in Blender. Camera data comes from the original film.
"""
from pathlib import Path
import bpy,sys,json,hashlib,math
from mathutils import Matrix,Vector as V
home=Path(__file__).resolve().parent
sys.path.insert(0,str(home))
from cameras import REVISION,filekey
src=Path(bpy.data.filepath)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
assert bpy.app.background and sha(src)==REVISION
s=bpy.context.scene
tanks=bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair']
work=Path('.research/mac-visual-r36')
scratch=work/'cut/turn'
scratch.mkdir(exist_ok=True,parents=True)
# Locate the original quiet ochre dots on the inherited wheel sheet.
# See production/assembly/paint.py. The artist placement is generic.
sheet=bpy.data.images['TJ • Wheels • LA-5097']
pigment=hashlib.sha256(sheet.packed_file.data).hexdigest()
assert read(src.with_name('reopen.json'))['packed'][sheet.name]==pigment
assert list(sheet.size)==[1536,1536]
def target(deg):
    a=math.radians(deg)
    uv=V((.5+.376*math.cos(a)/1.04,.5+.376*math.sin(a)/1.04))
    offset=(int(uv.x*1536)+1536*int(uv.y*1536))*4
    colour=sheet.pixels[offset:offset+4]
    assert colour[0]>colour[1]>colour[2] and .3<colour[3]<.46,(deg,colour)
    return uv,colour
marks={name:target(a)for name,a in [('A',31),('B',210)]}
def pick(obj,wheel,side,uv):
    # A disc map repeats on the back surface. Choose the outboard hit.
    dg=bpy.context.evaluated_depsgraph_get()
    mesh=obj.evaluated_get(dg).data
    mesh.calc_loop_triangles()
    xf=wheel.matrix_world.inverted()@obj.matrix_world
    coords=mesh.uv_layers['UV_Wheels'].data
    hits=[]
    for tri in mesh.loop_triangles:
        a,b,c=(coords[k].uv.copy()for k in tri.loops)
        ba,ca,u=b-a,c-a,uv-a
        den=ba.cross(ca)
        if abs(den)<1.e-10:continue
        j,k=u.cross(ca)/den,ba.cross(u)/den
        weights=[1-j-k,j,k]
        if min(weights)<-1.e-5:continue
        p=sum((mesh.vertices[i].co*g for i,g in zip(tri.vertices,weights)),V())
        if (xf@p).y*(1 if side=='L'else -1)<=0:continue
        mat=obj.material_slots[mesh.polygons[tri.polygon_index].material_index].material
        assert any(t.type=='TEX_IMAGE'and t.image==sheet for t in mat.node_tree.nodes),mat.name
        hits.append(dict(point=list(p),local=list(xf@p),uv=list(uv),triangle=list(tri.vertices),
            weights=weights,material=mat.name))
    assert len(hits)==1,(obj.name,hits)
    return hits[0]
def angles(obj):
    return obj.rotation_euler.y
def run(track,wheel_type,side,take):
    s.frame_set(145)
    tanks.exclude=track!='paired'
    bpy.context.view_layer.update()
    obj=s.objects['SM_TJ_'+wheel_type+'_'+side+'Tyre']
    wheel=s.objects['CTRL_TJ_'+wheel_type+'Wheel_'+side]
    assert obj.parent==wheel
    fixed=wheel.matrix_world.inverted()@obj.matrix_world
    points={k:pick(obj,wheel,side,uv)for k,(uv,col)in marks.items()}
    print(obj.name,points,flush=True)
    record={}
    for f in range(145,241):
        path=work/'shots'/take/filekey(track,f)
        data=read(path.with_suffix('.json'))
        assert sha(path.with_suffix('.png'))==data['image'] and data['source']==REVISION
        assert data['wrapper']==sha(home/'shoot.py')and data['script']==sha(home/'cameras.py')
        assert data['track']==track and data['frame']==f and data['anchor']=='floor'
        assert data['projection']=='ORTHO' and data['tanks']!=tanks.exclude
        s.frame_set(f)
        bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get()
        matrix=wheel.matrix_world.inverted()@obj.matrix_world
        assert max(abs(a-b)for r,t in zip(fixed,matrix)for a,b in zip(r,t))<1.e-5
        w,h=data['size']
        mat=Matrix(data['world_camera'])
        inv=mat.inverted()
        eye=mat.to_3x3().col[2].normalized()
        assert (eye.y>0)==(side=='L')
        def project(p):
            u=inv@p
            return [w*.5+u.x*w/data['span'],h*.5-u.y*w/data['span']]
        def sample(point):
            q=obj.matrix_world@V(point['point'])
            assert (q-wheel.matrix_world@V(point['local'])).length<1.e-5
            # Twelve units in front of the surface, above the review floor.
            # The work camera and review floor were temporary. Only the
            # saved model can stand in the way of this orthographic ray.
            hit,p,n,face,o,_=s.ray_cast(dg,q+eye*12,-eye,distance=12.03)
            assert hit and not o.hide_render
            gap=(q-p).length
            coord=project(q)
            inside=0<=coord[0]<w and 0<=coord[1]<h
            visible=inside and gap<.00005 and o.name==obj.name
            return dict(xy=coord,first=o.name,distance=gap,clear=visible)
        record[f]=dict(source_png=data['image'],camera=sha(path.with_suffix('.json')),
          points={a:sample(point)for a,point in points.items()},axis=project(wheel.matrix_world.translation),
          wheel_rad=angles(wheel),floor=data['travel'])
    out=dict(script=sha(Path(__file__)),source=REVISION,object=obj.name,track=track,art=pigment,
        marks={a:dict(centre=uv[:],rgba=col)for a,(uv,col)in marks.items()},
        lookup=points,rows=record)
    print(track,{k:sum(v['points'][k]['clear'] for v in record.values())for k in marks},flush=True)
    target_file=scratch/('turn-'+track+'.json')
    target_file.write_text(json.dumps(out,indent=1)+'\n')
run('paired','Main','L','take2')
run('detail','Front','L','take1')
assert sha(src)==REVISION
