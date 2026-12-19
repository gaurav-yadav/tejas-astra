"""Two independent curved leaves with eight true openings apiece.
Carry the existing paint coordinates and boundary normals onto each face.
"""
from mathutils import Matrix, Vector as V
from math import radians,cos,sin,pi
import bpy,bmesh
from skin_patch import Patch,cut,perimeter,LAYERS
from parts import finish

# Positive local X tips each side outward. This is a static inspection aid.
ANGLE=50.
AX=(-5.008,-4.854,-4.718,-4.582,-4.48,-4.270)
TRANS=(.102,.85,1.,1.32,2.16,2.51,3.37,3.84,4.,4.887)
GAPS={0:.471,3:1.917,5:2.835,8:4.394}
NOSE_T={4:2.152,5:2.825,7:3.933}
TABS=[(2,4,-4.145),(5,7,-4.174)]
ORIGIN_SHIFT=.092
THICK=.016
def space(patch):
    a=patch.local(-4.252,.08)
    b=patch.local(-4.252,4.92)
    x=(a-b).normalized()*patch.sg
    y=V((-1,0,0))
    z=x.cross(y).normalized()
    T=Matrix((x,y,z)).transposed().to_4x4()
    T.translation=patch.local(-4.252,2.47,-.002)+V((ORIGIN_SHIFT,0,0))
    return T
def rounded(cx,ct,w,h):
    # Twelve points follow four short rounded corners. Width is longitudinal.
    for i,(sx,sy) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)]):
        for j in (0,1,2):
            a=pi+i*pi/2+j*pi/4
            yield (cx+sx*(w-.0106)+.0106*cos(a), ct+sy*(h-.114)+.114*sin(a))
class Leaf:
    def __init__(self,p,transform):
        self.p=p;self.inv=transform.inverted();self.vert=[];self.lookup={};self.coord=[];self.quads=[];self.slot=[]
    def add(self,x,t,d):
        k=(round(x,7),round(t,7),round(d,7))
        if k not in self.lookup:
            self.lookup[k]=len(self.vert)
            self.vert.append(self.inv@self.p.local(x,t,d))
            self.coord.append((x,t,d))
        return self.lookup[k]
    def face(self,corners,slot):
        assert len(set(corners))==4
        self.quads.append(corners);self.slot.append(slot)
    def band(self,a,b,slot):
        for i in range(len(a)):self.face([a[i-1],a[i],b[i],b[i-1]],slot)
    def shape(self):
        nx=len(AX);ny=len(TRANS)
        sides=[{(i,j):self.add(x,NOSE_T.get(j,t) if i==nx-1 else t,d)for i,x in enumerate(AX)for j,t in enumerate(TRANS)}for d in (0.,THICK)]
        for i in range(nx-1):
            for j in range(ny-1):
                edge=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                section=[[grid[k]for k in edge]for grid in sides]
                if i not in (1,2) or j not in GAPS:
                    for r in (0,1):self.face(section[r],r)
                    continue
                cx=(AX[i]+AX[i+1])*.5
                t=GAPS[j]
                holes=[]
                for d,b in [(0.,.00155),(.0017,0.),(THICK,0.)]:
                    holes.append([self.add(x,u,d)for x,u in rounded(cx,t,.0246+b,.18+10*b)])
                for r in (0,1):
                    outer=section[r];inner=holes[2*r]
                    for q in range(4):
                        self.face([outer[q],inner[q*3],inner[q*3+1],inner[q*3+2]],r)
                        self.face([outer[q],outer[(q+1)%4],inner[(q*3+3)%12],inner[q*3+2]],r)
                self.band(holes[0],holes[1],2);self.band(holes[1],holes[2],3)
        # Keep each step on the moving surface. Wrap the inside and
        # outside of both returns in the same closed quad mesh.
        grid_edge=perimeter(nx,ny)
        edge=[]
        for a in grid_edge:
            i,j=a
            if i==nx-1:
                tab=next((t for t in TABS if t[0]<=j<=t[1]),None)
                if tab:
                    lo,hi,x=tab
                    if j==lo:edge.extend([a,(nx,j)])
                    edge.append((nx+1,j))
                    if j==hi:edge.extend([(nx,j),a])
                    for r,grid in enumerate(sides):
                        t=NOSE_T.get(j,TRANS[j])
                        grid[nx,j]=self.add(AX[-1]+.00485,t,THICK*r)
                        grid[nx+1,j]=self.add(x,t,THICK*r)
                        if j>lo:
                            # A fine line across the base of the tab survives
                            # closing. The tip material catches a duller glint.
                            self.face([grid[i,j-1],grid[nx,j-1],grid[nx,j],grid[i,j]],1 if r else 3)
                            self.face([grid[nx,j-1],grid[nx+1,j-1],grid[nx+1,j],grid[nx,j]],1 if r else 4)
                    continue
            edge.append(a)
        outer,inner=[[grid[k] for k in edge]for grid in sides]
        self.band(outer,inner,2)
    def finish(self,group,axis,mats):
        self.shape()
        name='SM_TJ_AirBrake_'+self.p.side
        m=bpy.data.meshes.new('Aft brake · '+self.p.side)
        m.from_pydata(self.vert,[],self.quads)
        for material in mats:m.materials.append(material)
        for f,slot in zip(m.polygons,self.slot):
            f.material_index=slot;f.use_smooth=slot in (0,1,4)
        bm=bmesh.new();bm.from_mesh(m)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        assert len(bm.verts)-len(bm.edges)+len(bm.faces)==2-2*8
        for e in bm.edges:e.smooth=e.link_faces[0].material_index==e.link_faces[1].material_index
        assert min(f.calc_area()for f in bm.faces)>1e-9
        bm.to_mesh(m);bm.free();m.update()
        for n in LAYERS:m.uv_layers.new(name=n)
        normals=[(0.,0.,0.)]*len(m.loops)
        for f in m.polygons:
            top=sum(self.coord[j][1]for j in f.vertices)/4>=4.
            for li in f.loop_indices:
                x,t,d=self.coord[m.loops[li].vertex_index]
                p,n,maps=self.p.sample(x,t,upper=top)
                if f.material_index in (0,1,4):
                    local=self.inv.to_3x3()@n*(-1 if f.material_index==1 else 1)
                    assert f.normal.dot(local)>.7,(name,f.index,f.normal,local,x,t)
                    normals[li]=local
                for layer,co in zip(m.uv_layers,maps):layer.data[li].uv=co
        m.normals_split_custom_set(normals)
        m.update()
        ob=bpy.data.objects.new(name,m)
        group.objects.link(ob);ob.parent=axis
        ob['Base sheet']='Fuselage'
        ob['Visual review']='Local X from 0 to +'+str(ANGLE)+' degrees. Both sides use the same positive value. No keys or drivers.'
        return ob
