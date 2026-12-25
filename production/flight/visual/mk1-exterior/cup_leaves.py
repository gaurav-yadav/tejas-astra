"""V35 · Open rear cap, based on f06769, f06772, f06808, f06824 and f06836.

Game art with a separate open pose. The faces are fitted to the projection
of the green fields and to the V1 static rim. All dimensions are local art
choices. The far wall detail and the depth of the returns are uncertain.
"""
from math import sin,cos,pi,sqrt,atan2
import bpy,bmesh
from mathutils import Vector as V
from cutline import get,clamp,interp
from coating import texture,layer

SKIN,LIME,FIELD,TILE,BRASS,EDGE,PRIMER,HONEY,FADE,SHADOW,STEEL,NICKEL,BROWN=range(13)
W=.124
H=.280


def paint(label,rgb,metal,rough):
    name='M_TJ_V35_'+label
    assert not bpy.data.materials.get(name)
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    col=tuple(((x/255.+.055)/1.055)**2.4 for x in rgb)+(1.,)
    mat.diffuse_color=col
    mat.metallic=metal
    mat.roughness=rough
    inputs=mat.node_tree.nodes['Principled BSDF'].inputs
    for k,value in [('Base Color',col),('Metallic',metal),('Roughness',rough)]:
        inputs[k].default_value=value
    # Small local variation across the side strips and folded faces.
    if label in {'Dull spacer','Upper web','Dark ring'}:
        nt=mat.node_tree
        noise=nt.nodes.new('ShaderNodeTexNoise')
        noise.name=noise.label='Fine oxide'
        noise.location=(-866,220)
        noise.inputs['Scale'].default_value=31. if label=='Upper web' else 56.
        noise.inputs['Detail'].default_value=4.
        noise.inputs['Roughness'].default_value=.63
        bias=nt.nodes.new('ShaderNodeValToRGB')
        bias.name=bias.label='Worn and clean patches'
        bias.location=(-562,183)
        ramp=bias.color_ramp
        for i,t in enumerate((.32,.681)):
            q=(.727,1.14)[i] if label!='Upper web' else (.844,1.067)[i]
            ramp.elements[i].position=t
            ramp.elements[i].color=(*(q*c for c in col[:3]),1.)
        nt.links.new(noise.outputs[0],bias.inputs[0])
        nt.links.new(bias.outputs[0],inputs['Base Color'])
    return mat


def materials():
    img=texture('TJ • V35 • Primer','V35-primer.png')
    assert tuple(img.size)==(1536,1536)
    seed=bpy.data.materials['M_TJ_V1_ChuteLiner']
    face=layer(seed,'V35','UV_V35',img,contrast=.997,rough=.69,relief=.0012,strength=.235)
    face.diffuse_color=(.386,.398,.069,1.)
    for n in face.node_tree.nodes:
        if n.label=='V35 · Coating and wear':
            assert not n.inputs[1].is_linked
            n.inputs[1].default_value=face.diffuse_color
            break
    else:raise ValueError('No primer base')
    return [face,paint('Upper web',(148,148,65),.22,.61),
        paint('Wiped paint',(189,178,95),.19,.48),
        paint('Dark bore',(50,47,38),.47,.63),
        paint('Dull spacer',(135,115,90),.57,.481),
        paint('Highlights',(183,170,146),.69,.46),
        paint('Dark ring',(93,79,57),.38,.68)]


def round35(cx,cy,width,height,r):
    """Round corners. Six samples along each side, starting at a diagonal."""
    w=width*.5
    h=height*.5
    assert 0<r<min(w,h)
    out=[]
    for i in range(4):
        # Move from the diagonal to the first tangent, then the far tangent.
        a=pi*(1.25+i*.5)
        b=a+pi*.25
        c=b+pi*.25
        def corner(j,t):
            X=(-1,1,1,-1)[j%4]*(w-r)
            Y=(-1,-1,1,1)[j%4]*(h-r)
            return (cx+X+r*cos(t),cy+Y+r*sin(t))
        lo=corner(i,b)
        hi=corner(i+1,b)
        out += [corner(i,a),corner(i,(a+b)*.5),lo,
                tuple((u+v)*.5 for u,v in zip(lo,hi)),hi,corner(i+1,(b+c)*.5)]
    return out


