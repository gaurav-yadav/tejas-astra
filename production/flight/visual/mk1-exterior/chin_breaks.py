"""V13 nose cover outlines. Work on the folded game art, in place.

The short pair, long front field and thin aft strip appear together in
Aviation Wall f20532 and f20535. The small lowered plate in f01134 is
a second scale cue. The dark lip, plate ownership and thickness are
estimates. All numbers below are in local model coordinates only.
"""
import bpy
from cutline import get, clamp, lerp

AFT=2.4895
FORWARD=2.92155
WALL=2.9242

def support_z(x,y):
    # Approximate local slope of the original underside at the small step.
    return .028+.004*clamp((abs(y)-.093)/.111)

def well(v):
    x,y,z=v
    if 1.98601<x<2.926999:
        if x<2.825:
            dx=(WALL-2.825)*(x-1.986)/.839
        else:
            dx=(WALL-2.825)*(2.927-x)/.102
        v.x=x+dx
        if z<1.73:v.z=z+dx*support_z(x,y)

def shell():
    body=get('Body').data
    moved=0
    # Reshape only the short inside corner. Keep the two existing rims,
    # all main longitudinal rows and the ventral datum.
    for v in body.vertices:
        p=v.co
        if abs(p.x-2.825)<.00001 and abs(p.y)<.21 and p.z<1.46:
            well(p);moved+=1
    assert moved==6
    body.update()
    me=get('FrontWell').data
    for v in me.vertices:well(v.co)
    me.update()
    for k in ('FrontWellLip','FrontWellBorder','FrontWellBack'):
        d=get(k).data
        for sp in d.splines:
            for p in sp.points:
                v=p.co.xyz.copy()
                well(v)
                if k=='FrontWellLip' and v.x>=2.922 and (abs(v.y)>.184 or v.x<2.929):
                    v.z+=.00225
                    p.radius*=.29
                elif k=='FrontWellLip' and 2.39<v.x<2.922 and abs(v.y)>.202:
                    p.radius*=.625
                if k in ('FrontWellBack','FrontWellBorder') and 2.923<v.x<2.929:
                    # The two inner trim runs turn tightly back on
                    # themselves here. Scale their cross-sections to
                    # leave the two wall faces distinct.
                    p.radius*=.00081/d.bevel_depth
                p.co.xyz=v

def shift_x(p,a,b,c,d):
    x,y,z=p
    xx=lerp(c,d,(x-a)/(b-a))
    p.x=xx
    p.z=z+support_z(x,y)*(xx-x)

