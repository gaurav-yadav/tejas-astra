"""V3. Register the two visible lamp stacks against the fork and tyre.

Compare f06408 head-on with f01134 broadside and f01502 unloaded. There is
no measured extension here. Bias their fixed location between the different
screen projections without moving an axle, control, pivot or lamp action.
"""
from mathutils import Vector as V
import bpy

def apply():
    s=bpy.context.scene
    assert s.frame_current==1
    inv=s.objects['TJ • Root'].matrix_world.inverted()
    groups=[]
    for side,sg in [('L',1),('R',-1)]:
        for k in ['LightFrame','LightMask','LightFace','LightGlass','V1_LampCover','V1_LampTabs']:
            ob=s.objects['SM_TJ_'+k+'_'+side]
            assert ob.parent.name=='CTRL_TJ_Light_'+side and ob.data.users==1
            T=inv@ob.matrix_world;back=T.inverted()
            for v in ob.data.vertices:
                x,y,z=T@v.co
                if k=='V1_LampTabs':
                    # Keep both backing tabs on the exposed portion of the post.
                    dz=-.012 if z<.98 else -.024
                    if x<2.66:
                        p=(x-dz*.16599,y,z+dz)
                    else:
                        # Follow the sloping rear of the case at both tab heights.
                        u=(z+dz-.812)/.211
                        p=(2.698-.010*u,sg*(.143+(abs(y)-.094)*.895),z+dz)
                else:
                    a=.143+(abs(y)-.094)*.895
                    if k=='LightMask'and abs(y)<.003:a=abs(y)
                    backset=.019-(.010 if z<.94 else 0) if k=="LightFrame" and x<2.70 else 0.
                    p=(x+.024-backset,sg*a,.915+(z-.994)*1.074)
                v.co=back@V(p)
            ob.data.update()
            groups.append(ob.name)
    return dict(moved=groups,refs=['f01134','f01502','f06408'],
                note='Symmetric visual fit to the projected outer width and a smaller gap below the housings. Static compromise across the taxi and airborne examples.')