def face_x(u,v):
    across=1.-sqrt(max(.004,1.-.996*u*u))
    end=.073*clamp((v-.61)/.39)**2+.013*clamp((.23-v)/.23)**2
    raw=.0825*across+end*(1.-u*u)+.021*u*clamp((v-.6)/.24)
    top=interp([(.001,.406),(.007,.533),(.024,.641),(.049,.737),(.078,.814),(.119,.881),
                (.164,.933),(.215,.965),(.332,.991),(.447,1.),(.58,.994),(.614,.989),
                (.686,.966),(.754,.934),(.813,.881),(.861,.815),(.904,.731),(.945,.623),
                (.973,.506),(.989,.418),(.998,.327),(1.,.279)],v)
    t=clamp(u/max(.201,top))
    reach=.090-.016*clamp((.18-v)/.18)-.008*clamp((v-.95)/.05)
    return -6.389-raw-(reach-raw)*(1.-.26*clamp((u-.67)*5.))*t**4


class Leaf:
    def __init__(self,hand,mats):
        self.sign=1 if hand=='L' else -1
        self.ob=get('V1_ChuteOpen_'+hand)
        self.data=self.ob.data
        assert self.ob.parent.name=='TJ • Root' and self.ob.hide_render
        assert len(self.data.vertices)==714 and len(self.data.materials)==6
        assert self.ob.hide_viewport and self.data.users==1
        for mat in mats:self.data.materials.append(mat)
        self.points=[]
        self.faces=[]
        self.colour=[]
        self.smooth=[]

    def put(self,x,y,z):
        self.points.append((x,self.sign*y,z))
        return len(self.points)-1

    def green(self,u,v,lift=0.):
        return self.put(face_x(u,v)-lift,.101+W*u,2.541+H*v)

    def poly(self,ring,slot,smooth=False):
        self.faces.append(tuple(ring))
        self.colour.append(slot)
        self.smooth.append(smooth)

    def link(self,p,q,slot,smooth=False,closed=True):
        assert len(p)==len(q)
        for i in range(0 if closed else 1,len(p)):
            self.poly((p[i-1],p[i],q[i],q[i-1]),slot,smooth)

    def body(self):
        # Horizontal rows from the short bottom chord to the rounded crown.
        # A six by six patch is replaced with a turned-through opening.
        rows=[(.001,.047,.406),(.007,.029,.533),(.024,.023,.641),
              (.049,.021,.737),(.078,.020,.814),(.119,.019,.881),
              (.164,.018,.933),(.215,.017,.965),
              (.245,.016,.975),(.282,.015,.983),(.332,.014,.991),
              (.379,.014,.998),(.418,.014,.999),(.447,.014,1.),
              (.527,.014,.999),(.554,.018,.997),(.568,.043,.995),
              (.574,.095,.994),(.58,.112,.994),(.614,.13,.989),
              (.686,.143,.966),(.754,.147,.934),(.813,.151,.881),
              (.861,.154,.815),(.904,.158,.731),(.945,.163,.623),
              (.973,.169,.506),(.989,.178,.418),(.998,.192,.327),(1.,.217,.279)]
        # Refine the two tight turns. Retain exact samples either side of
        # the opening, and a short flat edge at the bottom.
        outline=[]
        for j,r in enumerate(rows):
            outline.append(r)
            if j>=len(rows)-1 or .164<=r[0]<.647:continue
            a,b,c,d=rows[max(j-1,0)],r,rows[j+1],rows[min(j+2,len(rows)-1)]
            mid=tuple((u+v)*.5625-(p+q)*.0625 for p,u,v,q in zip(a,b,c,d,strict=True))
            if b[0]<mid[0]<c[0]:outline.append(mid)
        rows=outline
        cols=(0.,.022,.097,.178,.261,.326,.368,.430,.566,.741,.820,.863,.900,.944,.970,.982,1.)
        U,T=5,next(i for i,p in enumerate(rows) if p[0]==.215)
        M=6
        frame=[]
        borders=[]
        for outside in (False,True):
            keys={}
            for j,(v,lo,hi) in enumerate(rows):
                for i,t in enumerate(cols):
                    if U<i<U+M and T<j<T+M:continue
                    u=lo+t*(hi-lo)
                    keys[i,j]=self.green(u,v,-.0038 if outside else .00084 if t>.98 else 0.)
                    if i*j==0 or (U<i<=U+M and T<j<=T+M):continue
                    trim=i>=len(cols)-2 or j in (1,len(rows)-1)
                    self.poly([keys[i-1,j-1],keys[i,j-1],keys[i,j],keys[i-1,j]],
                              SKIN if outside else (EDGE if trim else PRIMER),True)
            w,h=len(cols)-1,len(rows)-1
            borders.append([keys[i,0] for i in range(w)]+[keys[w,j] for j in range(h)]+
                           [keys[i,h] for i in range(w,0,-1)]+[keys[0,j] for j in range(h,0,-1)])
            ring=[keys[U+i,T]for i in range(M)]+[keys[U+M,T+j]for j in range(M)]+[
                  keys[U+M-i,T+M]for i in range(M)]+[keys[U,T+M-j]for j in range(M)]
            def window(width,height,radius,lift):
                return [self.green(.6+x/W,.332+y/H,lift)
                        for x,y in round35(0.,0.,width,height,radius)]
            layers=[(.056,.053,.004,.0,PRIMER),(.0542,.051,.0038,.0013,FIELD),
                    (.0529,.0496,.0034,.0022,FADE),(.0439,.0368,.003,.0022,LIME),
                    (.0425,.0354,.0029,.0014,FIELD),(.0416,.0342,.0027,.0007,BRASS)]
            if outside:
                layers=[(.048,.042,.004,-.0038,SKIN),(.0431,.036,.0032,-.0038,SKIN),
                        (.0416,.0342,.0027,-.003,EDGE)]
            for width,height,radius,lift,mat in layers:
                pts=window(width,height,radius,lift)
                self.link(ring,pts,mat,mat in (PRIMER,SKIN))
                ring=pts
            frame.append(ring)
        self.link(*borders,EDGE)
        self.link(*frame,SHADOW)

    def fit(self):
        # The outer skin has few spans. Seat tiny accents on the actual facets.
        from mathutils.bvhtree import BVHTree
        self.surface=BVHTree.FromPolygons(self.points,self.faces)
        return len(self.points)

    def seated(self,u,v,h):
        y=.101+W*u
        z=2.541+H*v
        co,_,_,_=self.surface.ray_cast((-6.63,self.sign*y,z),(1.,0.,0.),.6)
        x=co.x if co else face_x(u,v)
        return self.put(x-h,y,z)

    def press(self,u,v,w,h,r,lift,slot=STEEL,lower=-.0012,lip=BRASS):
        # A short rolled return carries the light round the corner.
        prev=None
        for delta,k,col in ((.0,lower,lip),(.0,lift-.00058,lip),
                            (.00044,lift,slot)):
            ring=[self.seated(u+x/W,v+y/H,k)for x,y in
                  round35(0.,0.,w-2*delta,h-2*delta,r-delta)]
            if prev is None:self.poly(ring,col)
            else:self.link(prev,ring,col,True)
            prev=ring
        self.poly(prev,slot)

    def stud(self,u,v,r=.0036,z=.0036,material=SHADOW):
        n=9
        # Compress in chart space where the painted return turns sharply away.
        scale=1.
        if u>.4:
            slope=(face_x(u+.003,v)-face_x(u-.003,v))/(.006*W)
            scale=max(.48,1./sqrt(1.+slope*slope))
        prev=None
        for rr,h,k in ((.98,z-.0016,BROWN),(1.,z-.00051,BROWN),
                       (.84,z,BROWN if u<.28 else STEEL),(.49,z+.00007,material)):
            ring=[self.seated(u+r*rr*scale*cos(2*i*pi/n)/W,v+r*rr*sin(2*i*pi/n)/H,h)for i in range(n)]
            if prev is None:self.poly(ring,k)
            else:self.link(prev,ring,k,True)
            prev=ring
        self.poly(prev,material)

    def band(self):
        # Follow the curve into the short bottom chord without a long cap ngon.
        t=(.078,.082,.091,.109,.119,.144,.164,.191,.215,.245,.282,.332,.379,.418,
           .447,.496,.527,.537,.544)
        prev=None
        for j,v in enumerate(t):
            w=.109-(.023 if min(j,len(t)-j-1)==0 else .006 if min(j,len(t)-j-1)==1 else 0.)
            ring=[self.seated(.145+w*s,v,z) for s,z in (
                  (-1.,-.0012),(-1.,.00245),(-.945,.00343),(.945,.00343),(1.,.00245),(1.,-.0012))]
            if prev is None:self.poly(ring,BRASS)
            else:
                for k,mat in enumerate((BRASS,BRASS,NICKEL,STEEL,BRASS,BRASS)):
                    self.poly([prev[k-1],ring[k-1],ring[k],prev[k]],mat,k==3)
            prev=ring
        self.poly(prev,BRASS)

    def web(self,upper=True):
        # The upright surface fills the visible area behind the edge. f06769
        # shows two small circles on one side. Similar far treatment is assumed.
        from mathutils.geometry import tessellate_polygon
        u=.216 if upper else .335
        y=.101+W*u
        levels=(.577,.647,.699,.761,.809,.86,.898,.932,.96,.977,.987) if upper else (
                .004,.018,.042,.069,.115,.186,.214)
        path=[(face_x(u,v)+.001,2.541+v*H) for v in levels]
        if upper:
            path.extend([(-6.4675,2.818),(-6.4705,2.815),
                         (-6.4705,2.706),(-6.469,2.70256)])
        else:
            path.extend([(-6.450,2.60092),(-6.455,2.598),(-6.455,2.549),(-6.451,2.544)])
        loops=[path]
        if upper:
            for x,v in ((-6.448,.859),(-6.4165,.691)):
                loops.append([(x+.0117*cos(i*pi/10),2.541+H*v-.0117*sin(i*pi/10))for i in range(20)])
        tri=tessellate_polygon([[V((x,z,0.))for x,z in loop]for loop in loops])
        sides=[]
        for offset in (-.0011,.0011):
            pts=[[self.put(x,y+offset,z)for x,z in loop]for loop in loops]
            points=sum(pts,[])
            for t in tri:self.poly([points[i]for i in t],HONEY if offset<0. else LIME)
            sides.append(pts)
        for k,(a,b) in enumerate(zip(*sides,strict=True)):
            self.link(a,b,FADE if not k else BRASS,smooth=k!=0)

    def return_lip(self,v):
        prev=None
        upper=v>.5
        # Narrow horizontal fold aligned to the hem of the upright.
        for j in range(21):
            u=(.131+.795*j/20 if upper else .245+.645*j/20)
            top=.0064 if upper else .0058
            ring=[self.seated(u,v+a,b) for a,b in (
                (-.004,-.001),(-.004,top-.0006),(-.002,top),(.002,top),
                (.004,top-.0006),(.004,-.001))]
            if prev is None:self.poly(ring,FIELD)
            else:
                for i in range(len(ring)):
                    self.poly((prev[i-1],ring[i-1],ring[i],prev[i]),
                              (LIME,BRASS,FADE,FADE,FADE,LIME)[i],True)
            prev=ring
        self.poly(prev,FIELD)

    def spine(self):
        # Two rows of dark marks on a distressed, warm vertical strip.
        self.band()
        self.press(.179,.270,.018,.023,.0023,.0065,BROWN,.0029,SHADOW)
        self.press(.197,.269,.012,.015,.0019,.0087,STEEL,.0055,BROWN)
        self.press(.110,.269,.013,.004,.001,.0051,BRASS,.00279,BROWN)
        self.stud(.200,.270,.0037,.0094)
        for j,v in enumerate((.111,.193,.432,.514)):
            for u in (.099,.190):
                self.stud(u,v,.00382 if j in (0,3) else .00371,.00502,STEEL if j in (0,3) else BROWN)
        self.press(.089,.408,.0389,.0045,.0012,.0079,NICKEL,.0028,STEEL)
        self.press(.043,.408,.0195,.0024,.00097,.00868,STEEL,.00704,BRASS)
        self.stud(.028,.408,.00223,.00908,BROWN)
        self.press(.119,.397,.0206,.0031,.00097,.0053,SHADOW,.0029,BRASS)
        self.stud(.336,.332,.0028,.00113)
        # Two low pads sit against the existing housing, within the hinge shadow.
        for z,d in ((.277,.0118),(.407,.014)):
            self.press(.089,z,.015,.013,.0024,.0019,SHADOW,-d,BRASS)
        for u,v in ((.902,.196),(.941,.325),(.950,.440),(.945,.538),(.92,.657),
                    (.87,.76),(.78,.851),(.62,.914),(.449,.964),(.748,.087)):
            self.stud(u,v,.00166,.00084,BROWN)
        for i in (-1,1):
            for j in (-1,1):
                self.stud(.6+.181*i,.332+.074*j,.00132,.00085,BRASS)

    def finish(self):
        m=self.data
        while m.uv_layers:m.uv_layers.remove(m.uv_layers[-1])
        m.clear_geometry()
        m.from_pydata(self.points,[],self.faces)
        for f,k,s in zip(m.polygons,self.colour,self.smooth,strict=True):
            f.material_index=k
            f.use_smooth=s
        bm=bmesh.new()
        try:
            bm.from_mesh(m)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
            assert bm.calc_volume(signed=True)>0
            bm.to_mesh(m)
        finally:bm.free()
        m.update()
        assert not m.validate()
        base=m.uv_layers.new(name='UV_Base')
        cap=m.uv_layers.new(name='UV_V11End')
        ink=m.uv_layers.new(name='UV_V35')
        offset=(1-self.sign)*.5
        for p in m.polygons:
            for k in p.loop_indices:
                x,y,z=m.vertices[m.loops[k].vertex_index].co
                u,v=(abs(y)-.101)/W,(z-2.541)/H
                base.uv[k].vector=(u,v)
                # The outside of the option carries the old V11 band as it
                # rolls around the shell. Fold and side height are estimates.
                d=.15*atan2(2.694-z,.146*(1.-.38*u))
                cap.uv[k].vector=((.24+.194*u+.48*offset)/.96,.5-d/.48)
                ink.uv[k].vector=((offset+.002+clamp(u)*.996)*.5,.001+clamp(v)*.998)
        m.uv_layers.active=base
        base.active_render=True
        m.update()
        return dict(name=self.ob.name,vertices=len(m.vertices),faces=len(m.polygons),
                    minimum_area=min(p.area for p in m.polygons),opening=1)


def apply():
    assert bpy.app.background
    mats=materials()
    out=[]
    for hand in 'LR':
        leaf=Leaf(hand,mats)
        leaf.body()
        hull=leaf.fit()
        leaf.spine()
        for upper in (True,False):
            leaf.web(upper)
            leaf.return_lip(.577 if upper else .214)
        out.append(dict(leaf.finish(),hull=hull))
    return dict(leaves=out,coat=mats[0].name,photo=['f06769','f06808','f06824','f06836'])
