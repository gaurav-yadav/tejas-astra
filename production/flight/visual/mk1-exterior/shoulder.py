"""V6. The shoulder hood and small triangular mark below the brake.

Use the leading dark edge, top ridge, nearby yellow 2 and fixed shoulder
for silhouette. See AW 0100, 0104, 0296 and opposite 0841. The face is
modelled for crisp light and shade. Depth and mirroring are estimates.
"""
import bpy
from math import pi,cos,sin
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scoops import Loft
from weather import grain


def swatch(name,col,r=.48,m=.13):
    mat=bpy.data.materials.new('M_TJ_V6_'+name)
    mat.diffuse_color=(*col,1.)
    mat.roughness=r
    mat.metallic=m
    mat.use_nodes=True
    base=mat.node_tree.nodes['Principled BSDF']
    base.inputs['Base Color'].default_value=mat.diffuse_color
    base.inputs['Roughness'].default_value=r
    base.inputs['Metallic'].default_value=m
    grain(mat,.058,.043,133.,.000057)
    return mat


def hood(tree,ob,sign,paints):
    # Trace a narrow shoe following the changing body camber. The lower
    # lip turns into the shadow and disappears into the adjacent skin.
    arc=[(1,.18),(.99,.6),(.948,.836),(.844,.931),(.724,.968),
         (.353,.993),(0,1.),(-.353,.993),(-.724,.968),(-.844,.931),
         (-.948,.836),(-.99,.6),(-1,.18),(-1.08,.044),(-1.14,0),
         (-1.14,-.086),(-.61,-.13),(0,-.13),(.61,-.13),(1.14,-.086),
         (1.14,0),(1.08,.044)]
    # A broad roll behind the leading shadow. A slightly raked entrance.
    rings=[]
    for k,(x,width,h,rake) in enumerate([
        (-2.663,.039,.003,-.008),(-2.639,.039,.011,-.009),
        (-2.594,.041,.027,-.008),(-2.536,.043,.046,-.004),
        (-2.49,.044,.056,-.003),(-2.450,.045,.060,.001),
        (-2.421,.045,.061,.003),(-2.414,.044,.060,.004),
        (-2.411,.042,.059,.004),(-2.410,.040,.057,.004),
        (-2.411,.038,.055,.004),(-2.415,.037,.054,.004),
        (-2.424,.036,.052,.004),(-2.443,.035,.050,.004),
        (-2.464,.034,.046,.004)]):
        ring=[]
        for u,v in arc:
            # Fold the lower part of the mouth inside the projecting
            # footprint. Keep the inner curve clear of the outside lip.
            if k>=10 and v<=.044:
                u*=.809 if v<.044 else .885
            xx=-2.423+.684*(x+2.41)+rake*u
            y=sign*(.754 + u*width*1.045 + .016*(x+2.41))
            seat=tree.ray_cast((xx,y,3.2),(0,0,-1))[0]
            assert seat and seat.z>2.3
            if v<0:
                z=seat.z-.0034 if k<10 else seat.z+.0018
            else:
                z=seat.z+v*h*.755+(max(0.,1-v*3.)*.0034 if k>=10 else 0.)
            if k==0:z-=.0039
            ring.append((xx,y,z))
        rings.append(ring)
    relief=Loft()
    relief.add(rings,['Skin']*5+['Pale']*3+['Skin','Pale','Edge','Inside','Inside','Dark'],sign)
    g=ob.data
    assert g.users==1 and len(g.vertices)==16 and ob.parent.name=='TJ • Root'
    assert [o.type for o in ob.modifiers]==['SOLIDIFY']
    ob.modifiers.remove(ob.modifiers[0])
    g.clear_geometry()
    g.from_pydata(relief.points,[],[f for f,t,uv,smooth in relief.faces])
    g.materials.clear()
    order=list(paints)
    for key in order:g.materials.append(paints[key])
    uv=g.uv_layers.get('UV_Base') or g.uv_layers.new(name='UV_Base')
    for p,(_,t,coords,smooth)in zip(g.polygons,relief.faces,strict=True):
        p.material_index=order.index(t)
        p.use_smooth=smooth
        for n,xy in zip(p.loop_indices,coords,strict=True):uv.data[n].uv=xy
    g.update()
    assert not g.validate()
    return len(g.vertices)


