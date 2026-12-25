"""V70 • Narrow the forward roll and flatten the trailing sweep of both
existing side walls. The paired tank shells and the placement from V19
stay fixed. These coordinates are local art controls, not measurements.
"""
import bpy
from mathutils import Vector

# From bottom to top. Keep the first buried fore edge and the upper run
# that crosses the wing. Tighten the roll below the break in the slope.
CHIN=[-.148,-.143,-.141,-.137,-.134,-.132,-.131,-.131,-.132,-.134,
      -.142,-.158,-.279,-.339,-.353,-.358]
# Extend the lower return toward the existing rear corner. The view
# behind the join is uncertain. Leave the V19 seat alone at both ends.
HEEL=[-2.202,-2.229,-2.334,-2.401,-2.473,-2.538,-2.624,-2.691,-2.756,-2.790,-2.813]
DROP=[.005,.006,.006,.006,.006,.005,.005,.004,.003,.001,0.]


def ease(t):
    t=min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def fairing():
    col=bpy.data.collections['10  |  Tank pair']
    objs=[col.objects['SM_TJ_TankBlend_'+k] for k in 'LR']
    mesh=objs[0].data
    assert mesh==objs[1].data and mesh.users==2 and mesh.name=='TankBlend'
    assert len(mesh.vertices)==1120 and len(mesh.uv_layers)==2
    for o,sign in zip(objs,(1,-1)):
        assert (o.location-Vector((-.216,sign*1.726,1.182))).length<1e-5
    return mesh


def return_tone(mesh):
    # Lift the narrow lower return into the family of greys above it.
    # Singapore is in bright reflected light. Do not bake its light or
    # copy the deep shade from the rollout into the paint.
    palette={0:(.221,.264,.295),1:(.156,.187,.213),2:(.077,.096,.113),
             4:(.190,.225,.252)}
    for index,c in palette.items():
        mat=mesh.materials[index]
        assert mat.users==1
        nodes=mat.node_tree.nodes
        ramp=nodes['Color Ramp']
        assert ramp.label=='Base Color variation'
        for spot,k in zip(ramp.color_ramp.elements,(.915,1.085),strict=True):
            spot.color=(*[a*k for a in c],1.)
        mat.diffuse_color=(*c,1.)
        nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1.)
    return {mesh.materials[k].name:t for k,t in palette.items()}


def apply():
    mesh=fairing()
    v=mesh.vertices
    start=[p.co.copy() for p in v]
    for i,front in enumerate(CHIN):
        row=v[i*30:i*30+30]
        old=row[15].co.x
        tail=row[0].co.x
        for p in row:
            x=p.co.x
            if x>old-.29:
                a=ease(1.+(x-old+.117)/.173)
                p.co.x+=a*(front-old+min(.116,old-x)*.626*(1.-ease((i-10.)/6.)))
                p.co.z-=a*(.0039*(1.-ease((i-4.)/3.)))
            if i<len(HEEL) and x<-1.625:
                a=ease((-1.625-x)/(-1.625-tail-.138))
                p.co.x+=a*(HEEL[i]-tail)
                p.co.z-=a*DROP[i]
    v[570].co=sum((v[j].co for j in range(30)),Vector())/30
    mesh.update()
    assert not mesh.validate()
    ids=[p.index for p,a in zip(v,start,strict=True) if (p.co-a).length>1e-7]
    assert max(ids)==570
    return dict(tones=return_tone(mesh),moved=len(ids),front=CHIN,aft=HEEL,buried=570)
