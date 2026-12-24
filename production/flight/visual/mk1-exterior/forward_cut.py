"""Lower nose, f20532/35 in flight and f01134 extended.
Keep two animated leaves. Rebalance the paint and narrow the longitudinal
joints that dominate the fly-under. The fixed blade position is approximate.
"""
from math import tau,cos,sin
from mathutils.bvhtree import BVHTree
import bpy
from cutline import get,skin,look,lerp

def reduce_joint(key,sg,lo,hi,rad,start=None,end=None):
    ob=get(key+('_L'if sg>0 else '_R'))
    m=ob.data
    assert len(m.vertices)==690 and m.users==1
    # Draw only the outermost rows into the joint. Internal face/UV
    # correspondence stays in place around the stencils and hinge.
    for i,v in enumerate(m.vertices):
        col=i%23;row=(i//23)%15
        dx=dy=0.
        if row in (0,14):
            new=lo if row==0 else hi
            if new is not None:
                p=m.vertices[i+(23 if not row else -23)].co
                dy=sg*new-v.co.y
                v.co.z+=dy*(p.z-v.co.z)/(p.y-v.co.y)
                v.co.y+=dy
        if col in (0,22):
            new=start if col==0 else end
            if new is not None:
                p=m.vertices[i+(1 if not col else -1)].co
                dx=new-v.co.x
                v.co.z+=dx*(p.z-v.co.z)/(p.x-v.co.x)
                v.co.x+=dx
    m.update()
    ob.modifiers['Rolled highlight'].width=rad

def blade():
    body=get('Body')
    tree=BVHTree.FromPolygons([v.co for v in body.data.vertices],[p.vertices[:] for p in body.data.polygons])
    def z(x,y):
        pt=tree.ray_cast((x,y,.9),(0,0,1),1.)[0]
        assert pt is not None,(x,y)
        return pt.z
    ob=get('LowerBlade')
    for v in ob.data.vertices:
        x,y,a=v.co
        xx=x-.176
        v.co=(xx,y,a+z(xx,y)-z(x,y))
    ob.data.update()
    ob=get('V1_ChinPair')
    for v in ob.data.vertices:
        x,y,a=v.co;xx=x-(.062 if x>4.5 else 0)
        v.co=(xx,y,z(xx,y)-.00054)
    ob.data.update()
    verts=[];faces=[];mats=[]
    def vertex(x,y,d):
        verts.append((x,y,z(x,y)-d));return len(verts)-1
    def face(f,t):
        faces.append(f);mats.append(t)
    def mark(x,y,profile):
        prev=None
        for a,b,h,col in profile:
            ring=[vertex(x+a*cos(k*tau/16),y-b*sin(k*tau/16),h)for k in range(16)]
            if prev:
                for j,p in enumerate(prev):
                    face((prev[j-1],p,ring[j],ring[j-1]),col)
            prev=ring
        mid=vertex(x,y,h)
        for i in range(16):face((prev[i-1],prev[i],mid),col)
    mark(4.501,0,[(.073,.057,.0002,0),(.070,.054,.00056,0),(.066,.051,.002,1),(.064,.049,.003,2),
                    (.05,.036,.0035,2),(.044,.03,.0038,0),(.04,.026,.0065,1)])
    for sg in (1,-1):
        mark(4.491,.057*sg,[(.016,.015,.0006,0),(.012,.011,.0022,1),(.010,.009,.003,3)])
        mark(4.458,.031*sg,[(.005,.005,.005,0),(.003,.003,.0061,4)])
        mark(4.544,.03*sg,[(.005,.005,.005,0),(.003,.003,.0061,4)])
        for x in (4.244,4.694):
            mark(x-.015,.018*sg,[(.0038,.0038,.00092,1),(.002,.002,.00155,2)])
    mark(4.405,0,[(.017,.015,.00025,0),(.013,.011,.0018,1),(.011,.01,.0028,3)])
    inks=[look('KeelGap',(.047,.056,.061)),look('KeelRim',(.112,.135,.151),.48,.32),
          look('KeelSeat',(.174,.207,.219),.49,.18),look('KeelOchre',(.666,.373,.057),.53),
          look('KeelBolt',(.375,.388,.36),.367,.56)]
    skin('KeelTrim',body,verts,faces,inks,mats)

def apply():
    s=bpy.context.scene
    s.frame_set(337);bpy.context.view_layer.update()
    for sg in (1,-1):
        reduce_joint('FrontLeaf',sg,.00043,None,.0007,2.93125)
        reduce_joint('FrontStep',sg,.00064,.109,.0009,2.8235,2.924)
        reduce_joint('FrontReturn',sg,.0013,None,.00078,1.990)
        reduce_joint('FrontShoulder',sg,None,.20735,.0008,1.990)
        reduce_joint('FrontDoor',sg,.0036,None,.00142)
    mat=bpy.data.materials['M_TJ_V1_NosePanel']
    assert mat.users==2
    mat.diffuse_color=(.215,.255,.282,1.)
    mat.node_tree.nodes['Color'].outputs[0].default_value=mat.diffuse_color
    blade()
    s.frame_set(1);bpy.context.view_layer.update()
    return dict(coverage=['lower split','blade seat','two white patches'],refs=['f20532','f20535','f01134'],
                note='Apparent single fore panel at a distance. Retained existing split in motion. Small base accents estimated.')
