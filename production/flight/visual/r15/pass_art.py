"""Light the two standby faces, show a static test menu and make the two pairs
of small outboard windows readable. Preserve all mesh positions and the existing
keys. Display content is original generic visual test artwork."""
import hashlib,json
from pathlib import Path
import bpy
from mathutils import Vector
import row

PARENT='85f82ce22545b5eb7356a441c52e9f7c1b65e2dfe6b3e3271205036a5f90beb2'
SCOPE=('Synthetic upper instruments, a five-cap row, subdued keypad test card and paired outboard windows. '
       'No control assignments or inferred real menu. All flight values match the existing study.')
art=Path.cwd()/'.research/mac-visual-r15/art'
uvname='Test face'
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
selection={
 'Standby_L':('DarkGlass','left',1),'Standby_R':('DarkGlass','right',1),
 'WindowStrip_L':('StripLens','strip',2),'WindowStrip_R':('StripLens','strip',2),
 'KeypadHousing':('LCD','key',1)}
emission={'left':1.19,'right':1.22,'key':.55,'strip':.33}


def shader(key,settings):
    material=bpy.data.materials.new('M_TJ_Study15_'+key)
    material.diffuse_color=(.012,.024,.023,1)
    graph=material.node_tree
    n=graph.nodes;link=graph.links.new
    p=n['Principled BSDF']
    p.location=(20,140)
    p.inputs['Base Color'].default_value=(.013,.031,.028,1) if key!='strip' else (.145,.217,.178,1)
    p.inputs['Roughness'].default_value=.24
    p.inputs['Specular IOR Level'].default_value=.27
    p.inputs['Emission Strength'].default_value=emission[key]
    tex=n.new('ShaderNodeUVMap')
    tex.location=(-1140,150);tex.uv_map=uvname
    scale=n.new('ShaderNodeVectorMath')
    scale.location=(-914,150);scale.operation='MULTIPLY';scale.name='Footprint'
    w,h=settings['shape'];size=settings['tile']
    scale.inputs[1].default_value=(size/w,size/h,1)
    add=n.new('ShaderNodeVectorMath')
    add.name='Selected sample';add.location=(-692,150);add.operation='ADD'
    tile=n.new('ShaderNodeTexImage')
    tile.name='Synthetic card';tile.label='TEST   /   '+key.upper();tile.location=(-468,150)
    src=art/settings['name']
    assert sha(src)==settings['image']
    q=bpy.data.images.load(str(src),check_existing=False)
    q.name='UPPER TEST • '+key;q.pack();q.filepath='//upper-'+key+'.png'
    assert q.colorspace_settings.name=='sRGB' and list(q.size)==settings['shape']
    assert hashlib.sha256(q.packed_file.data).hexdigest()==settings['image']
    tile.image=q
    tile.extension='EXTEND';tile.interpolation='Linear'
    link(tex.outputs[0],scale.inputs[0]);link(scale.outputs[0],add.inputs[0])
    link(add.outputs[0],tile.inputs[0]);link(tile.outputs[0],p.inputs['Emission Color'])
    n.active=tile
    field=add.inputs[1]
    for f,idx in settings['frames']:
        col=idx%settings['columns'];row=idx//settings['columns']
        step=settings['step'];m=settings['margin']
        field.default_value=((col*step+m)/w,(h-(row+1)*step+m)/h,0)
        if len(settings['frames'])>1:
            for i in (0,1):assert field.keyframe_insert(data_path='default_value',index=i,frame=f)
    if graph.animation_data:
        ad=graph.animation_data
        ad.action.name='AN_TJ_Study15_'+key
        for fc in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves:
            for k in fc.keyframe_points:k.interpolation='CONSTANT'
            fc.update()
    return material


def mount(o,old,new,num):
    # The original pieces are bevelled boxes, with an octagonal front cap.
    # Work on only the cap loops and keep the already printed housing UV active.
    slots=[j for j,m in enumerate(o.material_slots)if m.material.name=='M_TJ_Study_'+old]
    index,=slots
    mesh=o.data
    assert mesh.users==1 and uvname not in mesh.uv_layers
    active=mesh.uv_layers.active
    front=[p for p in mesh.polygons if p.material_index==index and p.normal.x<-.92 and len(p.vertices)==8]
    assert len(front)==num,o.name
    uv=mesh.uv_layers.new(name=uvname,do_init=False)
    if active is not None:
        mesh.uv_layers.active=active;active.active_render=True
    for face in front:
        u=Vector((0,-1,0))
        v=face.normal.cross(u).normalized()
        pts=[mesh.vertices[ix].co for ix in face.vertices]
        a=[p.dot(u)for p in pts];b=[p.dot(v)for p in pts]
        for loop,x,y in zip(face.loop_indices,a,b):
            uv.data[loop].uv=((x-min(a))/(max(a)-min(a)),(y-min(b))/(max(b)-min(b)))
    slot=o.material_slots[index]
    slot.link='OBJECT'
    slot.material=new
    mesh.update()
    return dict(caps=[p.index for p in front],slot=index,mat=new.name,uv=uv.name)


def apply():
    manifest=json.loads((art/'manifest.json').read_text())
    assert manifest['inputs']==sha(art/'inputs.json')
    for key,name in [('author','art.js'),('packing','pack.py'),('sampling','render.mjs')]:
        assert sha(Path(__file__).parent/'review'/name)==manifest[key]
    materials={k:shader(k,z) for k,z in manifest['maps'].items()}
    s=bpy.context.scene
    faces={}
    for name,(old,key,count) in selection.items():
        ob=s.objects['SM_TJ_In_'+name]
        faces[ob.name]=mount(ob,old,materials[key],count)
    caps=row.fit()
    s.frame_set(1)
    note=bpy.data.texts['MAC • Seated review']
    note.write('\nUPPER FACES   /   15\n'
      'The small left horizon and green right page use the same synthetic sequence as the main panel. '
      'The test menu is static. The four little outboard lenses use a passive pattern. '
      'The graphics, colours and legends are original proposals. No inputs are wired.\n')
    return dict(left_row=caps,manifest=sha(art/'manifest.json'),mounts=faces,emission=emission)


def validate(old,new):
    affected=sorted('SM_TJ_In_'+name for name in selection)
    delta={}
    for area,x in old.items():
        y=new[area]
        if area in ['timeline','eyes','lighting']:
            assert x==y
            continue
        assert x.keys()<=y.keys()
        fresh=sorted(y.keys()-x.keys())
        diff=sorted(k for k in x if x[k]!=y[k])
        assert diff==(affected if area=='slots' else ['SM_TJ_In_ShoulderKeys_L'] if area=='shapes' else []),(area,diff)
        if area=='uvs':assert fresh==sorted(k+' / '+uvname for k in affected),fresh
        elif area=='packed':assert fresh==sorted('UPPER TEST • '+k for k in emission)
        elif area=='actions':assert fresh==['AN_TJ_Study15_left','AN_TJ_Study15_right']
        else:assert not fresh
        delta[area]=dict(new=fresh,changed=diff)
    return delta