def mark(tree,ob,sign,paints):
    # Remap the tapered outline and its dark inset together. Register the
    # back of the old floating applique against the actual skin. The sides
    # keep their bright leading lip with a quieter shadow along the cusp.
    g=ob.data
    assert len(g.vertices)==58 and g.users==1
    for i,v in enumerate(g.vertices):
        p=v.co
        x=-4.555+(p.x+4.555)*1.131
        z=2.132+(p.z-2.132)*1.092
        q=tree.ray_cast((x,sign*1.6,z),(0,-sign,0))[0]
        assert q and sign*q.y>.55
        t=max(.0,min(1.,(x+4.618)/.107))
        d=(-.0019,.0012+.0013*t,.0022+.0043*t,.00066+.00049*t)[i//14 if i<56 else 0 if i==56 else 3]
        v.co=Vector((x,q.y+sign*d,z))
    for i,k in enumerate(('Skin','Skin','Edge','Inside','Dark','Edge')):
        g.materials[i]=paints[k]
    # A narrow sloped highlight on the triangular throat, as in 0296.
    for i in [63,65,67]:
        g.polygons[i].material_index=0
    g.vertices[53].co.y+=sign*.00074
    g.vertices[54].co.y+=sign*.00061
    g.update()
    assert not g.validate()


def low_mark(s,tree,paints):
    # Keep the visible dark glint on the right (0841, 0852). On the
    # left, 0100/0104 and 0296 do not resolve a matching bright post.
    # Retain a low paint-coloured dot in case it is hidden by the angle.
    result={}
    for k,bands,paint in [
            ('AftGlint',[(.021,-.004),(.020,.0021),(.017,.0032)],'Edge'),
            ('AftGlintLens',[(.0155,.001),(.0148,.00385)],'Skin')]:
        ob=s.objects['SM_TJ_'+k+'_L']
        g=ob.data
        assert g.users==1 and len(g.vertices)==len(bands)*12
        for i,v in enumerate(g.vertices):
            r,h=bands[i//12]
            angle=i*pi/6
            x=-3.119+r*cos(angle)
            y=.615+r*sin(angle)*.794
            q=tree.ray_cast((x,y,3.2),(0,0,-1))[0]
            assert q and q.z>2.36
            v.co=Vector((x,y,q.z+h))
        g.materials[0]=paints[paint]
        g.update()
        assert not g.validate()
        result[k+'_L']=len(g.vertices)
    return result


def apply():
    s=bpy.context.scene
    body=s.objects['SM_TJ_Body']
    assert body.parent.name=='TJ • Root' and s.frame_current==1
    m=body.data
    tree=BVHTree.FromPolygons([v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons])
    paints={'Skin':swatch('Hood',(.163,.207,.228),.528,.15),
            'Pale':swatch('HoodLip',(.267,.327,.347),.368,.29),
            'Edge':swatch('HoodRim',(.072,.096,.114),.432,.29),
            'Inside':swatch('Inside',(.021,.028,.034),.624,.085),
            'Dark':swatch('Shadow',(.006,.009,.013),.789,.018)}
    changed=low_mark(s,tree,paints)
    for side,sign in [('L',1),('R',-1)]:
        get=lambda n:s.objects['SM_TJ_'+n+'_'+side]
        changed['BackInlet_'+side]=hood(tree,get('BackInlet'),sign,paints)
        mark(tree,get('AftTaper'),sign,paints)
        changed['AftTaper_'+side]=58
    return dict(changed=changed,source=['0100','0104','0296','0841'],
                note='Visual apertures only, right shoulder profile and triangular scale provisional.')
