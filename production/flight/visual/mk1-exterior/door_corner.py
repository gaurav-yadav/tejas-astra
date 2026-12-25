"""V21 • Shape the moving lower corners around the painted face.

The centre step and rising outer profile come from f06408 and 0270.
Transfer to the stowed silhouette in f20533 is a visual compromise.
Keep both faces complementary in the existing closed pose. The original
linings retain the local planes used by the three exposed returns.
"""
import bpy
from cutline import get,clamp,interp

# Delta along the local fore-aft axis in the folded game mesh.
# Tables interpolate the left and right sides of the same rolled corner.
CAMBER=((.25,-.029),(.296,-.033),(.34,-.024),(.391,-.012),
        (.43,-.004),(.49,.0),(.55,.0),(.596,.003),(.636,.008),
        (.682,.020),(.721,.025),(.765,.033),(.805,.056),(.848,.064))


def renew_edge(skin,edge):
    loop=[*range(23),*[i*23+22 for i in range(1,15)],
          *[322+i for i in reversed(range(22))],*[i*23 for i in reversed(range(1,14))]]
    pts=[p for spline in edge.data.splines for p in spline.points]
    for p,i in zip(pts,loop,strict=True):
        v=skin.data.vertices[i].co
        p.co.xyz=v.x,v.y,v.z+.010


def recut(panel,aft,lining,target_rows):
    m=panel.data
    assert len(m.vertices)==690 and m.users==1
    for j in range(15):
        row=[v.co.copy() for v in m.vertices[j*23:j*23+23]]
        curve=[(p.x,p.z)for p in row]
        start=row[-1 if aft else 0]
        change=interp(CAMBER,abs(start.y))
        if lining and not aft:
            # Recess the end of the return behind the rolled corner.
            change+=.037*clamp((.434-abs(start.y))/.092)
        if lining and abs(start.y)>.72:
            change*=.69 if aft else .965
        for i in range(23):
            v=row[i]
            # The old crown and return seats survive near the number.
            span=.302 if aft else (.19 if abs(v.y)<.6 else .254)
            if lining and not aft:span=.185
            w=clamp(1.-abs(v.x-start.x)/span)
            if not w:continue
            dx=w*change
            dz=interp(curve,v.x+dx)-v.z
            if aft and dx>0.:
                # Continue into the very same cross-section as the plate.
                other=target_rows[j]
                dz=interp(curve+other,v.x+dx)-v.z
            for ledge in (0,345):
                p=m.vertices[ledge+j*23+i].co
                p.x+=dx
                p.z+=dz
    m.update()
    assert not m.validate()


def apply():
    s=bpy.context.scene
    s.frame_set(337)
    bpy.context.view_layer.update()
    names=[]
    for sd in ['L','R']:
        def piece(k):return get(k+'_'+sd)
        for lining in (False,True):
            suffix='Inset' if lining else ''
            door=piece('MainDoor'+suffix)
            leaf=piece('MainLeaf'+suffix)
            target_rows=[[(v.co.x,v.co.z)for v in door.data.vertices[j*23:j*23+23]]for j in range(15)]
            recut(leaf,True,lining,target_rows)
            recut(door,False,lining,target_rows)
            names.extend((leaf.name,door.name))
            if lining:
                for skin,base in [(door,'MainDoor'),(leaf,'MainLeaf')]:
                    edge=piece(base+'Edge')
                    renew_edge(skin,edge)
                    names.append(edge.name)
    s.frame_set(1)
    return dict(changed=names,source=['f06408','0270','f20533'])
