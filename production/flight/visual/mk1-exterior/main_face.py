"""V4 • Model the seven dark accents on the rotating outer main disc.

The tonal pattern is visible on the near wheel in 0293, 0294 and 0295.
Compare the earlier V01 painted spots from the LA-5018 study. Shallow
recesses are for appearance only. Widths, profile, depth and right side
are estimates. No tyre edit or change to wheel motion.
"""
import bpy
from math import sin,cos,tau,hypot
from mathutils import Vector
from nose_leg import Relief, turned
from weather import grain


def paint(name,colour,metal,rough,level=.16,scale=82):
    mat=bpy.data.materials.new("M_TJ_V4_"+name)
    mat.use_nodes=True
    mat.diffuse_color=(*colour,1.)
    mat.metallic=metal
    mat.roughness=rough
    bs=mat.node_tree.nodes["Principled BSDF"]
    for key,prop in (("Base Color","diffuse_color"),("Roughness","roughness"),("Metallic","metallic")):
        bs.inputs[key].default_value=getattr(mat,prop)
    if level:grain(mat,level,.088,scale,.000145)
    return mat


def pockets(part, x,z,sg):
    """Continuous annulus. A loop of short rolled sides and an inset dark face
    surround each depression. The back stays inside the old disc."""
    n,arc,side=7,10,5
    step=tau/n
    # Keep a different wheel phase on the two sides.
    phase=-tau/4 + (.04 if sg>0 else -.17)
    small,large=.069,.160
    rcentre=.1245
    idx={}
    def at(u,v,y):
        key=tuple(round(c,7) for c in (u,v,y))
        if key not in idx:
            idx[key]=len(part.points)
            part.points.append(Vector((x+u,sg*y,z+sg*v)))
        return idx[key]
    def vertex(r,a,y):
        return at(r*cos(a),r*sin(a),y)
    def bridge(old,new,slot,smooth):
        for j in range(len(old)):
            k=(j+1)%len(old)
            part.faces.append(((old[j],new[j],new[k],old[k]),slot,smooth))
    for h in range(n):
        mid=phase+h*step
        a,b=mid-.5*step,mid+.5*step
        # Traversal runs along the outer edge, down to the inner edge and back.
        arc_pts=[(large,a+step*i/arc)for i in range(arc)]
        cut_pts=[(large+(small-large)*i/side,b)for i in range(side)]
        back=[(small,b-step*i/arc)for i in range(arc)]
        finish=[(small+(large-small)*i/side,a)for i in range(side)]
        boundary=arc_pts+cut_pts+back+finish
        old=[vertex(r,t,1.497) for r,t in boundary]
        u0,v0=rcentre*cos(mid),rcentre*sin(mid)
        # Angularly distributed inset vertices follow their sector perimeter.
        directions=[]
        for r,t in boundary:
            du,dv=r*cos(t)-u0,r*sin(t)-v0
            dist=hypot(du,dv)
            directions.append((du/dist,dv/dist))
        for r,y,slot,smooth in [(.0252,1.497,0,False),(.0235,1.4966,1,True),
                                (.0219,1.4951,2,True),(.0206,1.488,2,True),
                                (.0198,1.487,3,False)]:
            new=[at(u0+r*du,v0+r*dv,y) for du,dv in directions]
            bridge(old,new,slot,smooth)
            old=new
        part.faces.append((tuple(reversed(old)),3,False))
    def loop(r,y):
        return [vertex(r,phase-.5*step+i*step/arc,y)for i in range(n*arc)]
    # Close outer and inner edges and the hidden back of the annulus.
    a=loop(large,1.497)
    b=loop(large,1.476)
    c=loop(small,1.476)
    d=loop(small,1.497)
    bridge(b,a,0,True)
    bridge(c,b,2,False)
    bridge(d,c,0,True)


def wheel(x,z,sg):
    part=Relief()
    pockets(part,x,z,sg)
    turned(part,x,z,sg,[
        (1.472,.182,2),(1.479,.182,5),(1.493,.177,5),
        (1.496,.174,1),(1.497,.170,2),(1.495,.169,2),
        (1.495,.1675,5),(1.498,.165,5),(1.502,.161,1),
        (1.502,.158,0),(1.501,.156,0),(1.498,.155,2),
        (1.491,.153,0),(1.474,.153,0)],steps=80)
    turned(part,x,z,sg,[
        (1.491,.081,2),(1.498,.081,2),(1.500,.079,0),
        (1.501,.074,0),(1.500,.071,2),(1.504,.068,0),
        (1.506,.063,0),(1.506,.055,2),(1.504,.051,2),
        (1.502,.042,0),(1.491,.042,0)],steps=48)
    # A pale flush disc against the darker centre. Retain the older boss below.
    part.boss(x,z,sg,[(1.498,.040),(1.507,.043),(1.511,.043),
                      (1.513,.041),(1.514,.037),(1.5141,.030)],
              [0,2,5,4,4],32)
    return part


def apply():
    sc=bpy.context.scene
    assert sc.frame_current==1
    root=sc.objects['TJ • Root']
    paints=[paint('MainCast',(.203,.219,.218),.21,.481,.176),
            paint('MainLip',(.337,.328,.295),.45,.396,.198),
            paint('MainEdging',(.094,.108,.102),.29,.46,.195),
            paint('MainShadow',(.029,.031,.031),.11,.62,.153),
            paint('MainPlug',(.374,.385,.353),.25,.459,.13),
            paint('MainLand',(.259,.263,.240),.41,.433,.187)]
    changed=[]
    added={}
    for side,sg in (('L',1),('R',-1)):
        ctrl=sc.objects['CTRL_TJ_MainWheel_'+side]
        t=(root.matrix_world.inverted()@ctrl.matrix_world).translation
        assert (t-Vector((-1.54,sg*1.353,.613594))).length<.001
        main=sc.objects['SM_TJ_Main_'+side+'Hub']
        for label,thickness,slot in [('MainRim',.0078,5),('MainInset',.0037,0),('MainBoss',.007,0)]:
            ob=sc.objects['SM_TJ_'+label+'_'+side]
            assert ob.parent==ctrl and ob.data.users==1
            ob.data.bevel_depth=thickness
            ob.material_slots[0].material=paints[slot]
            changed.append(ob.name)
        name='SM_TJ_V4_MainFace_'+side
        assert name not in sc.objects
        added[name]=wheel(t.x,t.z,sg).attach(name,ctrl,root,main.users_collection[0],paints)
    return dict(added=added,changed=changed,references=['0293','0294','0295'],
                note='Seven tonal spots become shallow relief. Their depth and mirrored right side are provisional.')
