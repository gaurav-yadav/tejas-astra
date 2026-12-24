"""V8. Two smooth underwing skin covers each side, from the tank-free roll.

The contours are model-space art choices. A small overlapping return leaves
room for the existing demonstration poses. Nothing on the outer rail or any
hardpoint is modelled here. See 0521, 0522, f20532 and the Das 2015 view.
"""
from math import cos,sin,tau
import bpy
from mathutils import Vector as V
from painted_edge import finish


# Clockwise looking down the row. A rounded base and a narrower underside.
CONTOUR=((-1.,.043),(-.992,.007),(-.91,0.),(-.45,0.),(0.,0.),(.45,0.),(.91,0.),
         (.992,.007),(1.,.043),(.966,.21),(.898,.50),(.832,.70),(.746,.828),
         (.61,.908),(.425,.964),(.221,.993),(0.,1.),(-.221,.993),(-.425,.964),
         (-.61,.908),(-.746,.828),(-.832,.70),(-.898,.50),(-.966,.21))
PAINT,EDGE,SHADOW,RETURN,FADE=range(5)


def bottom(obj,root,graph):
    target=obj.evaluated_get(graph)
    matrix=root.matrix_world.inverted()@target.matrix_world
    inv=matrix.inverted()
    up=inv.to_3x3()@V((0.,0.,1.))
    def at(x,y):
        ok,p,n,index=target.ray_cast(inv@V((x,y,1.)),up)
        if not ok or n.dot(up)>-.47:raise ValueError((obj.name,x,y,index,n[:]))
        return (matrix@p).z
    return at


class Shell:
    def __init__(self,y,width,depth):
        self.y,self.width,self.depth=y,width,depth
        self.rows=[]
        self.paint=[]
    def ring(self,surface,x,width,height,top,slot):
        row=[]
        for u,v in CONTOUR:
            y=self.y+self.width*width*u
            z=surface(x,y)-top-v*(height*self.depth-top)
            row.append((x,y,z))
        self.rows.append(row)
        self.paint.append(slot)
    def attach(self,scene,root,parent,name,materials):
        assert scene.objects.get(name) is None
        xf=parent.matrix_world.inverted()@root.matrix_world
        points=[xf@V(v) for row in self.rows for v in row]
        n=len(CONTOUR)
        faces=[];uv=[];slots=[]
        dist=[0.]
        for j in range(1,len(self.rows)):
            d=max((V(p)-V(q)).length for p,q in zip(self.rows[j-1],self.rows[j]))
            dist.append(dist[-1]+d)
        along=[.012+.97*t/dist[-1] for t in dist]
        for j in range(1,len(self.rows)):
            a=(j-1)*n
            for i in range(n):
                b=(i+1)%n
                faces.append((a+i,a+b,a+n+b,a+n+i))
                slots.append(self.paint[j])
                uv.append([(along[k],.012+.644*r/n) for k,r in
                           ((j-1,i),(j-1,i+1),(j,i+1),(j,i))])
        for j,cx,step in ((0,.24,-1),(len(self.rows)-1,.76,1)):
            indices=range(n)[::step]
            # Explicit fans keep Blender from inventing near-collinear
            # diagonals across the short, almost flat shoulder of an end.
            centre=len(points)
            points.append(sum(points[j*n:j*n+n],V())/n)
            def polar(i):return (cx+.161*cos(tau*i/n),.823+.14*sin(tau*i/n))
            for i in indices:
                b=(i+step)%n
                faces.append((centre,j*n+i,j*n+b))
                slots.append(self.paint[j])
                uv.append([(cx,.823),polar(i),polar(b)])
        mesh=bpy.data.meshes.new(name[6:])
        mesh.from_pydata(points,[],faces)
        for mat in materials:mesh.materials.append(mat)
        layer=mesh.uv_layers.new(name='UV_Base',do_init=False)
        for f,coords,idx in zip(mesh.polygons,uv,slots,strict=True):
            f.material_index=idx
            f.use_smooth=len(f.vertices)==4
            for i,val in zip(f.loop_indices,coords,strict=True):layer.uv[i].vector=val
        mesh.update()
        assert not mesh.validate(),name
        ob=bpy.data.objects.new(name,mesh)
        parent.users_collection[0].objects.link(ob)
        ob.parent=parent
        ob.hide_render=ob.hide_viewport=False
        return sum(len(f)-2 for f in faces)


