"""Reshape the existing soft shroud in place. All positions are artwork
coordinates. Preserve seven depth rings, lip width and height, low corners and key clearance.
The photographs support a flatter top, not a particular internal fitting.
"""
import sys,bpy,bmesh
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree as Tree
PARENT='9e5c3157dd160d885ad82297eb703c7e9d7451957bb4c58b73f21d54635d5fc6'
SCOPE=('Broaden the top of the soft shroud below the glass, with low shoulders and returned corners. '
       'Reveal a small arc behind the lip. Preserve all instruments, displays, camera positions and moving parts.')
s=bpy.context.scene
def measure(m,xf):
    bm=bmesh.new();bm.from_mesh(m)
    assert all(e.is_manifold for e in bm.edges)
    vol=bm.calc_volume(signed=True)
    area=min(f.calc_area()for f in bm.faces)
    bm.free()
    pts=[xf@p.co for p in m.vertices]
    m.calc_loop_triangles()
    faces=[tuple(t.vertices)for t in m.loop_triangles]
    tree=Tree.FromPolygons(pts,faces,all_triangles=True)
    collisions=[(i,j)for i,j in tree.overlap(tree) if i<j and not(set(faces[i])&set(faces[j]))]
    if collisions:print("Separated vertex sets with overlapping triangles",[(i,j,faces[i],faces[j])for i,j in collisions[:10]])
    return dict(extent=[[min(a),max(a)] for a in zip(*pts)],volume=vol,min_area=area,
                maximum_span=abs(pts[48].y)*2,near_cap=abs(pts[61].y)*2,vertices=len(pts),
                faces=len(m.polygons),closed=True,nonadjacent_triangles=len(collisions))
def apply():
    assert s['Mac study']=='mac-visual-r44' and s.frame_current==1 and bpy.app.background
    o=s.objects['SM_TJ_In_Lip']
    m=o.data
    assert len(m.vertices)==294 and len(m.uv_layers)==0 and not len(o.modifiers)and m.users==1
    xf=s.objects['TJ • Root'].matrix_world.inverted()@o.matrix_world
    inv=xf.inverted()
    before=measure(m,xf)
    # Profile of the full outer loop, from the flat on each side to the crown.
    # The two variants keep the same rolled edge at the front of the lip.
    option=sys.argv[-1]
    xs,zs={
        'a':([.043,.036,.033,.030,.027,.0219,.0207,.0202,.0184,.0158,.0104,0.],
             [.0163,.0163,.0166,.0179,.0218,.0319,.0415,.0496,.0537,.0558,.0565,.0566]),
        'b':([.043,.036,.033,.030,.027,.020,.0187,.0183,.0167,.0141,.0098,0.],
             [.0163,.0163,.0168,.0183,.0223,.0336,.0421,.0511,.0541,.0559,.0565,.0566]),
    }['b' if option=='b' else 'a']
    # Use the depth and falloff of the original rolled rim.
    z0=2.59589-.0566*.918
    curve=[None]+[V(pair) for pair in zip(xs,zs)]
    offsets=[.003,0.,0.,.0008,.003,.0055,.008]
    # The narrow crest also needs a finite-width inner profile. Interpolate
    # to a hand-shaped inset. Direct normal offsets fold at the top corners.
    inset=[(.043,.0083),(.035,.0083),(.029,.0088),(.025,.0114),
           (.020,.0174),(.014,.0295),(.0131,.0399),(.0123,.0453),
           (.0114,.0473),(.0098,.0483),(.0064,.0486),(.0,.0486)]
    if option=='b':inset=[(u*(.84 if j>=5 else .96 if j>=3 else 1.),z)for j,(u,z)in enumerate(inset)]
    full=[xf@p.co for p in m.vertices]
    for ring,off in enumerate(offsets):
        for j in range(1,13):
            index=ring*42+9+j
            point=curve[j]
            new=point.lerp(V(inset[j-1]),off/.008)
            assert new.x>=-.00001
            for idx,side in [(index,-1),(ring*42+42-(j+9),1)]:
                p=full[idx]
                q=V((p.x,new.x*side*.920,z0+new.y*.918))
                if j==12:q=p.copy()
                m.vertices[idx].co=inv@q
    # At the two ends of the innermost ring the original offset exceeded
    # the corner radius and doubled back. Give the return a clean radius.
    arc=[(.06090,2.53938),(.06220,2.53973),(.06314,2.54042),(.06346,2.54155),
         (.06346,2.54951),(.06324,2.55038),(.06263,2.55104),(.06181,2.55143)]
    for j,(y,z)in enumerate(arc,2):
        for idx,side in [(252+j,-1),(294-j,1)]:
            m.vertices[idx].co=inv@V((full[idx].x,y*side,z))
    m.update()
    after=measure(m,xf)
    assert after['nonadjacent_triangles']==0,after
    assert after['min_area']>1.e-9 and before['volume']*after['volume']>0
    assert max(abs(a-b)for u,v in zip(before['extent'],after['extent'])for a,b in zip(u,v))<.000003
    crest={}
    if option in ('c','d','e','f'):
        ob=s.objects['SM_TJ_In_Crest']
        assert len(ob.data.vertices)==160 and ob.data.users==1 and len(ob.data.uv_layers)==0
        tr=s.objects['TJ • Root'].matrix_world.inverted()@ob.matrix_world
        inv=tr.inverted()
        shift,lift={'c':(.0045,.0033),'d':(.006,.00485),'e':(.004,.00148),'f':(.005,.00412)}[option]
        # Keep the dark baseline fixed and the front of the first rounded section
        # seated. Move the three connected circular sections together.
        for i,p in enumerate(ob.data.vertices[:144]):
            v=tr@p.co
            # The lowest part of F starts underneath the soft return, avoiding
            # a little exposed half-disc across the flat top seen in C and D.
            v.z+=.00110 if option=='f' and v.x<3.362 else lift
            v.x+=shift
            p.co=inv@v
        ob.data.update()
        # Flatten the ends of the two rearmost lip loops slightly in depth.
        # The rounded crest then shows immediately behind the broad flat.
        for idx,p in enumerate(m.vertices[:84]):
            v=xf@p.co
            v.x-=.0045 if option=='c' else .0070
            p.co=xf.inverted()@v
        m.update()
        crest=dict(move=shift,lift=lift,inset_lift=.0011 if option=='f' else lift,recess=.0045 if option=='c'else .0070)
        after=measure(m,xf)
        assert after['nonadjacent_triangles']==0
    return dict(option=option,crest=crest,profile=list(zip(xs,zs)),offsets=offsets,before=before,after=after,
              change='A single existing soft outer surface in the static cockpit. All dimensions are visual estimates.')
def validate(a,b):
    delta={}
    for k,old in a.items():
        if not isinstance(old,dict):
            assert b[k]==old,k
            continue
        assert old.keys()==b[k].keys()
        diff=sorted(n for n,v in old.items()if v!=b[k][n])
        approved=['SM_TJ_In_Crest','SM_TJ_In_Lip']if sys.argv[-1] in ('c','d','e','f')else ['SM_TJ_In_Lip']
        assert diff==(approved if k=='shapes'else []),(k,diff)
        delta[k]=dict(new=[],removed=[],changed=diff)
    return delta
