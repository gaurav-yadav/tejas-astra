"""V12. Follow the paired, unequal cheek glints and the short centre row.
These are changes to a game mesh in its folded pose. No aircraft dimensions
or mechanical assignments are inferred from the footage.
"""
from math import cos, sin, exp, radians
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import bpy
from cutline import get, interp, clamp
from underlay import lower_skin

def skin_z(ob):
    me=ob.data
    b=BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices[:] for p in me.polygons if not p.material_index])
    def sample(x,y):
        p=b.ray_cast((x,y,.86),(0,0,1),1.15)[0]
        assert p is not None,(x,y,ob.name)
        return p.z
    return sample

def digits(plate,sg):
    # Keep the painted identity in place while rebalancing it against
    # the blade-shaped strips. See aircraft 21 in f20533 and 19 in f06408.
    uv=plate.data.uv_layers['UV_Covers'].data
    a=radians(27)
    for p in plate.data.polygons:
        if p.material_index:continue
        for i in p.loop_indices:
            x,y,_=plate.data.vertices[plate.data.loops[i].vertex_index].co
            u,v=abs(y)-.599,x+1.113
            u,v=1.393*u+.048*v,1.213*v-.048*u
            xx=sg*(.728+u*cos(a)-v*sin(a));yy=.947+u*sin(a)+v*cos(a)
            uv[i].uv=((xx+1.6)/3.2,(yy-.333)/1.6)

def rim(ob,sg):
    # Pull the three-column fixed margin down the existing slope.
    # Leave daylight all along the moving boundary.
    m=ob.data
    for i in range(0,111,3):
        a,b=[m.vertices[i+j].co.copy() for j in (0,1)]
        assert abs(a.y*sg-.853)<.00001
        y=.853-.00320*clamp((a.x+1.30)/.208)
        q=a.lerp(b,(sg*y-a.y)/(b.y-a.y))
        m.vertices[i].co=q
        m.vertices[i+111].co=q+V((0,0,.004))
    m.update()

def meet(plate,flap):
    # The shaded boundary undulates, especially near the inboard blister.
    # Local easing keeps the movement envelope at the root of the door.
    for ob in (plate,flap):
        m=ob.data
        assert len(m.vertices)==690
        for v in m.vertices:
            x,y,z=v.co; y=abs(y)
            col=v.index%23
            t=(22-col if ob==flap else col)
            e=max(0.,1.-t/6)**1.3
            shoulder=.0052*exp(-((y-.409)/.087)**4)
            delta=.0017+shoulder
            tight=.0014+.0006*clamp((y-.58)/.19)
            dx=e*(delta+(tight if ob==flap else -tight))*clamp((.666-y)/.090)
            if ob==flap:dx*=.78+.22*clamp((y-.52)/.13)
            v.co.x=x+dx
            # A broader rounded patch just aft of the rising strip.
            # The inner lining and its contact points remain unmodified.
            crown=exp(-((x+1.592)/.239)**4-((y-.366)/.095)**4)
            v.co.z=z-.0192*crown-.028*dx
        m.update()
    plate.modifiers['Rolled highlight'].width=.00098

def fairing(ob,plate,sg,inv,old):
    # Two separate pressings. Preserve the foot of every section against
    # the actual triangle of its host. No free-floating copied ornaments.
    m=ob.data
    assert len(m.vertices)==756
    T=inv@ob.matrix_world; Ti=T.inverted()
    surface=skin_z(plate)
    notes=[]
    for outer in (False,True):
        rings=[]
        for j in range(21):
            vs=list(m.vertices[(21*outer+j)*18:(21*outer+j+1)*18])
            pts=[T@v.co for v in vs]
            mid=sum(pts,V())/len(pts)
            u=clamp((j-3)/14)
            if outer:
                a=-1.071+(mid.x+.9906)*1.096
                b=.776-.009*u
                rx=.78; ry=.84-.165*(1-u)**3-.090*u**3
                height=.94*(.57+.46*u)
            else:
                a=-1.159+(mid.x+1.2539)*.939
                b=.409-.008*u
                rx=.762; ry=1.02-.454*(1-u)**3-.178*u**3
                height=1.31*(.42+.67*u)
            row=[]
            for v,p in zip(vs,pts):
                x=a+(p.x-mid.x)*rx
                y=sg*(b+(p.y-mid.y)*sg*ry)
                d=old(p.x,p.y)-p.z
                d=d*height if d>0 else min(-.00034,d)
                v.co=Ti@V((x,y,surface(x,y)-d))
                row.append(d)
            assert min(row)<-.0008
            rings.append((min(row),max(row)))
        notes.append(dict(minimum=min(q[0] for q in rings),high=max(q[1] for q in rings)))
    m.update()
    return notes

