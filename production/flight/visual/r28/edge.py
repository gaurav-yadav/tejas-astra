"""Local appearance study of the short aft field. The photo constrains
the visible silhouette only. Two small returns borrow the existing short
door poses and are purely a means of keeping the study covered in flight.
"""
import bpy,math
from mathutils import Vector as V,Matrix
PREFIX='SM_TJ_'
NEW=set()
SHAPES=set()
MOVED=set()
CURVES=set()
BOUNDARY=2.485
MARGIN=.005
LIP=.101

def treatment(side):
    s=bpy.context.scene
    sign=1 if side=='L'else -1
    root=s.objects['TJ • Root']
    body=lambda x:s.objects[PREFIX+x+'_'+side]
    control=s.objects['CTRL_TJ_FrontDoor_'+side]
    centre=V(control.location)
    assert (centre-V((2.4055,sign*.209,1.428397))).length<.00001
    delta=V((0,sign*(LIP-.209),-.0238))
    assert control.delta_location.length<1.e-6
    face=body('FrontDoor')
    # Interpolate the actual parent skin at each new corner, on the original
    # outer surface. Vertex order stays the same. No opening is moved.
    baseline=[v.co.copy()for v in face.data.vertices[:345]]
    x0,y0,_=baseline[0]
    x1,y1,_=baseline[-1]
    def z(x,y):
        u=(x-x0)/(x1-x0)*22
        w=(y-y0)/(y1-y0)*14
        assert -.001<=u<=22.001 and -.001<=w<=14.001,(x,y,u,w)
        i=max(0,min(21,math.floor(u)));j=max(0,min(13,math.floor(w)))
        a=j*23+i
        line=lambda k:baseline[k].z*(1+i-u)+baseline[k+1].z*(u-i)
        return line(a)*(1+j-w)+line(a+23)*(w-j)
    def remap(ob,xa,xb,ymin,ymax):
        def one(v):
            x,y,h=v[:3]
            p=(x-x0)/(x1-x0)
            q=(y-y0)/(y1-y0)
            xn=xa+p*(xb-xa);yn=sign*(ymin+q*(ymax-ymin))
            v.x,v.y,v.z=xn,yn,z(xn,yn)+(h-z(x,y))
        if ob.type=='MESH':
            assert ob.data.users==1 and len(ob.data.vertices)==690
            for v in ob.data.vertices:one(v.co)
            ob.data.update()
            assert min(p.area for p in ob.data.polygons)>1e-7
        else:
            for sp in ob.data.splines:
                for v in sp.points:one(v.co)
            ob.data.update_tag()
    def clone(o,k):
        name=o.name[:o.name.index('_TJ_')+4]+k+'_'+side
        assert name not in s.objects
        out=o.copy()
        if o.data:
            out.data=o.data.copy()
            out.data.name=name+' • art'
        out.name=name
        o.users_collection[0].objects.link(out)
        assert out.name==name
        NEW.add(name)
        return out
    # Keep the wide forward opening and the narrow bridge piece unchanged.
    # Reuse exactly the parent rotation keys, offsetting only the centre.
    pivot=clone(control,'FrontReturn')
    pivot.delta_location=delta
    assert pivot.animation_data.action==control.animation_data.action
    assert pivot.animation_data.action_slot==control.animation_data.action_slot
    pivot['art_note']='Shallow rear edge. Shares the adjacent front door action in this study.'
    end=BOUNDARY-MARGIN
    plate=clone(face,'FrontReturn')
    plate.parent=pivot
    plate.matrix_parent_inverse=Matrix.Translation(-(centre+delta))
    remap(plate,x0,end,.005,LIP-.006)
    SHAPES.add(plate.name)
    patch=clone(face,'FrontShoulder')
    patch.parent=root
    patch.matrix_parent_inverse=Matrix.Identity(4)
    remap(patch,x0,end,LIP+.006,.204)
    SHAPES.add(patch.name)
    for name in ('FrontDoor','FrontDoorInset','FrontDoorEdge'):
        item=body(name)
        remap(item,BOUNDARY+MARGIN,x1,.005,.204)
        MOVED.add(item.name)
        if item.type=='CURVE':CURVES.add(item.name)
    return dict(hide=patch.name,return_panel=plate.name,shared=control.animation_data.action.name,
                shift=list(delta),divide=BOUNDARY)
