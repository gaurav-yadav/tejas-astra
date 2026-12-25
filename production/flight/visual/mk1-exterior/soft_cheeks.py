"""V62. Soften the light transition on the two broad lower covers.

The two inboard highlights sharpen briefly during the documented roll.
Preserve the four outer edges of each existing rear panel. Retain the
liner, cut, paint coordinates and parked and moving poses.
"""
from wing_satin import replace
import bpy
from math import exp
from cutline import get,clamp


def ease(u):
    u=clamp(u)
    return u*u*(3.-2.*u)


def soften(part):
    m=part.data
    assert m.users==1 and len(m.vertices)==690
    rows,cols=15,23
    # Signed up/down values evaluated on the saved, nonuniform grid.
    before=[v.co.copy()for v in m.vertices[:345]]
    heights=[p.z for p in before]
    def estimate(i,j,k,axis):
        a,b,c=before[i],before[j],before[k]
        u=(b[axis]-a[axis])/(c[axis]-a[axis])
        assert .01<u<.99
        return heights[i]+(heights[k]-heights[i])*u

    active=[]
    for row in range(1,rows-1):
        for col in range(1,cols-1):
            j=cols*row+col
            x,y,z=before[j]
            weight=ease((x+1.976)/.226)*ease((.719-abs(y))/.173)
            if weight<=.001:continue
            active.append((j,weight*ease((22-col)/2.8)))
    for step in range(4):
        next_z=heights[:]
        for j,w in active:
            span=estimate(j-23,j,j+23,1)
            length=estimate(j-1,j,j+1,0)
            next_z[j]+=w*(.654*(span-heights[j])+.165*(length-heights[j]))
        heights=next_z
    delta=[]
    for j,w in active:
        x,y,z=before[j]
        # Broaden the shoulder on its outboard side. Keep the aft end
        # distinct where the light turns in the two views of the roll.
        low=ease((x+1.831)/.165)
        high=ease((-1.248-x)/.192)*ease((22-j%23)/2.12)
        turn=exp(-((abs(y)-.502)/.108)**2)
        dz=heights[j]-z-.0167*low*high*turn
        assert abs(dz)<.029
        for k in (j,j+345):m.vertices[k].co.z+=dz
        delta.append(dz)
    for j,p in enumerate(before):
        if j%cols in (0,cols-1) or j//cols in (0,rows-1):
            assert (p-m.vertices[j].co).length==0.
    m.update()
    assert not m.validate()
    return dict(name=part.name,minimum=min(delta),maximum=max(delta),samples=len(delta))


def apply():
    s=bpy.context.scene
    assert s.frame_current==1 and bpy.app.background
    s.frame_set(337)
    bpy.context.view_layer.update()
    inv=get('Body').parent.matrix_world.inverted()
    parts=[get('MainLeaf_'+side) for side in 'LR']
    for p in parts:assert (inv@p.matrix_world).translation.length<.0001
    patches=[soften(p)for p in parts]
    s.frame_set(1)
    bpy.context.view_layer.update()
    film=replace('TJ • V2 • Lower covers','V60-feet.png','V62-sweep.png',
                 ['MainDoor_L','MainLeaf_L'])
    return dict(patches=patches,film=film,limits='The crown is estimated by reflected light only.')