def retouch(panel):
    # Relocate the existing foot print under the refitted high points.
    # Do not carry the old dark trim across the uninterrupted plate.
    m=panel.data;u=m.uv_layers['UV_V2Lower'].data
    for i,loop in enumerate(m.loops):
        x,y,z=m.vertices[loop.vertex_index].co
        a=abs(y)
        # The older foot accents belong UNDER the raised shoulders.
        # Narrow their spread there and bring the visible cross joint
        # back between the two long forms just ahead of the number.
        dx=.128*clamp((x+1.22)/.308)*clamp((-.362-x)/.377)
        curve=((.242,.242),(.309,.296),(.352,.316),(.405,.403),
               (.465,.501),(.573,.577),(.700,.684),(.739,.729),
               (.772,.789),(.804,.841),(.848,.873))
        dy=(interp(curve,a)-a)*clamp((x+1.238)/.332)
        u[i].uv=((x+dx+2.56)/2.56,.5-(a+dy)*(1 if y>0 else -1)/1.92)

def darks():
    marks=get('V1_LowerSlots').data
    me=get('V1_CentreSkin').data
    for v in me.vertices:
        x,y,z=v.co
        if x< -2.4:
            blend=clamp((.323-abs(y))/.118)
            v.co.x-=.00184*blend
            v.co.z+=.00311*blend*clamp((abs(y)-.037)/.065)
        if v.index%13 in (0,12):
            ease=clamp((x+1.684)/.131)*clamp((-.702-x)/.210)
            v.co.y+=(1 if y>0 else -1)*.00295*ease
            v.co.z+=.00055*ease
    me.update()
    height=lower_skin('V1_CentreSkin')
    assert len(marks.vertices)==423
    for i,v in enumerate(marks.vertices[:303]):
        x,y,z=v.co
        if i<200:
            step=i//50
            old=(-1.38455,-1.29415,-1.20385,-1.11035)[step]
            xx=-1.439+.0814*step+(x-old)*(.786 if step<3 else .698)
            yy=y*1.008
        else:
            xx=-2.013+(x+2.045)*1.071
            yy=.104+(y-.085)*1.105
        v.co=(xx,yy,z+height(xx,yy)-height(x,y))
    marks.update()

def apply():
    scene=bpy.context.scene
    scene.frame_set(337);bpy.context.view_layer.update()
    inv=get('Body').parent.matrix_world.inverted()
    record={}
    for side,sg in [('L',1),('R',-1)]:
        def part(q):return get(q+'_'+side)
        plate,flap=part('MainDoor'),part('MainLeaf')
        assert (inv@plate.matrix_world).translation.length<.0001
        old=skin_z(plate)
        rim(part('V1_Margin'),sg)
        meet(plate,flap)
        record[side]=fairing(part('V05_DoorFairing'),plate,sg,inv,old)
        digits(plate,sg)
        retouch(plate)
    darks()
    scene.frame_set(1);bpy.context.view_layer.update()
    return {'refs':['f20533','f06408','0270','Dubai display, AIN 2025'], 'sections':record,
            'provisional':['exact outer margin','section profiles','occluded inner faces']}
