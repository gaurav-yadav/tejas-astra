"""Apply lower cover art to V2 and refit the visible marks at 14:16."""
from mathutils.bvhtree import BVHTree
from math import tau,cos,sin
import bpy
from cutline import get,skin,look
import coating

def lower_skin(name):
    mesh=get(name).data
    tree=BVHTree.FromPolygons([v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons])
    def height(x,y):
        p=tree.ray_cast((x,y,.91),(0,0,1),.96)[0]
        assert p is not None,(x,y,name)
        return p.z
    return height

def refit():
    # The four long marks, offset double rectangle and tiny forward row
    # all lie on shallow hosts. Register them in those surfaces, not world space.
    z=lower_skin('V1_CentreSkin')
    marks=get('V1_LowerSlots')
    assert len(marks.data.vertices)>303
    for i,v in enumerate(marks.data.vertices[:303]):
        x,y,h=v.co
        if i<200:
            old=(-1.30355,-1.21315,-1.12285,-1.02935)[i//50]
            xx=old-.081+(x-old)*.814
            yy=y*.956
        else:
            xx=-2.045+(x+2.0473)*.586
            yy=.085+(y-.09061)*1.103
        v.co=(xx,yy,h+z(xx,yy)-z(x,y))
    marks.data.update()
    z=lower_skin('Body')
    q=get('V1_LowerInsets').data
    keep=set(j for p in q.polygons for j in p.vertices if q.vertices[j].co.x>-.32)
    assert len(keep)==50
    for j in keep:
        v=q.vertices[j]
        x,y,h=v.co
        xx=x-.173;yy=y+.031
        v.co=(xx,yy,h+z(xx,yy)-z(x,y))
    q.update()

def service_field():
    body=get('Body')
    z=lower_skin('Body')
    verts=[];faces=[];slots=[]
    def fill(pts,h,i):
        f=[]
        for x,y in pts:
            f.append(len(verts));verts.append((x,y,z(x,y)-h))
        faces.append(f);slots.append(i)
    def dot(x,y,r,h,t,n=12):
        fill([(x+r*cos(i*tau/n),y-r*sin(i*tau/n)) for i in range(n)],h,t)
    x=-.242;y=.171
    fill([(x+a,y+b)for a,b in [(-.038,-.010),(-.038,.01),(-.011,.024),(.022,.024),(.022,-.024),(-.011,-.024)]],.00136,0)
    fill([(x-.018,y-.012),(x-.018,y+.012),(x+.008,y+.014),(x+.008,y-.014)],.00188,1)
    dot(x-.013,y,.006,.00224,2)
    for x,y in [(-.211,-.188),(-.148,.061),(.003,.209),(.009,-.191)]:
        dot(x,y,.0064,.00105,2)
        dot(x+.001,y,.0032,.00148,3)
    skin('KeelMarks',body,verts,faces,
         [look('KeelAmber',(.84,.446,.033)),look('KeelBright',(.983,.637,.087)),
          look('KeelIndent',(.058,.073,.084)),look('KeelNick',(.254,.282,.273),.41,.28)],slots)

def apply():
    s=bpy.context.scene
    s.frame_set(337);bpy.context.view_layer.update()
    inv=get('Body').parent.matrix_world.inverted()
    refit();service_field()
    image=coating.texture('TJ • V2 • Lower covers','keel.png')
    def project(ob):
        mat=inv@ob.matrix_world
        def mapping(face,points):
            return [((x+2.56)/2.56,.5-y/1.92) for x,y,z in (mat@q for q in points)]
        return mapping
    parts=[get('V1_CentreSkin')]
    for side in 'LR':
        for k in ('MainDoor','MainLeaf','V05_DoorFairing','V1_Margin','V2_ForeFill'):
            parts.append(get(k+'_'+side))
    art=coating.seat_rows(parts,'V2Lower',image,project)
    s.frame_set(1);bpy.context.view_layer.update()
    return art