def build(scene):
    assert scene.frame_current==1 and bpy.app.background
    root=scene.objects['TJ • Root'];body=scene.objects['SM_TJ_Body']
    rear=bpy.data.collections['05  |  Fin and rear body']
    group=bpy.data.collections.new('05A · Air brakes')
    rear.children.link(group)
    base=body.active_material
    rim=finish('BrakeEdge','606a70',.43,.31)
    under=finish('BrakeInner','555b60',.54,.22)
    wall=finish('BrakeWell','384048',.57,.24)
    dark=finish('BrakeDark','262e34',.67,.14)
    tip=finish('BrakeTab','7e888c',.46,.25)
    import pocket
    pocket.palette();doors=[]
    patches=[Patch(body.data,sign)for sign in (1,-1)]
    response={'pose_degrees':ANGLE,'details':'Visual estimates. Review both sides independently, no timed motion.'}
    for p in patches:
        tr=space(p)
        ob=bpy.data.objects.new('REF_TJ_AirBrakeAxis_'+p.side,None)
        group.objects.link(ob);ob.parent=root
        ob.matrix_basis=tr;ob.empty_display_size=.028;ob.empty_display_type='PLAIN_AXES'
        door=Leaf(p,tr).finish(group,ob,[base,under,rim,wall,tip])
        doors.append(door)
        interior=pocket.add(group,p,ob,door,ORIGIN_SHIFT)
        response[p.side]=dict(interior=interior,axis=[list(row)for row in tr],apertures=8,quads=len(door.data.polygons))
    response['opening']=cut(body,patches,[rim,wall,dark])
    response['finish']=pocket.temper(body,doors)
    bpy.context.view_layer.update()
    return response
