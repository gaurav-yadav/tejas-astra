"""V3 · Central highlight and dark fork between the twin wheels.

The visible references are the AW taxi front f06408 and profile f01134,
with Gear-17/AW04_015 for a second front impression. The division of parts
behind the wheels is an art choice. Retain the two prongs and their owner.
"""
import bpy
from mathutils import Vector as V
from nose_leg import Relief, finish, slab
from sleeve import reshape


def prongs(scene,root,materials):
    for side,sg in [('L',1),('R',-1)]:
        name='SM_TJ_Fork_'+side
        ob=scene.objects[name]
        assert ob.parent.name=='CTRL_TJ_FrontCarrier'
        assert ob.data.materials[0].name=='M_TJ_V01_PolishedBands'
        ob.data.materials[0]=materials[0]
        # Two narrow cast returns meet the old axle and the lower head.
        part=Relief()
        rings=[(2.722,.0075,.469,.015),(2.717,.0075,.488,.016),
               (2.706,.008,.501,.017),(2.704,.012,.52,.023),(2.703,.012,.558,.023),
               (2.70,.012,.602,.022),(2.696,.013,.629,.026),
               (2.691,.014,.647,.026),(2.689,.014,.659,.021)]
        part.sweep([(x,sg*y,z)for x,y,z,r in rings],[r for x,y,z,r in rings],
                   [0,0,0,0,0,0,1,0],16,flat=.421)
        reshape(ob,root,part,[materials[2]])
        edge=scene.objects['SM_TJ_ForkEdge_'+side]
        assert edge.parent==ob.parent and edge.data.users==1
        to_local=edge.matrix_world.inverted()@root.matrix_world
        edge.data.bevel_depth=.0045
        for p,co in zip(edge.data.splines[0].points,
                        [(2.711,sg*.018,.508),(2.695,sg*.022,.645)],strict=True):
            p.co.xyz=to_local@V(co)


def lower():
    part=Relief()
    # Central glint and broadened dark head, bracketed by shadow lines.
    rings=[(.627,.025,1),(.636,.031,0),(.644,.040,0),(.664,.041,0),
           (.671,.037,3),(.677,.036,2),(.680,.036,2),(.748,.036,1),
           (.751,.036,0),(.754,.038,0),(.757,.038,0)]
    part.sweep([(2.694-(z-.639)*.241,0,z)for z,_,_ in rings],
               [r for _,r,_ in rings],[k for _,_,k in rings[:-1]],28)
    # Spanning elbow with two ends which meet the original side stays.
    for sg in (1,-1):
        part.boss(2.69,.663,sg,[(.024,.014),(.046,.015),(.068,.011),
                                 (.077,.012),(.082,.017),(.090,.016),
                                 (.094,.012),(.096,.007)], [0,0,0,0,1,2,0],12)
    # Small forward glint and a dark tongue in the tyre gap.
    slab(part,(2.705,0,.653),(2.80,0,.625),.014,.014,0,.004,end=.74)
    slab(part,(2.785,0,.63),(2.864,0,.603),.015,.015,4,.003,end=.89)
    for sg in (1,-1):
        part.boss(2.856,.605,sg,[(.010,.013),(.018,.012),(.020,.009),(.021,.005)],[4,2,1],10)
    part.sweep([(2.72,0,.653),(2.733,0,.653),(2.737,0,.653)],
               [.010,.010,.006],[0,2],8)
    # Narrow dark return with a bright end on the left of the camera image.
    slab(part,(2.673,-.021,.677),(2.676,-.093,.677),.008,.008,0,.002)
    part.boss(2.676,.677,-1,[(.089,.011),(.097,.011),(.105,.009)],[1,0],8)
    return part


def apply():
    s=bpy.context.scene
    root=s.objects['TJ • Root']
    front=s.objects['CTRL_TJ_FrontCarrier']
    assert s.frame_current==1
    name='SM_TJ_V3_NoseStroke'
    assert name not in s.objects
    paints=[finish('YokeCast',(.090,.108,.116),.45,.42),
            finish('YokeGroove',(.027,.031,.035),.21,.50),
            finish('BrightStroke',(.554,.604,.632),.88,.219),
            finish('OilEdge',(.151,.159,.164),.61,.321),
            finish('WornSatin',(.41,.323,.227),.55,.36)]
    prongs(s,root,paints)
    n=lower().attach(name,front,root,s.objects['SM_TJ_Fork_L'].users_collection[0],paints)
    return dict(source=['f06408','f01134','AW04_015'],added=name,triangles=n,
                altered=['Fork_L','Fork_R','ForkEdge_L','ForkEdge_R'],
                note='The bright span and central shadow are supported. Fork sections, depth and colours estimated.')
