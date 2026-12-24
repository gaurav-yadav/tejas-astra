"""Shape the numbered doors and aft covers to the Mk1 fly-under.
This is a painted outer shell. Movable vs stationary boundaries hidden by the
skin in 14:16 are a game-art choice. The wider rear triangle rides with the
old leaf because the wheel visibly passes through that space in the model.
"""
from bisect import bisect_right
from math import sin,cos,radians,exp
from mathutils import Vector as V
import bpy

def get(k):return bpy.context.scene.objects['SM_TJ_'+k]
def lerp(a,b,t):return a+(b-a)*t
def clamp(t):return max(0.,min(1.,t))
def interp(p,t):
    i=max(1,min(len(p)-1,bisect_right(p,(t,1e6))))
    a,b=p[i-1];c,d=p[i]
    return lerp(b,d,(t-a)/(c-a))

def sample(plate,flap):
    # Retain the contributor surfaces on both sides of the old joint.
    rows=[]
    for i in range(15):
        line=[v.co.copy() for ob in (flap,plate) for v in ob.data.vertices[23*i:23*(i+1)]]
        rows.append(([(v.x,abs(v.y)) for v in line],[(v.x,v.z) for v in line]))
    def h(x,y):
        col=[(interp(ys,x),interp(zs,x))for ys,zs in rows]
        return interp(col,abs(y))
    return h

def look(tag,rgb,rough=.55,metal=.07):
    mat=bpy.data.materials.new('M_TJ_V2_'+tag);mat.use_nodes=True
    sh=mat.node_tree.nodes['Principled BSDF'].inputs
    mat.diffuse_color=sh['Base Color'].default_value=(*rgb,1)
    sh['Roughness'].default_value=rough;sh['Metallic'].default_value=metal
    return mat

def skin(name,host,verts,faces,tones,slots):
    name='SM_TJ_V2_'+name
    assert not bpy.data.objects.get(name)
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts,[],faces)
    for m in tones:me.materials.append(m)
    uv=me.uv_layers.new(name='UV_Base')
    for poly,idx in zip(me.polygons,slots,strict=True):
        poly.material_index=idx
        for j in poly.loop_indices:
            x,y,_=verts[me.loops[j].vertex_index]
            uv.data[j].uv=((x+6.6)/13.2,(y+4.1)/8.2)
    me.update()
    obj=bpy.data.objects.new(name,me)
    host.users_collection[0].objects.link(obj)
    obj.parent=host
    return obj

# Read the movement of the transverse break from inboard to outboard.
# Outer tip and hidden corners estimated from 04:27, 04:30 and 14:16.
MEET=((.231,-1.416),(.285,-1.411),(.326,-1.401),(.378,-1.38),
      (.417,-1.36),(.49,-1.353),(.538,-1.355),(.596,-1.375),
      (.678,-1.392),(.760,-1.400),(.805,-1.418),(.824,-1.422),(.861,-1.413))
HEAD=((.238,-.498),(.319,-.491),(.36,-.482),(.406,-.478),(.448,-.414),
      (.501,-.371),(.587,-.367),(.727,-.358),(.782,-.367),(.847,-.431))
# A small crown where the aft skin rises behind the number.
def shell(h,x,y):
    w=clamp((-.99-x)/.22)*clamp((x+1.98)/.18)
    return h(x,abs(y))-.0235*w*exp(-((x+1.47)/.269)**4-((abs(y)-.377)/.098)**4)

def paint(ob,sg):
    uv=ob.data.uv_layers['UV_Covers'].data
    a=radians(27)
    for f in ob.data.polygons:
        if f.material_index:continue
        for i in f.loop_indices:
            x,y,_=ob.data.vertices[ob.data.loops[i].vertex_index].co
            u,v=abs(y)-.601,x+1.156
            u,v=1.131*u+.081*v,1.125*v-.081*u
            x=sg*(.728+u*cos(a)-v*sin(a));y=.947+u*sin(a)+v*cos(a)
            uv[i].uv=((x+1.6)/3.2,(y-.333)/1.6)

def ahead(plate,base,side,sg,h,edge):
    # Small fitted corner on the stationary forward margin.
    v=[];f=[];k=[]
    for dz in (.0002,.0045):
        for j,(x,y) in enumerate(edge):
            for i in range(5):
                xx=lerp(x+.0035,-.3456,i/4)
                v.append((xx,sg*y,h(xx,y)+dz))
                if i and j:
                    m=len(v)-1;a=(m-6,m-1,m,m-5)
                    f.append(a if (sg>0)==(dz<.004) else a[::-1]);k.append(0 if dz<.004 else 1)
    n=len(v)//2
    rim=[0,5,10]+list(range(15,n,5))+list(range(n-4,n))+list(range(n-6,3,-5))+[3,2,1]
    for i,j in zip(rim,rim[1:]+rim[:1]):
        a=(j,i,i+n,j+n)
        f.append(a if sg>0 else a[::-1]);k.append(1)
    obj=skin('ForeFill_'+side,base,v,f,[bpy.data.materials['M_TJ_DoorPaint'],bpy.data.materials['M_TJ_LiningLip']],k)
    # Do not roll the skin normal into the wall of this narrow return.
    me=obj.data
    normal=[V((0,0,0)) for v in me.vertices]
    for p in me.polygons[:56]:
        p.use_smooth=True
        for i in p.vertices:normal[i]+=p.normal
    split=[(0.,0.,0.)]*len(me.loops)
    for p in me.polygons[:56]:
        for i in p.loop_indices:split[i]=normal[me.loops[i].vertex_index].normalized()[:]
    me.normals_split_custom_set(split)
    me.update()
    return obj

