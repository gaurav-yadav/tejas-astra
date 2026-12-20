"""Static control-face art for the saved Mac cockpit. Geometry edits are local.
D3 and H1 support the key groups. A2/H1/E1 support the bezel pattern, with
the least confidence at the centre screen's obscured inboard positions.
"""
from math import radians,cos,sin
import bpy,bmesh
import numpy as np
from mathutils import Vector as V
import paint_layers as l
from parts import srgb
def keyboard(q):
    # Undo r04's visual taper, then invert the local plane. The window
    # and switch depths remain as authored. These are model coordinates.
    x=(q.x-.255*3.413)/.745-3.340
    z=(q.z-2.532)/.918+2.531-2.462
    a=radians(6)
    return -q.y/.920,x*sin(a)+z*cos(a),-x*cos(a)+z*sin(a)
def panel(q):
    a=radians(11)
    x=q.x-3.422;z=q.z-2.38
    return -q.y,x*sin(a)+z*cos(a),-x*cos(a)+z*sin(a)
def prune(o,verts):
    m=o.data
    assert m.users==1 and not len(m.uv_layers)
    bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table()
    drop={bm.verts[k] for k in verts}
    assert all(e.other_vert(v) in drop for v in drop for e in v.link_edges)
    bmesh.ops.delete(bm,geom=list(drop),context='VERTS')
    assert all(e.is_manifold for e in bm.edges)
    bm.to_mesh(m);bm.free()
    m.update()
def packed(name,fields):
    h,w=fields[0].shape
    img=bpy.data.images.new('TJ • V04 • '+name,width=w,height=h,alpha=False)
    img.colorspace_settings.name='Non-Color'
    rgba=np.ones((h,w,4),dtype=np.float32)
    for i,matte in enumerate(fields):rgba[:,:,i]=matte
    img.pixels.foreach_set(rgba.ravel())
    img.update();img.filepath_raw='//paint/V04-'+name+'.png'
    img.file_format='PNG';img.pack()
    assert img.packed_file
    return img
