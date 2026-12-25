"""V61. Bring the curved join around the four centre slots.

All figures are Blender-space choices for appearance. Re-use existing
faces, lining strips and light-catching edges. 14:16 and 12:09 for the
closed outline, 04:27 and 04:30 for how the number sits over the step.
"""
from math import sin,cos,radians
import bpy
from cutline import get,interp,clamp
from door_corner import renew_edge
from door_profile import skin_z,retouch
from door_satin import RECT
from mathutils import Vector

# MainDoor and MainLeaf have matching section indices in the closed pose.
# Ease the forward cut into the existing edge at the leg.
LEAD=(.114,.130,.147,.134,.108,.080,.056,.034,.031,.037,.042,.037,.028,.018,.009)
LINER=(.125,.134,.122,.102,.077,.053,.040,.017,.013,.018,.017,.014,.012,.009,.005)


def move_pair(door,leaf,lining):
    d=door.data
    b=leaf.data
    assert len(d.vertices)==len(b.vertices)==690 and d.users==b.users==1
    for j,change in enumerate(LINER if lining else LEAD):
        if change==0:continue
        def row(mesh):return [p.co.copy() for p in mesh.vertices[j*23:j*23+23]]
        df,lf=row(d),row(b)
        path=lf+df
        assert all(t.x<u.x for t,u in zip(path,path[1:]))
        yy=[(p.x,p.y)for p in path]
        zz=[(p.x,p.z)for p in path]
        for m,dots,origin,aft in ((d,df,df[0].x,False),(b,lf,lf[-1].x,True)):
            span=.364 if aft else max(.102 if lining else .196,change*1.99)
            for i,q in enumerate(dots):
                t=clamp(1.-abs(q.x-origin)/span)
                if not t:continue
                x=q.x+change*t
                offset=Vector((x-q.x,interp(yy,x)-q.y,interp(zz,x)-q.z))
                for n in (0,345):m.vertices[n+j*23+i].co+=offset
    for m in [d,b]:
        m.update()
        assert not m.validate()
        for j in range(15):
            xs=[v.co.x for v in m.vertices[j*23:j*23+23]]
            assert min(u-t for t,u in zip(xs,xs[1:]))>.008


def marking(door,sg):
    # The identity stays in the selectable paint. Cover height follows
    # the same opacity as V60. Fit the two figures between the raised forms.
    m=door.data
    uv=m.uv_layers['UV_Covers'].data
    band=m.uv_layers['UV_V21_Rim'].data
    a=radians(27)
    edge=[(abs(m.vertices[j*23].co.y),m.vertices[j*23].co.x)for j in range(15)]
    for p in m.polygons:
        for i in p.loop_indices:
            x,y,_=m.vertices[m.loops[i].vertex_index].co
            y=abs(y)
            q=x-interp(edge,y)
            band[i].uv=((q-RECT[0])/RECT[2],1.-(y+(.70 if sg<0 else 0.)-RECT[1])/RECT[3])
            if p.material_index:continue
            u,v=y-.583,x+1.036
            u,v=1.497*u+.098*v,1.015*v-.071*u
            xx=sg*(.728+u*cos(a)-v*sin(a))
            yy=.947+u*sin(a)+v*cos(a)
            uv[i].uv=((xx+1.6)/3.2,(yy-.333)/1.6)
    retouch(door)
    m.update()


def apply():
    scene=bpy.context.scene
    assert bpy.app.background and scene.frame_current==1
    scene.frame_set(337)
    bpy.context.view_layer.update()
    inv=get('Body').parent.matrix_world.inverted()
    changed=[]
    for side,sg in [('R',-1),('L',1)]:
        def piece(k):
            ob=get(k+'_'+side)
            changed.append(ob.name)
            return ob
        front=piece('MainDoor')
        aft=piece('MainLeaf')
        liner=piece('MainDoorInset')
        back=piece('MainLeafInset')
        for ob in (front,aft,liner,back):
            assert (inv@ob.matrix_world).translation.length<1.e-5
        # Pick up the foot of the existing visible inner strap. Keep
        # its original offset from the outside sheet. The old lining
        # already stops short of two of these vertices.
        foot=piece('MainCoverReturn0')
        xf=inv@foot.matrix_world
        anchor=xf.inverted()
        old=skin_z(front)
        move_pair(front,aft,False)
        move_pair(liner,back,True)
        surface=skin_z(front)
        for v in foot.data.vertices[4:]:
            p=xf@v.co
            delta=p.z-old(p.x,p.y)
            p.x+=.084
            p.z=delta+surface(p.x,p.y)
            v.co=anchor@p
        foot.data.update()
        renew_edge(liner,piece('MainDoorEdge'))
        renew_edge(back,piece('MainLeafEdge'))
        marking(front,sg)

    base=front.material_slots[0].material
    assert base.users==2 and base.name=='M_TJ_V2Lower_DoorDigits'
    n=base.node_tree.nodes
    n['V21 · Scattered ink'].inputs[1].default_value=.313
    n['V21 · Dense to scuffed'].inputs[1].default_value=.135
    n['V21 · Dry and bright ink'].inputs[1].default_value=-.138
    scene.frame_set(1)
    bpy.context.view_layer.update()
    return dict(changed=sorted(changed),paint=base.name,sources=['f20533','f20535','f17478','f06408','0270'])