def cover(scene,root,graph,mats,side,section):
    sign=1 if side=='L' else -1
    inner=section=='Inner'
    if inner:
        y,lead,join,end,width,depth=1.804,-2.177,-3.994,-4.455,.092,.187
    else:
        y,lead,join,end,width,depth=2.807,-2.402,-4.002,-4.443,.084,.163
    y*=sign
    wing=scene.objects['SM_TJ_Wing_'+side]
    moving=scene.objects['SM_TJ_'+section+'Edge_'+side]
    on_wing=bottom(wing,root,graph)
    on_panel=bottom(moving,root,graph)
    key=section+'_'+side
    front=Shell(y,width,depth)
    for t,w,h in ((0.,.073,.018),(.009,.169,.037),(.034,.302,.087),(.105,.485,.197),
            (.209,.619,.334),(.38,.787,.56),(.565,.914,.762),(.725,.986,.908),
            (.829,1.,.974),(.903,.995,.995),(.956,.984,1.),(.987,.975,1.)):
        front.ring(on_wing,lead+(join-lead)*t,w,h,-.003,PAINT)
    for dx,w,d,t,slot in [
        (.006,.974,1.,-.003,PAINT),(.002,.966,.996,-.003,PAINT),
        (0.,.948,.99,-.002,EDGE),(-.0007,.938,.981,.003,EDGE),
        (.001,.928,.972,.007,RETURN),(.006,.919,.966,.009,SHADOW),
        (.083,.892,.949,.010,SHADOW),(.098,.842,.906,.016,SHADOW)]:
        front.ring(on_wing,join+dx,w,d,t,slot)
    # At the join, the rim shades a separate dark inset end. Its face sits
    # below the skin so that a shift in the panel pose can reveal it.
    def recessed(x,y):
        return on_panel(min(x,-4.067),y)
    tip=Shell(y,width,depth)
    for dx,w,d,t,slot in [
        (.028,.745,.856,.035,SHADOW),(.019,.834,.902,.026,RETURN),
        (.008,.865,.933,.021,RETURN),(-.028,.880,.944,.019,FADE),
        (-.051,.886,.945,.017,FADE),(-.069,.886,.943,.014,PAINT),
        (-.080,.884,.941,.002,PAINT),(-.088,.880,.938,-.003,PAINT)]:
        tip.ring(recessed,join+dx,w,d,t,slot)
    for t,w,h in ((.22,.878,.934),(.34,.847,.886),(.525,.770,.776),
                    (.684,.674,.638),(.807,.562,.496),(.9,.429,.352),
                    (.964,.289,.212),(.991,.170,.120),(1.,.051,.039)):
        tip.ring(on_panel,join+(end-join)*t,w,h,-.003,PAINT)
    a=front.attach(scene,root,wing,'SM_TJ_V8_Cover'+key,mats)
    b=tip.attach(scene,root,moving,'SM_TJ_V8_End'+key,mats)
    return dict(leading=lead,rear=end,triangles=a+b,owner=moving.name)


def apply():
    s=bpy.context.scene
    root=s.objects['TJ • Root']
    graph=bpy.context.evaluated_depsgraph_get()
    paints=[
       finish('LowerCover',(.155,.201,.237),.426),
       finish('LowerEdge',(.208,.251,.276),.399),
       finish('InsetShadow',(.026,.037,.044),.561),
       finish('InsetReturn',(.131,.169,.197),.454),
       finish('InsideBand',(.151,.195,.232),.441)]
    return {section+side:cover(s,root,graph,paints,side,section)
            for side in 'LR' for section in ('Inner','Outer')}