def respace(obj,x0,x1,width,tips=None):
    me=obj.data
    assert me.users==1 and len(me.vertices)==690
    lo=min(v.co.x for v in me.vertices)
    hi=max(v.co.x for v in me.vertices)
    old=[v.co.copy() for v in me.vertices]
    for i,v in enumerate(me.vertices):
        p=v.co
        if tips:
            # Extrapolate the local slope from the adjacent station.
            row=(i//23)%15
            if row in (0,14):
                target=tips[row==14]
                if target is not None:
                    dy=target*(1 if p.y>0 else -1)-p.y
                    q=old[i+(23 if row==0 else -23)]
                    p.z+=dy*(q.z-p.z)/(q.y-p.y)
                    p.y+=dy
        shift_x(p,lo,hi,x0,x1)
    me.update()
    obj.modifiers['Rolled highlight'].width=width

def blend_underside(part):
    # The original plates sample a few straight chords of the body.
    # Use the actual end heights along each station, easing the highlight
    # over the center instead of introducing an abrupt change at each chord.
    for fields in [('FrontReturn','FrontShoulder'),('FrontDoor',),('FrontLeaf',)]:
        group=[part(k).data for k in fields]
        for i in range(23):
            start=group[0].vertices[i].co
            end=group[-1].vertices[322+i].co
            low=start.z;rise=end.z-low
            for m in group:
                for row in range(15):
                    n=row*23+i
                    v=m.vertices[n].co
                    f=(v.y**2-start.y**2)/(end.y**2-start.y**2)
                    u=low+rise*f*(.935+.065*f)
                    v.z=u
        for m in group:m.update()

def symbols(part,side):
    # The gear-down shot resolves a stepped spot and a little bar symbol.
    # The original child remains on the same parent. Letters are now on
    # the skin and follow it without a second disconnected set of dashes.
    from door_profile import skin_z
    height=skin_z(part('FrontDoor'))
    sg=1 if side=='L' else -1
    me=part('V1_ChinDots').data
    assert me.users==1 and len(me.vertices)==125 and len(me.materials)==2
    pts=[];faces=[];slots=[]
    def point(x,y):
        pts.append((x,y*sg,height(x,y*sg)-.000381))
        return len(pts)-1
    def face(c,slot=0):
        faces.append(c if sg>0 else c[::-1])
        slots.append(slot)
    cx,cy=2.567,.120
    mid=point(cx,cy)
    step=[(-10,20),(10,20),(10,16),(13,15),(15,13),(16,10)]
    ring=[]
    for k in range(4):
        ring.extend([point(cx+x*.00098,cy+y*.00098) for x,y in step])
        step=[(y,-x) for x,y in step]
    for j,p in enumerate(ring):
        face([mid,ring[j-1],p])
    def bar(y,w,h,slot=0):
        face([point(2.825+dx*w/2,y+dy*h/2)
              for dx,dy in [(-1,1),(1,1),(1,-1),(-1,-1)]],slot)
    bar(.120,.005,.014)
    bar(.110,.031,.0046)
    bar(.101,.019,.004)
    bar(.092,.010,.0037,1)
    me.clear_geometry()
    me.from_pydata(pts,[],faces)
    uv=me.uv_layers.new(name='UV_Base')
    for f,slot in zip(me.polygons,slots,strict=True):
        f.material_index=slot
        for i in f.loop_indices:
            x,y,_=pts[me.loops[i].vertex_index]
            uv.data[i].uv=((x-AFT)/(FORWARD-AFT),abs(y)/.21)
    me.update()

def glints():
    # In the belly frames the little amber flecks are muted. Keep the
    # metal edge, taper the bright face, leave the two white marks alone.
    from mathutils.bvhtree import BVHTree
    skin=get('Body').data
    tree=BVHTree.FromPolygons([v.co for v in skin.vertices],[f.vertices[:] for f in skin.polygons])
    me=get('V2_KeelTrim').data
    assert me.users==1 and len(me.vertices)==524
    faces=[f for f in me.polygons if f.material_index==3 and len(f.vertices)==3]
    assert len(faces)==48
    for j in {n for f in faces for n in f.vertices}:
        p=me.vertices[j].co
        x0,y0=(4.405,0.) if p.x<4.448 else (4.491,.057 if p.y>0 else -.057)
        p.x=x0+(p.x-x0)*.785
        p.y=y0+(p.y-y0)*.78
        p.z=tree.ray_cast((p.x,p.y,.9),(0,0,1),1.)[0].z-(.00277 if x0<4.448 else .00291)
    for f in me.polygons:
        if f.material_index==3 and len(f.vertices)==4:f.material_index=1
    me.update()
    m=me.materials[3]
    assert m.name=='M_TJ_V2_KeelOchre' and m.users==1
    s=m.node_tree.nodes['Principled BSDF'].inputs
    m.diffuse_color=s['Base Color'].default_value=(.533,.344,.113,1.)
    s['Roughness'].default_value=.473

def face(side):
    def part(k):return get(k+'_'+side)
    # Keep both operating poses. The original prominent extra rectangle
    # becomes a short return on the same parent.
    respace(part('FrontDoor'),AFT,FORWARD,.00054,(.00181,.20565))
    tab=part('FrontStep')
    respace(tab,FORWARD-.031,2.92482,.00012,(.00042,.1084))
    respace(part('FrontShoulder'),1.9873,AFT-.0045,.00015,(.1028,.20872))
    respace(part('FrontReturn'),1.9901,AFT-.0045,.00009,(.00011,.09884))
    # Keep the narrow outer join faint. Roll the interior edge away
    # on both sides so the returning panels clear the opposite shoulder.
    rear=part('FrontReturn').data
    for i in range(23):
        rear.vertices[345+i].co.y=.00172*(1 if side=='L' else -1)
    rear.update()
    respace(part('FrontLeaf'),2.9286,4.151,.00018,(.00012,None))
    inset=part('FrontDoorInset')
    for v in inset.data.vertices:shift_x(v.co,2.49,2.82,AFT,FORWARD)
    inset.data.update()
    edge=part('FrontDoorEdge')
    for sp in edge.data.splines:
        for pt in sp.points:
            p=pt.co.xyz.copy()
            shift_x(p,2.49,2.82,AFT,FORWARD)
            pt.co.xyz=p
    # The footprint of the long doors must still cover the original well.
    # Bring the outer skin to the rim, turning the hidden face inward
    # for clearance. The embossed line in the coating carries the
    # narrower visible field across the two sides in the folded view.
    blade=part('FrontLeaf').data
    for i in range(23):
        p=blade.vertices[322+i].co
        q=blade.vertices[299+i].co
        a,b=p.x,p.y
        p.y=.27543*(1 if b>0 else -1)
        p.z+=(p.y-b)*(p.z-q.z)/(b-q.y)+.00046
    # Pull the two outboard corners close to the casing. Preserve the
    # cut along the two ends of the visible field.
    for j in (11,12,13,14):
        u=(0.,.91,1.,1.)[j-11]
        for i,dx in [(0,-.00071),(22,.00405)]:
            v=blade.vertices[23*j+i].co
            v.x+=dx*u
            v.z+=dx*u*.036
    blade.update()
    blend_underside(part)
    # Seat the tiny centre return inside the hanging panel. Only the
    # last sliver reaches across the opening. Keep the narrow bridge
    # on its existing parent and line it up with the painted face.
    from door_profile import skin_z
    height=skin_z(part('FrontDoor'))
    for i,v in enumerate(tab.data.vertices):
        x,y,z=v.co
        h=height(min(FORWARD-.0002,x),(1 if y>0 else -1)*max(abs(y),.00195))
        v.co.z=(h+.00023+.0027*clamp((FORWARD-x)/.014)
                + (.0086 if i>=345 else 0))
    tab.data.update()
    symbols(part,side)

def apply():
    scene=bpy.context.scene
    scene.frame_set(337);bpy.context.view_layer.update()
    inv=get('Body').parent.matrix_world.inverted()
    for side in 'LR':
        for q in ('FrontDoor','V1_ChinDots','FrontStep','FrontLeaf','FrontDoorInset','FrontReturn'):
            T=inv@get(q+'_'+side).matrix_world
            assert T.translation.length<.0001 and T.to_quaternion().angle<.0002
    shell()
    glints()
    for side in 'LR':face(side)
    ink=get('V1_ChinDots_R').data.materials[0]
    assert ink.name=='M_TJ_V1_ChinDot' and ink.users==2
    slot=ink.node_tree.nodes['Principled BSDF'].inputs
    ink.diffuse_color=slot['Base Color'].default_value=(.025,.033,.039,1.)
    scene.frame_set(1);bpy.context.view_layer.update()
    return dict(reference=['f20532','f20535','f01134'],width=FORWARD-AFT,
                limits=['side projection','tab shape and split','different aircraft possible'])