def apply():
    s=bpy.context.scene;s.frame_set(337);bpy.context.view_layer.update()
    root=get('Body').parent
    inv=root.matrix_world.inverted()
    web=get('V1_CentreSkin').data.vertices
    center=[(v.co.x,v.co.y) for v in web[:260] if v.index%13==12]
    # Bring the first row into the same tangent as the web at the back.
    # Fixed and moving surfaces still have a real gap. Include the station
    # breaks so there is no straight chord through the painted field.
    knots=(-2.40335,-2.36,-2.322,-2.277,-2.23,-2.18,-2.13,-2.085,-2.04,
           -1.985,-1.93,-1.875,-1.823,-1.772,-1.72,-1.68,-1.632,-1.591,
           -1.547,-1.516,-1.48,-1.458)
    for p in web:
        if p.index%13 in (0,12):
            p.co.z-=.00064*clamp((-1.661-p.co.x)*24)
    get('V1_CentreSkin').data.update()
    hem=[(v.co.x,v.co.z)for v in web[:260] if v.index%13==12]
    out=[]
    for side,sg in [('L',1),('R',-1)]:
        def part(k):return get(k+'_'+side)
        plate,flap=part('MainDoor'),part('MainLeaf')
        h=sample(plate,flap)
        front=[]
        for name in ('MainLeaf','MainDoor'):
            aft=name=='MainLeaf'
            for inner in (False,True):
                ob=part(name+('Inset'if inner else ''));me=ob.data
                T=inv@ob.matrix_world
                assert T.translation.length<.0001 and T.to_quaternion().angle<.0004
                assert len(me.vertices)==690 and me.users==1
                extra=.031 if inner else 0
                for j in range(15):
                    t=j/14
                    for i in range(23):
                        a=i/22
                        y=lerp(.25+extra,.848-extra,t)
                        for r in range(5):
                            meet=interp(MEET,y)
                            x=(lerp(-2.40335+extra,meet-.004-extra,a) if aft else
                               lerp(meet+.004+extra,interp(HEAD,y)-extra,a))
                            if not aft:
                                # Sample both ends of the inboard dogleg to avoid a chord across the corner.
                                start=meet+.004+extra
                                stop=interp(HEAD,y)-extra
                                through=min(stop-.06,-.616+extra)
                                xx=(lerp(start,-.678+extra,i/17) if i<=17 else
                                    lerp(-.678+extra,through,(i-17)/2)if i<=19 else lerp(through,stop,(i-19)/3))
                                x=lerp(x,xx,clamp(1.-t/.27))
                            if aft and not inner and i<22:
                                x=lerp(x,knots[i],clamp(1-t/.36))
                            gap=lerp(.00028,.0078,clamp((x+1.704)/.056))
                            y=lerp(interp(center,x)+gap+extra,.848-extra,t)
                        if i==22 and not aft and not inner:front.append((x,y))
                        z=shell(h,x,y)
                        if aft and not inner:
                            t0=clamp((-1.653-x)/.054)*clamp(1.-t/.18)
                            boundary=interp(center,x)
                            delta=interp(hem,x)-shell(h,x,boundary)
                            z+=delta*t0
                        if inner:
                            z+=.0145
                            if not aft:
                                # Fit the lining directly under the three existing cover
                                # returns. Do not move the braces or change the controls.
                                planes=((-1.27999,.581852,1.47393,-.028045,.27648),
                                        (-1.265,.695,1.523412,-.05864,.48667),
                                        (-1.205997,.799,1.565969,-.13468,.64735))
                                # Coordinates and slopes taken from the three original
                                # rigid seats in the local basis of this panel.
                                a,b,c,dx,dy=min(planes,key=lambda q:abs(y-q[1]))
                                fit=clamp((.106-abs(x-a))/.034)*clamp((.087-abs(y-b))/.029)
                                target=c+(x-a)*dx+(y-b)*dy+.00056-.009
                                z=lerp(z,target,fit)
                        p=j*23+i
                        me.vertices[p].co=(x,sg*y,z)
                        me.vertices[p+345].co=(x,sg*y,z+(.009 if inner else .015))
                me.update()
                if not inner:ob.modifiers["Rolled highlight"].width=.00028 if aft else .0017
                out.append(ob.name)
            pts=[p for spline in part(name+'Edge').data.splines for p in spline.points]
            ring=[*range(23),*[i*23+22 for i in range(1,15)],*[322+i for i in reversed(range(22))],*[i*23 for i in reversed(range(1,14))]]
            for p,j in zip(pts,ring,strict=True):
                v=me.vertices[j].co;p.co.xyz=(v.x,v.y,v.z+.010)
        paint(plate,sg)
        ob=part('V05_DoorFairing')
        T=inv@ob.matrix_world;Ti=T.inverted()
        for v in ob.data.vertices:
            x,y,z=T@v.co
            xx=-.895+(x+.909)*.908
            yy=sg*(.417+(abs(y)-.417)*1.007)
            v.co=Ti@V((xx,yy,shell(h,xx,yy)+z-h(x,y)-.00026))
        ob.data.update()
        out.extend([ob.name,ahead(plate,root,side,sg,h,front).name])
    s.frame_set(1);bpy.context.view_layer.update()
    return dict(parts=out,refs=['f20533','f06408','0270'],provisional=['hidden top corners','exact split','wheel-side lip'])
