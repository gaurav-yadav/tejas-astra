"""V56. Adjust the small forward steps in the moving plates and fixed skin together.

Closed references 0102 and 0296 from port, 0841 on the other side. The
coordinates below are art corrections in the existing Blender mesh. The
opening angle and kinematics remain the V55 illustration.
"""
import bpy
from mathutils import Vector
from cutline import get

# Changes to each tab's two long edges, in panel coordinates. The centre
# bridge widens and both ends reach further forward. Leave the outer
# corners, all eight apertures, the UVs and the keyframes alone.
LOW=(-.0345,-.0305,.0345)
HIGH=(.0225,.021,.0575)


def step(point,side,ds,forward):
    # Use the moving surface as a common local reference for both meshes.
    # Refit the bow across the join while keeping each existing lip depth.
    p=point.copy()
    x=side*p.x
    p.x+=side*ds
    p.y-=forward
    p.z+=-.94*ds*(2*x+ds)-.027*ds+.078*forward
    return p


def shift_tab(v,sg,which,profile):
    lo,hi,length=profile
    def slide(i,dist,stretch):
        v[i].co=step(v[i].co,sg,dist,stretch)

    base=408+12*which
    # Main surface and its inside row must meet the new tab backs.
    xs=((-0.1612,-0.1475,-0.1158,-0.0323) if not which
        else (0.0385,0.0971,0.1582,0.1654))
    start=51+4*which
    shifts=(lo,lo,lo*.727+hi*.273,hi) if not which else (lo,(lo+hi)/2,hi,hi)
    for j,d in enumerate(shifts):
        k=start+j
        assert abs(v[k].co.x*sg-xs[j])<.0001
        for i in (k,k+60):
            slide(i,d,0.)

    # Folded corners. Retain the chamfer over the last segment.
    for j,dist in enumerate(shifts[:3] if which else shifts[1:]):
        width=(j-1)*.00126
        for i in range(4):
            slide(base+j*4+i,dist+width*(1.84 if i%2 else 1.),length+.00168 if i%2 else .00055)
        for i in range(2):
            slide(672+which*6+2*j+i,dist+width,length)


def cut(v,sg,to_panel):
    to_body=to_panel.inverted()
    def slide(i,d,x):
        v[i].co=to_body@step(to_panel@v[i].co,sg,d,x)
    # Rim, roll, painted side and bottom of each step. The wider bridge
    # between them survives on the fixed shell. No extra floating covers.
    off=80 if sg==1 else 0
    left=1392+(11 if sg==1 else 0)
    ends=[left+3,left+2,left+1,left,1831+off,1832+off,1833+off,1834+off]
    for which,(lo,hi,length) in enumerate((LOW,HIGH)):
        for j,(d,x) in enumerate(((lo,0.),(lo,length),(hi,length),(hi,0.))):
            a=which*4+j
            for i in [ends[a],1847+off+a,1867+off+a,1887+off+a]:
                # Avoid drawing the deeper pocket through the adjacent
                # floor. Keep the roll and inside wall together.
                f=.79 if i>=1887+off else 1.
                slide(i,(d+(.00083 if j<2 else -.00083))*f,x)
    # Let the underside of the return turn away behind the thin lip.
    # A shelf following the old contour clips the lower fold on the
    # way up. The relief is hidden in the closed shot.
    for index,reveal in ((1867,-.0074),(1868,-.0085),(1887,-.017),
                         (1888,-.019),(1873,.0035),(1874,.0035),
                         (1893,.009),(1894,.009)):
        p=v[index+off]
        t=to_panel@p.co
        t.x+=sg*reveal
        p.co=to_body@t
    # Redistribute the neighbouring surface ring into the long panel
    # ahead of the new corners. Existing texture coordinates follow it.
    for j,d in enumerate((.059,.067,.068,.068,.068,.060)):
        i=1367-j if sg==1 else 1351+j
        assert abs(v[i].co.x+4.11)<.00001
        slide(i,0.,d)


def reproject(mesh,before):
    # The line of heads crosses several faces. Re-evaluate the original
    # V10 projection at the edited corners to avoid stretching these marks.
    import aft_paint as art
    quarters=mesh.uv_layers['UV_V10Quarter']
    def project(p):
        offset=art.OFFSET+(0 if p.y>0 else art.HEIGHT)
        return Vector(((-p.x-art.START)/art.SPAN,
                       1-(offset+.6*abs(p.y)-.8*(p.z-2.02))/(2*art.HEIGHT)))
    updated=[]
    for face in mesh.polygons:
        if face.material_index:continue
        for i in face.loop_indices:
            j=mesh.loops[i].vertex_index
            v=mesh.vertices[j].co
            if (v-before[j]).length<1.e-7:continue
            uv=quarters.data[i]
            assert (uv.uv-project(before[j])).length<1.e-5
            uv.uv=project(v)
            updated.append(i)
    assert updated
    return len(updated)


def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    body=get('Body')
    mesh=body.data
    assert mesh.users==1 and len(mesh.uv_layers)==7
    before={i:v.co.copy()for i,v in enumerate(mesh.vertices)}
    result={}
    for side,sg in [('L',-1),('R',1)]:
        ob=get('AirBrake_'+side)
        g=ob.data
        assert len(g.vertices)==684 and len(g.uv_layers)==4 and g.users==1
        to_panel=ob.matrix_world.inverted()@body.matrix_world
        assert (to_panel@Vector((-4.1601491,-sg*.5910233,2.3847668))).length<.0001
        old=[v.co.copy()for v in g.vertices]
        for j,profile in enumerate((LOW,HIGH)):
            shift_tab(g.vertices,sg,j,profile)
        for i in (*range(50,60),*range(110,120)):
            g.vertices[i].co.y-=.00153
        cut(mesh.vertices,sg,to_panel)
        g.update()
        assert not g.validate()
        moved=[v.index for v in g.vertices if (old[v.index]-v.co).length>1.e-7]
        assert all(50<=i<=59 or 110<=i<=119 or 408<=i<=431 or i>=672 for i in moved)
        result[side]=dict(moved=len(moved),tips=[
                round(g.vertices[i].co.y-g.vertices[i+1].co.y,6) for i in (408,420)])
    mesh.update()
    assert not mesh.validate()
    result['loops']=reproject(mesh,before)
    from aft_ridge import change
    result['map']=change('V10 • Brake surround','V10-quarters.png','V56-tabs.png',body)
    result['body']=sum((before[v.index]-v.co).length>1.e-7 for v in mesh.vertices)
    result['limits']='Projected outlines only. Travel, clearance and exact sizes on the real aircraft unknown.'
    return result
