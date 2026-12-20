"""Visible rolled sheet and local finish on the existing rear rim.
Twenty artwork intervals and ten larger returns are inherited simplifications.
"""
from math import cos, sin, pi
import bpy
from mathutils import Vector as V
from hardware import Part,model,root,uv_name,prefix
from surface import Finish,plain,tidy

group='04  /  Rear metal'
u0,u1=-6.5754,-5.8613
# These stations are from the local r45 Rim, in aircraft space.
stations=[(-6.58,.414,.387),(-6.477,.445,.417),(-5.857,.55,.516)]
def outer(x):
    (a,b,c),(d,e,f)=stations[:2] if x<stations[1][0] else stations[1:]
    u=(x-a)/(d-a)
    return b+(e-b)*u,c+(f-c)*u

def inherited_detail(f):
    # Sample only a faint impression of the existing edge markings. The older
    # brush lines were very regular, especially over the entire silver centre.
    coord=f.node('ShaderNodeUVMap','Original repeat')
    coord.uv_map='UV_Metal'
    texture=f.node('ShaderNodeTexImage','r45  /  edge impressions')
    texture.image=bpy.data.images['TJ • Metal • LA-5097']
    f.set(texture.inputs[0],coord.outputs[0])
    u=f.split(coord.outputs[0])[0]
    front=f.ramp(u,-9.39,4.1,clamp=True)
    left=f.ramp(u,11.531,-51.47,clamp=True)
    right=f.ramp(u,-6.54,44.93,clamp=True)
    aft=f.mul(left,right)
    vis=f.add(f.mul(front,.671),f.mul(aft,.588),.023)
    return f.mul(texture.outputs['Alpha'],vis),texture.outputs[0]

def alloy():
    f=Finish('Sheet  /  warm alloy')
    value,satin,oxide=f.map('grain.png')
    film=f.mul(f.wear,oxide)
    marks,r45=inherited_detail(f)
    # Let small differences in batch and grain remain visible on clean sheet.
    clean=f.lerp(value,(.291,.304,.32),(.445,.451,.453))
    used=f.lerp(value,(.119,.126,.136),(.565,.571,.571))
    c=f.lerp(f.wear,clean,used)
    c=f.lerp(f.mul(film,.588),c,(.291,.217,.168),label='Isolated warm film')
    grit=f.noise(741,2.56,.642,label='Fine abrasion')
    cloud=f.noise(9.9,4.37,.617,label='Subtle surface breakup')
    c=f.lerp(f.mul(f.wear,f.ramp(cloud,-.214,.49,clamp=True)),c,(.161,.16,.148))
    c=f.lerp(marks,c,r45,label='Keep original edge marks')
    # Direction follows the longitudinal UV axis. The colour does not include a glint.
    tangent=f.node('ShaderNodeTangent','Longitudinal grain')
    tangent.direction_type='UV_MAP'
    tangent.uv_map=uv_name
    f.set(f.bsdf.inputs['Tangent'],tangent.outputs[0])
    f.set(f.bsdf.inputs['Anisotropic'],.193)
    friction=f.add(f.ramp(satin,.339,.494),f.mul(f.wear,f.ramp(satin,-.076,.193)),
                   f.mul(film,.119),f.ramp(grit,-.042,.04))
    nrm=f.relief(grit,.131,.000122)
    nrm=f.relief(value,.138,.000224,nrm)
    nrm=f.relief(f.ramp(marks,1.,0.),.368,.00146,nrm)
    return f.finish(c,friction,f.ramp(film,.718,.532),nrm,.472)

def return_finish():
    f=Finish('Returns  /  heat shadow')
    broad=f.noise(51,3.7,.66)
    rub=f.mul(f.wear,f.ramp(broad,-.367,1.29,clamp=True))
    c=f.lerp(rub,(.052,.064,.072),(.112,.105,.086))
    return f.finish(c,f.add(.43,f.mul(rub,.143)),.648,
                    f.relief(f.noise(1039,2.16),.184,.000096))

