"""Evidence cameras only. Scratch tarmac moves under the starboard main according
to the illustrated main wheel turn. Other views isolate both tanks and the belly.
Run on selected 14 with -- tag 896 5 apron:577-657 floor+:289,517 .
"""
from pathlib import Path
import bpy,sys,json,math
idx=sys.argv.index('--')+4
jobs=sys.argv[idx:]
sys.argv[idx:]=['wheel:145']
sys.path.insert(0,str(Path.cwd()/'production/flight/motion'))
import capture as c
from capture import root,r,s
r.use_persistent_data=False
c.lenses.update(apron=((.375,-1,.208),(-1.456,-1.339,.546),2.005),
  apronL=((.375,1,.208),(-1.456,1.339,.546),2.005),
  ground=((.27,-1,.12),(.401,-.614,.66),6.46),
  floor=((.36,0,-1),(-1.09,0,1.15),6.38),
  rearFloor=((-1,.035,-.634),(-1.59,0,1.168),6.336))
verts=[];faces=[];inds=[]
def rectangle(x0,y0,x1,y1,z,mat):
    i=len(verts)
    faces.append((i,i+1,i+2,i+3));inds.append(mat)
    verts.extend([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)])
rectangle(-90,-90,90,90,.086,0)
for j in range(-16,17):
    x=j*1.192-.05
    rectangle(x-.004,-10,x+.004,10,.08618,1)
    for m in (-1,1):
        y=1.697*m
        rectangle(x+.10,y-.026,x+.28,y+.026,.08638,2)
mesh=bpy.data.meshes.new('Test surface')
mesh.from_pydata(verts,[],faces)
track=bpy.data.objects.new('Review • wheel contact',mesh)
s.collection.objects.link(track)
# Ground contact is world Z=0 even as the root settles. The mesh was drawn
# at its initial body-relative height, so apply the initial offset once.
track.location.z=-.086
palette=[((.088,.094,.112),(.21,.218,.231)),((.038,.048,.052),(.098,.113,.125)),
         ((.41,.34,.176),(.746,.635,.438))]
for i,(a,b) in enumerate(palette):
    mat=bpy.data.materials.new('Studio pavement '+str(i))
    mat.use_nodes=True
    tree=mat.node_tree
    p=tree.nodes['Principled BSDF']
    p.inputs['Roughness'].default_value=.846
    noise=tree.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=148
    noise.inputs['Detail'].default_value=1.2
    coords=tree.nodes.new('ShaderNodeTexCoord')
    ramp=tree.nodes.new('ShaderNodeValToRGB')
    for el,col,pos in zip(ramp.color_ramp.elements,[a,b],[.32,.68]):
        el.color=(*col,1);el.position=pos
    tree.links.new(coords.outputs['Object'],noise.inputs['Vector'])
    tree.links.new(noise.outputs['Fac'],ramp.inputs[0])
    tree.links.new(ramp.outputs[0],p.inputs['Base Color'])
    mesh.materials.append(mat)
for ix,face in enumerate(mesh.polygons):face.material_index=inds[ix]
mesh.update()
for job in jobs:
    key,frames=job.split(':')
    for word in frames.split(','):
        range_=list(map(int,word.split('-')))
        for f in range(range_[0],range_[-1]+1):
            s.frame_set(f)
            track.hide_render=key.rstrip('+') in ('floor','rearFloor')
            angle=s.objects['CTRL_TJ_MainWheel_R'].rotation_euler.y
            assert abs(angle-s.objects['CTRL_TJ_MainWheel_L'].rotation_euler.y)<1.e-5
            track.location.x=root.matrix_world.translation.x-.347594*angle
            bpy.context.view_layer.update()
            surface_height=(track.matrix_world @ mesh.vertices[0].co).z
            assert abs(surface_height)<1.e-6
            c.capture(key,f)
            path=c.out/(key.replace('+','Pair')+f'-{f:04d}.json')
            m=json.loads(path.read_text())
            assert m['source']==c.info['sha256'] and m['image']==c.sha(path.with_suffix('.png'))
            if 'wrapper' in m:assert m['wrapper']==c.sha(__file__)
            else:
                m.update(wrapper=c.sha(__file__),angle=angle,world_z=surface_height,travel=track.location.x if not track.hide_render else None)
                path.write_text(json.dumps(m,indent=1)+'\n')
assert c.sha(c.source)==c.info['sha256']
