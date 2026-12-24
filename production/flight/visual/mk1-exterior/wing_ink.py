"""V8 wing surface study. Procedural impressions, no photographic inputs.

f18484/18506: paired catches along and behind the four moving joins.
0522: repeating glints partway along the blisters. f20532: lighter lines
on the lower side, interrupted by the split. Exact patterns are inferred.
"""
from pathlib import Path
FILE='V8-rear-wing.png'
WIDTH,HEIGHT=2.16,4.32
BAND=.14


def draw():
    from surface_art import Sheet
    a=Sheet((0.,0.,WIDTH,HEIGHT),(1280,2560),8105,scale=3)
    # Two lanes above the printed panels hold the outer faces of the long
    # covers. A faint polished crescent catches the light near the rear.
    for y,mark in ((.24,1.44),(.687,1.388)):
        for j in (-1,1):
            a.line([(.91,y+j*.019),(1.26,y+j*.047),(1.62,y+j*.052),
                    (1.72,y+j*.044)],.0022,(151,145,116))
            a.streak(1.17,y+.05*j,.64,.016,11)
        a.streak(mark-.058,y,.39,.036,16)
        a.hatch(mark,y,.067,.054,.007,151,74,.0036,142)
        a.box(mark+.004,y,.049,.032,(115,73,109),.006)
        a.line([(mark-.018,y-.011),(mark+.021,y-.011)],.006,(226,41,156))
        a.line([(mark-.017,y+.009),(mark+.021,y+.009)],.004,(196,55,133))
        a.dot(mark-.026,y,.0048,62,'head')
        for x in (1.027,1.610,1.697):
            a.streak(x,y-.022,.15,.013,8)
        a.streak(.393,y+.016,.77,.027,6)
        a.streak(.90,y-.015,.57,.025,-6)
    # The inherited NO STEP lettering remains on its own projection.
    for lower in (0,1):
        start=.041+1.08*lower
        for lo,hi in ((.956,2.156),(2.162,4.099)):
            A=lo+BAND;B=hi+BAND
            a.trace([(start+.012,A),(start+.012,B)],.0022,123,89,173)
            a.run((start+.024,A+.029),(start+.024,B-.029),31,.00335,103,drop=.19)
            a.streak(start+.005,A+.17,.49,.009,11)
            a.streak(start+.005,B-.126,.31,.008,10)
            # Subtle edge tone follows the taper instead of a straight ruler.
            def width(y):
                if y<=3.724:return .981-.057*(y-.956)
                return .820-.31*max(0.,y-4.02)
            rim=[(start+width(y)-.015,y+BAND)for y in (lo+(hi-lo)*i/32 for i in range(33))]
            a.line(rim,.005,(175,104,144))
            a.line([(x-.004,y)for x,y in rim],.002,(139,136,112))
            for i in range(5):
                y=a.r.uniform(A+.065,B-.065)
                a.streak(start+.012,y,a.r.uniform(.22,.68),a.r.uniform(.007,.023),a.r.uniform(4.,12.),.006)
            # Break up the regular boundary in the narrow strips just
            # beside the bright marks. Leave the trailing corners plain.
            for y in (A+.016,B-.016):
                a.streak(start+.013,y,.29,.007,22)
                a.streak(start+.5,y,.33,.004,8)
        for y in (1.068,2.108,2.213,3.214,3.764):
            x=start+.025
            z=y+BAND
            a.box(x,z,.044,.026,(61,153,71),.005)
            a.box(x+.002,z,.030,.016,(98,116,130),.004)
            a.box(x+.005,z,.010,.011,(215,55,160),.003)
            a.streak(x,z,.19,.008,13,.001)
        # Restrained pairs of dark tabs with lighter highlights set back
        # from the join. The lower faces read more quietly behind the covers.
        for y in (1.679,2.677):
            for j in (-1,1):
                v=y+BAND+j*.021
                a.box(start+.021,v,.041,.024,(56,157,75),.003)
                a.box(start+.014,v,.016,.016,(23,131,54),.002)
                a.line([(start+.033,v-.01),(start+.033,v+.01)],.002,(188,97,148))
                a.streak(start+.027,v,.243,.008,15)
                if not lower:
                    x=start+.295
                    a.ellipse(x,v,.016,.009,(72,137,78))
                    a.ellipse(x,v,.013,.008,(223,31,170))
                    a.ellipse(x-.004,v,.007,.006,(249,19,181))
                    a.streak(x,v,.099,.014,12)
            if lower:
                a.line([(start+.48,y+BAND+.018),(start+.869,y+BAND+.018)],.006,(197,96,153))
                a.line([(start+.55,y+BAND+.012),(start+.869,y+BAND+.012)],.002,(132,138,97))
    a.save(Path(__file__).resolve().parents[4]/'.research/mk1-exterior/art'/FILE,
           noise=(2.96,1.92,.89),rough=1.39)


def apply():
    import bpy
    import coating
    from weather import grain
    s=bpy.context.scene
    root=s.objects['TJ • Root']
    plate=coating.texture('TJ • V8 • Rear wing finish',FILE)
    objects=[]
    for zone in ('Inner','Outer'):
        for side in 'LR':
            objects.append(s.objects['SM_TJ_'+zone+'Edge_'+side])
            objects.append(s.objects['SM_TJ_V8_Cover'+zone+'_'+side])
    def project(ob):
        xf=root.matrix_world.inverted()@ob.matrix_world
        pts=[xf@v.co for v in ob.data.vertices]
        if 'V8_Cover' in ob.name:
            inner='Inner' in ob.name
            dy=.24 if inner else .687
            cy=1.804 if inner else 2.807
            def cover(face,verts):
                return [((-2.113-pts[i].x)/WIDTH,1.-(abs(pts[i].y)-cy+dy)/HEIGHT)for i in face.vertices]
            return cover
        def ink(face,verts):
            rows={i%4 for i in face.vertices}
            if rows not in ({0,1},{2,3}):return [(.006,.005)]*len(verts)
            base=.041 if 0 in rows else 1.121
            return [((base+pts[i//4*4].x-pts[i].x)/WIDTH,1.-(abs(pts[i].y)+BAND)/HEIGHT)
                    for i in face.vertices]
        return ink
    for name in ('InsideBand','LowerEdge','LowerCover'):
        grain(bpy.data.materials['M_TJ_V8_'+name],.069,.05,48.,.00011)
    result=coating.seat_rows(objects,'V8_WingSkin',plate,project,
                             contrast=.893,rough=.716,relief=.0033,strength=.37)
    # Reserve the top of the artwork scale for the pale pairs alone.
    for name in result['added']:
        mat=bpy.data.materials[name]
        g=mat.node_tree
        inp=g.nodes.get('Principled BSDF').inputs['Base Color']
        coord=g.nodes['V8_WingSkin · Response']
        bright=g.nodes.new('ShaderNodeMapRange')
        bright.label='V8 · Bright points'
        bright.location=coord.location.x+200,coord.location.y-524
        bright.inputs[1].default_value=.741
        bright.inputs[2].default_value=.963
        bright.inputs[4].default_value=.81
        bright.clamp=True
        g.links.new(coord.outputs[0],bright.inputs[0])
        mix=g.nodes.new('ShaderNodeMixRGB')
        mix.label='V8 · Catches'
        mix.location=coord.location.x+747,coord.location.y+361
        g.links.new(bright.outputs[0],mix.inputs[0])
        g.links.new(inp.links[0].from_socket,mix.inputs[1])
        mix.inputs[2].default_value=(.825,.837,.811,1.)
        g.links.new(mix.outputs[0],inp)
    return result


if __name__=='__main__':
    draw()