def pad():
    # Preserve the raised arrows and plus/minus. Numeric glyphs move to
    # the key faces so that the smaller compass letters can share their keys.
    o=l.obj('In_KeyMarks')
    assert len(o.data.vertices)==512
    xf=l.space(o)
    drop=[]
    for i in range(0,512,8):
        centre=sum((xf@o.data.vertices[j].co for j in range(i,i+8)),V())/8.
        u,v,d=keyboard(centre)
        if -.018<v<.041 and -.0695<u<-.026:
            assert abs(d-.02642)<.000002
            drop.extend(range(i,i+8))
    assert drop==list(range(96,488))
    prune(o,drop)
    assert len(o.data.vertices)==120
    m=l.isolated(o,0,'ArrowInk')
    p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=m.diffuse_color=srgb('cee3d8')
    p.inputs['Emission Color'].default_value=srgb('c8e1d1')
    p.inputs['Emission Strength'].default_value=.188
    # A duplicate solid strip in front of the new printed rule crosses
    # the ABC group in the first trials. Remove that one loose bar only.
    collar=l.obj('In_KeyCollars')
    assert len(collar.data.vertices)==864
    old_ids=list(range(800,808))
    frame=l.space(collar)
    centre=keyboard(sum((frame@collar.data.vertices[j].co for j in old_ids),V())/8.)
    assert all(abs(a-b)<.000003 for a,b in zip(centre,(-.048,.0426,.02255)))
    prune(collar,old_ids)
    img=l.pack('Key-legends',raw=True)
    uv='UV_V04_Labels'
    def layout(poly,pts):
        face=[keyboard(i)for i in pts]
        if max(q[2]for q in face)-min(q[2]for q in face)>.000016:return
        if min(q[2]for q in face)<(.02216 if housing_mode else .025):return
        return [(.5+u/.160,.5+(v+.010)/.160)for u,v,d in face]
    keys=l.obj('In_KeypadButtons')
    housing_mode=False
    front=l.add_uv(keys,uv,layout)
    assert front==38,front
    notes=[]
    # Desaturate the four hues slightly. Use a quiet off-white on the
    # raised faces. D3's bright product-test display is excluded.
    for i,(name,swatch) in enumerate([('Sea','4a6664'),('Grey','666963'),('Brick','7b4f54'),('Cool','415976')]):
        assert keys.material_slots[i].material.name=='M_TJ_Study_'+name+'Key'
        m=l.isolated(keys,i,name+'Key')
        p=m.node_tree.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value=m.diffuse_color=srgb(swatch)
        p.inputs['Specular IOR Level'].default_value=.327
        collar=l.ink(m,uv,img,'d4e7d9',.962,0,.184,.483)
        notes.append(collar)
    base=l.obj('In_KeypadHousing')
    assert base.material_slots[2].material.name=='M_TJ_Study_BlueBlack'
    housing_mode=True
    def housing(poly,pts):
        if poly.material_index==2:return layout(poly,pts)
    assert l.add_uv(base,uv,housing)==1
    m=l.isolated(base,2,'KeypadInk')
    l.ink(m,uv,img,'ccd9d9',.89,1,.098,.435)
    # Green holds the grouped rules, blue the lower line of type. Control
    # their common value separately from the button face swatches.
    nodes=m.node_tree.nodes;link=m.node_tree.links.new
    split=next(n for n in nodes if n.label=='Printed groups')
    mix=nodes.new('ShaderNodeMath');mix.operation='MAXIMUM';mix.label='Rules and lower strip'
    mix.location=(split.location.x+148,split.location.y-226)
    clients=[output.to_socket for output in split.outputs[1].links]
    link(split.outputs[1],mix.inputs[0]);link(split.outputs[2],mix.inputs[1])
    for sock in clients:link(mix.outputs[0],sock)
    return dict(image=img.name,faces=front,materials=notes,removed_digit_blocks=len(drop)//8,retained_raised_marks=15)

def bezel():
    # Use the actual mesh centres and keep all top/bottom keys and corner screws.
    # Remove the paired middle round keys. Divide the remaining four evenly
    # between the corner fixtures. Do not touch the display planes or bitmaps.
    n=1536
    t=(np.arange(n,dtype='f')+.5)/n
    x,y=t[None,:]-.5,t[:,None]-.5
    ring=np.zeros((n,n),dtype='f');leaders=np.zeros_like(ring)
    for j in [-1.5,-.5,.5,1.5]:
        v=j*.17
        a,b=abs(abs(x)-.456),y-v
        dist=np.hypot(a,b)
        gap=np.clip((-b-.020)*n+.5,0,1)*np.clip((.0058-a)*n+.5,0,1)
        np.maximum(ring,np.clip((.0287-dist)*n+.5,0,1)*(1.-gap),out=ring)
    for j in [-2,-1,0,1,2]:
        dy=abs(y)-.393
        dx=abs(x-j*.14+np.sign(y)*(.402-abs(y))*.201)
        val=np.minimum(.00202-dx,np.minimum(dy+.0075,.046-dy))
        np.maximum(leaders,np.clip(val*n+.5,0,1),out=leaders)
    img=packed('Bezel details',[leaders,ring,np.zeros_like(ring)])
    uv='UV_V04_Surround'
    notes={}
    for label,x0,y0,width,side in [('left',-.151,-.025,.145,.1145),('right',.151,-.025,.145,.1145),
                                    ('centre',0.,-.104,.140,.110)]:
        o=l.obj('In_Keys_'+label)
        m=o.data;xf=l.space(o)
        assert len(m.vertices)==1432 and not m.uv_layers
        a=radians(11)
        drop=[];moved=0
        for k in (-1,1):
            for j in range(-2,3):
                # Five independent bundles per side, each following the original
                # two rectangular pieces. Verify all three cylindrical shells.
                start=(0 if k<0 else 716)+(j+2)*116+32
                ids=list(range(start,start+84))
                for r in range(3):
                    cx,cy,cz=panel(sum((xf@m.vertices[i].co for i in ids[28*r:28*(r+1)]),V())/28.)
                    assert abs(cx-x0-k*(width*.5-.0063))<.000003 and abs(cy-y0-j*side*.177)<.000003,(label,k,j,cx,cy)
                if j==0:
                    drop.extend(ids)
                else:
                    delta=(j-(-.5 if j<0 else .5))*.17*width-j*side*.177
                    shift=xf.inverted().to_3x3()@V((sin(a)*delta,0,cos(a)*delta))
                    for i in ids:m.vertices[i].co+=shift
                    moved+=1
        assert len(drop)==168 and moved==8
        prune(o,drop)
        def uvframe(p,pts):
            return [(.5+(u-x0)/width,.5+(v-y0)/width)for u,v,d in map(panel,pts)]
        def front(p,pts):
            if p.material_index!=3:return
            return uvframe(p,pts)
        l.add_uv(o,uv,front)
        if label=='left':
            rim=bpy.data.materials['M_TJ_V01_KeyRings']
            n0=rim.node_tree.nodes
            tex=next(i for i in n0 if i.type=='TEX_IMAGE')
            assert tex.image.name=='TJ • Bezel borders'
            tex.image=img;tex.extension='CLIP'
            channel=n0.new('ShaderNodeUVMap')
            channel.uv_map=uv;channel.label='Four side keys';channel.location=(-827,638)
            rim.node_tree.links.new(channel.outputs[0],tex.inputs[0])
            n0['Mix (Legacy)'].inputs[2].default_value=srgb('d7dad3')
        frame=l.obj('In_Frame_'+label)
        assert o.material_slots[3].material==rim
        assert frame.material_slots[2].material.name=='M_TJ_Study_Black'
        def line_face(p,pts):
            if p.material_index!=2:return
            coords=[panel(v)for v in pts]
            if max(c[2] for c in coords)-min(c[2] for c in coords)<.00002 and min(c[2]for c in coords)>(.036 if label=='centre' else .030):
                return uvframe(p,pts)
        count=l.add_uv(frame,uv,line_face)
        mat=l.isolated(frame,2,'Leader_'+label)
        l.ink(mat,uv,img,'cdd4cd',.844,0,.054)
        notes[label]=dict(side_buttons=moved,rectangular_buttons=10,leader_faces=count)
    return notes

def ledges():
    # Small grouping lines only. No function names or inferred switch legends.
    n=768
    x=3.24+(np.arange(n,dtype='f')[None,:]+.5)*(.15/n)
    y=.183+(np.arange(448,dtype='f')[:,None]+.5)*(.088/448)
    patterns=[]
    for side in ['L','R']:
        image=np.zeros((448,n),dtype='f')
        def add(d,strength,thick=.00025):
            np.maximum(image,np.clip(.5+(thick-abs(d))*n/.15,0,1)*strength,out=image)
        for u,v,w,h in [(3.274,.225,.046,.045),(3.343,.228,.059,.056)]:
            dx=abs(x-u)-w/2+.003
            dy=abs(y-v)-h/2+.003
            add(np.hypot(np.maximum(dx,0),np.maximum(dy,0))+np.minimum(np.maximum(dx,dy),0)-.003,.72)
        for u in ([3.327,3.357] if side=='L' else [3.327]):
            for v in [.212,.244]:
                add(np.hypot(x-u,y-v)-.00945,.76,.0003)
        patterns.append(image)
    img=packed('Console lines',patterns+[np.zeros_like(patterns[0])])
    uv='UV_V04_Group'
    notes={}
    for i,side in enumerate(['L','R']):
        ledge=l.obj('In_SidePanel_'+side)
        def surface(f,pts):
            if f.material_index!=0:return
            if min(q.z-2.264-(q.x-3.29)*.065 for q in pts)<.00749:return
            return [((q.x-3.24)/.15,(abs(q.y)-.183)/.088)for q in pts]
        faces=l.add_uv(ledge,uv,surface)
        assert faces==2,faces
        m=l.isolated(ledge,0,'Plate_'+side)
        l.ink(m,uv,img,'ccd2c9',.72,i,.027)
        notes[side]=dict(faces=faces,material=m.name)
    return notes

def apply():
    return dict(control_panel=pad(),main_displays=bezel(),forward_plates=ledges())
