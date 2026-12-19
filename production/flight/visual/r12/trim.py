"""Visible game art. The existing curved rails supply the section samples.
No mechanical internals. Cross sections are authored in aircraft space.
"""
import bpy, bmesh
from mathutils import Vector
from math import sin, cos, pi

def build(s,ctrl):
    base=s.objects['TJ • Root']
    bucket=s.objects['SM_TJ_CanopyRail_L'].users_collection[0]
    result={}
    paint='M_TJ_V03_FramePaint'
    dark='M_TJ_V03_Graphite'
    seal='M_TJ_Seal'
    metal='M_TJ_V03_Aluminium'

    def add(name,vs,faces,slots,ids,w):
        me=bpy.data.meshes.new('r12 • '+name)
        me.from_pydata(vs,[],faces)
        for n in slots:me.materials.append(bpy.data.materials[n])
        assert len(ids)==len(me.polygons)
        for p,i in zip(me.polygons,ids):p.material_index=i
        b=bmesh.new()
        b.from_mesh(me)
        bmesh.ops.recalc_face_normals(b,faces=list(b.faces))
        assert all(e.is_manifold and e.is_contiguous for e in b.edges)
        if b.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(b,faces=list(b.faces))
        assert b.calc_volume(signed=True)>0
        b.to_mesh(me)
        b.free()
        me.update()
        assert not me.validate()
        # Individual planar faces in scale. No baked map is claimed.
        uv=me.uv_layers.new(name='Trim')
        for poly in me.polygons:
            a=max(range(3),key=lambda i:abs(poly.normal[i]))
            for i in poly.loop_indices:
                p=me.vertices[me.loops[i].vertex_index].co
                uv.data[i].uv=(p[(a+1)%3],p[(a+2)%3])
        ob=bpy.data.objects.new('SM_TJ_Cap'+name,me)
        bucket.objects.link(ob)
        ob.parent=ctrl
        ob.matrix_parent_inverse=ctrl.matrix_world.inverted()@base.matrix_world
        if w:
            mod=ob.modifiers.new('Rim catchlight','BEVEL')
            mod.width=w
            mod.segments=2
            mod.limit_method='ANGLE'
            mod.angle_limit=.44
            mod.harden_normals=True
            mod.use_clamp_overlap=True
            norm=ob.modifiers.new('Paint normals','WEIGHTED_NORMAL')
            norm.keep_sharp=True
        ob['intent']='Moving trim. Visual interpretation of the visible edge only.'
        result[ob.name]=dict(vertices=len(vs),faces=len(faces),materials=slots,bevel=w)
        return ob

    def sweep(name,rings,mats,ids,w=.0017):
        pts=[];faces=[];slots=[]
        n=len(rings[0])
        for row in rings:
            assert len(row)==n
            m=len(pts)
            pts.extend(row)
            if m:
                for i in range(n):
                    j=(i+1)%n
                    faces.append((m-n+i,m-n+j,m+j,m+i))
                    slots.append(ids[i])
        faces.extend((list(reversed(range(n))),list(range(len(pts)-n,len(pts)))))
        slots.extend((ids[0],ids[0]))
        return add(name,pts,faces,mats,slots,w)

    for side,sg in [('L',1),('R',-1)]:
        rail=s.objects['SM_TJ_CanopyRail_'+side]
        path=[Vector(p.co[:3]) for p in rail.data.splines[0].points]
        assert len(path)==21
        def loc(x):
            for a,b in zip(path,path[1:]):
                if a.x+1e-6>=x>=b.x-1e-6:return a.lerp(b,(a.x-x)/(a.x-b.x))
            raise ValueError(x)
        steps=sorted([p.x for p in path if 2.242<p.x<3.474]+[2.238,2.32,3.428,3.464,3.488],reverse=True)
        def band(x):
            q=loc(x)
            fade=max(.17,min(1.,(3.49-x)/.10,(x-2.22)/.12))
            # Broad painted outside, thin dark inner cap and return.
            # On the right, leave the local dark stop pads visible.
            bottom=(.064 if side=='L' else .046+.036*max(0,min(1,(3.03-x)/.32)))*fade
            out=max(.022,min(.052,.465-q.y)) if side=='L' else .038+.015*max(0,min(1,(.25-abs(x-2.65))/.14))
            inner=out-.009
            if side=='L':
                # The port face visible in the raised position is the underside
                # of a wider return. Let the last few centimetres ease into the bow.
                extent=fade
                u=(.349+.029*max(0,1-abs(x-2.613)/.207)-q.y)*extent-.024*(1-extent)
                cross=[(u,.022),(u+.008,.034),(-.013,.034),(.010,.026),
                       (out,.010),(out,-bottom+.005),(out-.004,-bottom),
                       (inner,-bottom),(inner,.005),(.004,.01),(u,.011)]
            else:
                cross=[(-.027,.013),(-.024,.017),(-.012,.021),(.006,.021),
                       (out,.010),(out,-bottom+.005),(out-.004,-bottom),
                       (inner,-bottom),(inner,.005),(.002,.008),(-.027,.008)]
            return [(x,q.y+sg*y,q.z+z) for y,z in cross]
        sweep('Rim_'+side,[band(x) for x in steps],[paint,dark,seal,'M_TJ_V03_Gunmetal'],
              [1,1,1,0,0,0,1,1,1,3,2])
        if side=='L':
            # Three small groups seen in the open views. Approximate positions
            # and highlight shapes only. Keep all detail attached to this lip.
            verts=[];faces=[];ids=[]
            def boss(x,y,hx,hy,left,right,n,mi,off=0):
                if x<2.5:
                    y-=.026
                    hy*=.69
                if 2.5<x<2.71:
                    y-=.003
                    hy*=.76
                ring0=len(verts)
                for height,scale in ((left,.82),(left+.002,1),(right,1)):
                    ring=[]
                    for i in range(n):
                        t=(i*2*pi/n+off)
                        dx=hx*scale*cos(t)
                        z=loc(x+dx).z
                        ring.append((x+dx,y+hy*scale*sin(t),z+height))
                    verts.extend(ring)
                for start in (ring0,ring0+n):
                    for i in range(n):
                        a=start+i;b=start+(i+1)%n
                        faces.append((a,b,b+n,a+n));ids.append(mi)
                faces.append(list(reversed(range(ring0,ring0+n))))
                faces.append(list(range(ring0+n*2,ring0+n*3)))
                ids.extend((mi,mi))
            for x in (3.25,2.762,2.357):
                boss(x,.384,.044,.021,.003,.013,12,0)
                for u in (x-.017,x+.017):
                    boss(u,.384,.010,.011,-.003,.006,8,1,.3927)
                    boss(u,.384,.004,.004,-.005,.0005,8,2,.3927)
            for x in (3.144,2.698,2.468):
                boss(x,.382,.019,.013,.001,.014,10,0)
                boss(x,.382,.010,.008,-.003,.005,8,1)
            add('EdgeDetails_L',verts,faces,['M_TJ_V03_Gunmetal',metal,dark],ids,0)
    return result
