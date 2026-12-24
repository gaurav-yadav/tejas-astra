"""V19 • Register the existing optional tank art in several views.

Only the paired display components move. Coordinates are fitted to this
game asset using the full rear view, underside pass and broadside views.
The small sloping return behind the wall is a modelling interpretation.
"""
import bpy
from mathutils import Vector
from tank_wall import pair

# Offsets relative to the existing meshes. Keep the same left and right
# hulls, painted disc, round end section and width.
OFFSET=-.216
SIDE=1.726
CENTRE=1.182
# At the rear, bring the rising edge under the fixed cover then back
# into the wing just ahead of its nose. Control points are root-space.
SLOPE={
    10:(-3.015,1.710),11:(-3.045,1.737),12:(-3.062,1.804),
    13:(-2.628,1.859),14:(-2.441,1.885),15:(-2.383,1.892),
    16:(-2.266,1.913),17:(-2.074,1.964),18:(-1.968,2.062),
}


def rear_wall(mesh):
    assert len(mesh.vertices)==1120 and len(mesh.uv_layers)==2
    v=mesh.vertices
    for j,(rear,z) in SLOPE.items():
        row=v[j*30:(j+1)*30]
        assert len(row)==30
        x0=min(p.co.x for p in row)
        dx=rear-(x0+OFFSET)
        dz=z-(row[0].co.z+CENTRE)
        for p in row:
            # Restrict the shift to the aft third of the flat wall.
            # The front edge and both small raised details are held.
            a=max(0.,min(1.,(-1.101-p.co.x)/(-1.101-x0)))
            a=a*a*(3.-2.*a)
            p.co.x+=dx*a
            p.co.z+=dz*a
    v[571].co=sum((v[540+i].co for i in range(30)),Vector())/30
    mesh.update()
    assert not mesh.validate()


def apply():
    col=bpy.data.collections['10  |  Tank pair']
    stems=('TankShell','TankGraphic','TankBlend')
    meshes={name:pair(name) for name in stems}
    assert len(col.objects)==6
    rear_wall(meshes['TankBlend'])
    for name in stems:
        for side,sign in [('L',1),('R',-1)]:
            ob=col.objects['SM_TJ_'+name+'_'+side]
            assert ob.animation_data is None
            ob.location=(OFFSET,SIDE*sign,CENTRE)
    return dict(x=OFFSET,y=SIDE,z=CENTRE,unchanged_meshes=['TankShell','TankGraphic'],
                return_points=SLOPE)