def coat_existing():
    # Preserve the inherited dark shapes at the trailing edge and the pale throat.
    tabs=model('RimEdgeReturns')
    tabs.material_slots[0].material=return_finish()
    # The silver lip and the forward shoulder are different finishes.
    f=Finish('Shoulder  /  rolled trim')
    p=f.noise(11.9,4.06,.617)
    ash=f.mul(f.wear,f.ramp(p,-.298,.87,clamp=True))
    c=f.lerp(ash,(.35,.366,.367),(.139,.135,.124))
    n=f.relief(f.noise(797,2.1),.125,.000145)
    model('CollarEdge').material_slots[0].material=f.finish(c,f.ramp(p,.288,.515),.774,n)
    for object_name,slot in [('RimInnerRoll',0),('RimFoldedLining',0),
                             ('RimFoldedLining',1),('RimFoldedLining',3)]:
        ob=model(object_name)
        m=ob.material_slots[slot].material.copy()
        m.name=prefix+object_name[3:]+' '+str(slot)
        ob.material_slots[slot].material=m
        f=Finish(existing=m)
        old=f.bsdf.inputs['Base Color']
        start=old.links[0].from_socket if old.links else old.default_value[:3]
        val=f.noise(17.,4.94,.65)
        patch=f.mul(f.wear,f.ramp(val,-.184,.594,clamp=True))
        c=f.lerp(patch,start,(.106,.078,.056))
        f.set(old,c)
        f.set(f.bsdf.inputs['Roughness'],f.ramp(val,.512,.754))
        tidy(f.tree,f.out)

def trace(i,x,v,h):
    # A rolled side catches real light. The shallow middle is slightly flattened
    # rather than a continuation of a perfectly cylindrical highlight.
    r,s=outer(x)
    a=2*pi/20*(i+v)
    return V((x,(r+h)*cos(a),2.02+(s+h)*sin(a)))

def build(alt=False):
    rim=model('Rim')
    assert len(rim.data.vertices)==200 and len(rim.data.polygons)==160
    xf=root.matrix_world.inverted()@rim.matrix_world
    for i,(x,a,b) in enumerate(stations):
        p,q=(xf@rim.data.vertices[(3-i)*40+t].co for t in (0,10))
        assert max(abs(p.x-x),abs(p.y-a),abs(q.z-(2.02+b)))<.00001
    coat_existing()
    metal=alloy()
    turn=plain('Fold  /  satin silver',(.221,.225,.229),.426,.786,.114,1116)
    shadow=plain('Underlap',(.051,.055,.063),.589,.524,.127,612)
    skin=Part(group,'Twenty sheet faces and folded edges')
    # From the existing rear bead to the existing collar. Short intervals soften
    # both lips, with most vertices reserved for the long visible returns.
    rows=[(u0,.00037),(u0+.0018,.00131),(u0+.0042,.00201),(-6.528,.00227),
          (-6.488,.00203),(-6.477,.00189),(-6.462,.00234),(-6.32,.00262),
          (-6.163,.00291),(-5.987,.00241),(-5.889,.00206),
          (u1-.0046,.00195),(u1-.0016,.00142),(u1,.00036)]
    for i in range(20):
        a,b=(.0162,.0081) if i%2==0 else (.0081,.0162)
        across=[(a,-.00115),(a+.006,-.000399),(a+.014,-.000082),
                (a+.027,.0),(.153,.0),(.301,.0),(.50,.0),(.699,.0),(.847,.0),
                (1-b-.027,.0),(1-b-.014,-.000082),(1-b-.006,-.000399),(1-b,-.00115)]
        top,under=[],[]
        for x,lift in rows:
            u=(x-u0)/(u1-u0)
            tt,bb=[],[]
            for v,r in across:
                press=(.00107+.000234*cos(i*3.714))*sin(pi*v)**2
                h=lift+r-press*min(1.,(x-u0)*136,(u1-x)*136)
                uv=(u,(i+v)/20)
                tt.append(skin.pt(trace(i,x,v,h),uv))
                bb.append(skin.pt(trace(i,x,v,-.002189),uv))
            top.append(tt)
            under.append(bb)
        for j in range(len(rows)-1):
            for k in range(len(across)-1):
                face=(top[j][k],top[j][k+1],top[j+1][k+1],top[j+1][k])
                back=(under[j][k],under[j+1][k],under[j+1][k+1],under[j][k+1])
                outer_edge=k in (0,len(across)-2) or j in (0,len(rows)-2)
                skin.face(face,turn if outer_edge else metal)
                skin.face(back,shadow,False)
        for j in range(len(rows)-1):
            for k in (0,-1):
                face=(top[j][k],top[j+1][k],under[j+1][k],under[j][k])
                skin.face(face if k==0 else face[::-1],shadow,False)
        for k in range(len(across)-1):
            for j in (0,-1):
                face=(top[j][k],under[j][k],under[j][k+1],top[j][k+1])
                skin.face(face if j==0 else face[::-1],shadow,False)
    m=skin.finish().data
    trim=m.uv_layers.new(name='UV_Metal')
    # The V01 assembly tile spans a pair of sectors. UV is local per face.
    for loop in m.loops:
        u,v=m.uv_layers[uv_name].data[loop.index].uv
        trim.data[loop.index].uv=(u0+(u1-u0)*u+6.63,(10*v)%1.)
    m.uv_layers.active=m.uv_layers[uv_name]
    m.uv_layers[uv_name].active_render=True
