"""Surface study of the two visible brake pockets, with stationary details.

See f05347, f05350 for a pale box with an irregular row of fasteners behind
the long glint, highlights along the canted strokes below it, a short yellow
wrap and the broken dark and pale lines across the foot. The occluded ends,
tiny heads, far side and depth are inferred. All offsets are in the art mesh's
left local axis and do not specify the real installation.
"""
import bpy
import bmesh
from mathutils import Vector as V
from nose_leg import Relief,slab
from brake_shaft import metal

BED,COAT,BRIGHT,SILVER,HOSE,DULL,TAPE,SPOT,CAST,MARK=range(10)
def palette():
    return [
        metal('Alcove',(.392,.439,.427),.536,.18,.058),
        metal('CoolGrey',(.349,.396,.380),.498,.239,.064),
        metal('BrightEdge',(.639,.622,.545),.246,.66,.108),
        metal('Tube',(.476,.476,.431),.361,.665,.166),
        metal('Cord',(.023,.028,.030),.595,.055,.103),
        metal('SeatShade',(.097,.108,.103),.48,.264,.189),
        metal('Wheat',(.696,.516,.115),.45,.16,.157),
        metal('Green',(.016,.191,.155),.462,.19,.163),
        metal('GreyCast',(.193,.210,.188),.388,.39,.114),
        metal('Roll',(.281,.313,.302),.42,.51,.086),
    ]


def casts(obj,paints):
    # Reduce visual weight of the flat oblongs behind the diagonal.
    # Taper the lid near the forward edge and subdue the two small pads.
    g=obj.data
    assert len(g.vertices)==600 and g.users==1
    base=len(g.materials)
    assert base==7
    for k in (BED,COAT,MARK,DULL,CAST):g.materials.append(paints[k])
    for start,scale,d in ((400,.666,-.003),(416,.901,-.002)):
        row=list(g.vertices)[start:start+16]
        c=sum((v.co for v in row),V())/16
        for v in row:
            v.co.xy=(c+scale*(v.co-c)).xy
            v.co.z+=d
    lid=list(g.vertices)[200:208]
    c=sum((v.co for v in lid),V())/8
    for v in lid:
        v.co=c+(v.co-c)*.86+V((0,-.003,-.007))
    for p in g.polygons:
        index=min(p.vertices)
        if 400<=index<432:p.material_index=base+(2 if index<416 else 4)
        elif 160<=index<192:p.material_index=base
        elif 192<=index<208:p.material_index=base+1
        elif 272<=index<320:p.material_index=base+2
        elif 384<=index<400:p.material_index=base+2
        elif 536<=index<552:p.material_index=base+4
    g.update()


def ease_stroke(obj,sign,paints):
    # Refine the bends in the earlier low-poly dark trace.
    g=obj.data
    assert len(g.vertices)==58 and g.users==1
    base=len(g.materials)
    g.materials.append(paints[DULL])
    g.materials.append(paints[MARK])
    bm=bmesh.new()
    try:
        bm.from_mesh(g)
        row=list(bm.verts)
        for index in (1,4):
            a=index*8
            for j in range(8):
                v=row[a+j]
                v.co.x+=sign*(.002 if index==1 else .005)
                v.co.y-=.002
            # Soften abrupt cross-section changes by adding an offset ring.
            d=V((sign*.001,-.002,.0015)) if index==1 else V((-sign*.0007,.004,.0013))
            points=[]
            for j in range(8):
                v=row[a+j]
                e=bm.edges.get((v,row[a+j+8]))
                p=bmesh.utils.edge_split(e,v,.45)[1]
                p.co+=d
                points.append(p)
            for j,p in enumerate(points):
                nxt=points[(j+1)%8]
                f,=set(p.link_faces)&set(nxt.link_faces)
                bmesh.utils.face_split(f,p,nxt)
        for v in row[16:24]:
            v.co+=V((-sign*.005,.013,.002))
        for v in row[24:32]:
            v.co+=V((-sign*.002,-.027,.006))
        for v in row[:8]+row[48:56]:
            for f in v.link_faces:f.material_index=base
        for v in row[8:16]:
            for f in v.link_faces:
                if f.material_index<base:f.material_index=base+1
        bm.normal_update()
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        bm.to_mesh(g)
        g.update()
    finally:bm.free()
    assert not g.validate()


def art():
    part=Relief()
    def button(at,d,r,shade=CAST,spot=DULL,n=8):
        c=V(at)
        u=V(d).normalized()
        profile=[(-.59,.78,DULL),(-.20,.98,shade),(.09,1.,shade),(.22,.86,shade),
                 (.26,.63,MARK),(.23,.50,spot),(.12,.43,spot)]
        part.sweep([c+u*t*r for t,b,k in profile],[b*r for t,b,k in profile],
                   [k for t,b,k in profile[:-1]],n,fixed=u)
    def cord(path,r,skin,steps=8):
        part.sweep(path,[r]*len(path),skin,steps)
    def joined(a,b,pairs,steps=10):
        a=V(a);b=V(b)
        part.sweep([a.lerp(b,t)for t,r,j in pairs],[r for t,r,j in pairs],
                   [j for t,r,j in pairs[:-1]],steps)
    def cuff(a,b,width,shade=SILVER,ratio=.66):
        joined(a,b,[(0,width*ratio,DULL),(.076,width,shade),(.218,width,SILVER),
               (.327,width,shade),(.832,width,shade),(.90,width,BRIGHT),(1,width*ratio,shade)],8)

    # Round return at the aft wall. Keep it in shadow against the brighter silver.
    button((-.161,.685,-.119),(0,0,1),.0368,CAST,HOSE,20)
    button((-.161,.685,-.113),(0,0,1),.0178,DULL,HOSE,14)
    for x,y in [(-.192,.679),(-.175,.715),(-.143,.714),(-.129,.687),(-.151,.655)]:
        button((x,y,-.115),(0,0,1),.0046,MARK,DULL)
    # Short pale bent stroke on the inboard side with dark sleeving.
    cord([(-.107,.682,-.101),(-.136,.678,-.092),(-.159,.663,-.084),
          (-.179,.640,-.084),(-.185,.613,-.082),(-.177,.569,-.077),
          (-.160,.524,-.072),(-.154,.494,-.070),(-.142,.479,-.073),
          (-.124,.470,-.087)],.0044,[DULL,SILVER,SILVER,BRIGHT,HOSE,HOSE,HOSE,SILVER,CAST])
    cuff((-.178,.630,-.084),(-.184,.607,-.081),.0068,MARK)
    cuff((-.161,.525,-.072),(-.155,.505,-.071),.0068,SILVER)

    # Bridge the high edge of the original cast seat. Uneven collars
    # and the short masked section catch light below the raised panel.
    cord([(-.088,.721,-.109),(-.084,.709,-.096),(-.082,.673,-.090),
          (-.080,.628,-.089),(-.076,.576,-.083),(-.079,.543,-.078),
          (-.080,.511,-.078),(-.082,.492,-.078),(-.096,.462,-.080),
          (-.120,.443,-.082),(-.139,.434,-.081),(-.154,.413,-.087),
          (-.154,.390,-.096),(-.148,.389,-.119)],.0048,
          [CAST,SILVER,HOSE,HOSE,BRIGHT,SILVER,SILVER,MARK,BRIGHT,TAPE,MARK,SILVER,COAT],10)
    for a,b,r,k in [((-.080,.636,-.089),(-.080,.615,-.087),.007,CAST),
                    ((-.078,.548,-.079),(-.080,.531,-.078),.0067,MARK),
                    ((-.081,.515,-.078),(-.082,.493,-.078),.009,BRIGHT),
                    ((-.095,.464,-.080),(-.105,.455,-.081),.0067,SILVER),
                    ((-.146,.427,-.085),(-.151,.419,-.086),.006,BRIGHT)]:
        cuff(a,b,r,k)
    # Small cast island, pin and narrow angular shadow.
    slab(part,(-.071,.492,-.105),(-.107,.483,-.085),.011,.010,CAST,.003)
    button((-.086,.487,-.089),(.54,-.07,.83),.011,MARK,DULL)
    button((-.133,.575,-.101),(0,0,1),.008,MARK,DULL)
    button((-.107,.680,-.099),(0,0,1),.0069,SILVER,COAT)

    # A contrasting curved run resting on the side of the two existing ribs.
    cord([(.013,.727,-.110),(.026,.705,-.102),(.032,.682,-.102),
          (.030,.644,-.099),(.023,.609,-.097),(.016,.559,-.090),
          (.008,.507,-.086),(.008,.479,-.084),(.014,.447,-.087),
          (.016,.424,-.090),(.018,.413,-.091),(.020,.404,-.094),
          (.021,.399,-.098),(.021,.395,-.105),(.021,.394,-.118)],.0054,
          [SILVER,HOSE,HOSE,MARK,HOSE,HOSE,HOSE,SILVER,HOSE,HOSE,
           SILVER,BRIGHT,MARK,CAST])
    # The original vertical turn vanished behind the horizontal length
    # from the broadside camera. A visible shoulder meets the painted seat.
    button((.021,.394,-.110),(0,0,1),.012,COAT,HOSE,12)
    cuff((.020,.403,-.095),(.021,.395,-.108),.0085,MARK,.74)
    cuff((.016,.427,-.089),(.017,.416,-.091),.0064,SILVER)
    for a,b,r,k in [((.031,.685,-.102),(.031,.666,-.100),.0078,TAPE),
                    ((.027,.631,-.098),(.024,.613,-.097),.0089,SILVER),
                    ((.014,.545,-.090),(.012,.530,-.088),.0067,SPOT),
                    ((.008,.504,-.086),(.009,.486,-.085),.0093,BRIGHT),
                    ((.014,.444,-.087),(.015,.435,-.088),.0067,TAPE)]:cuff(a,b,r,k)
    slab(part,(.030,.481,-.119),(.009,.481,-.085),.008,.008,COAT,.002)
    button((.020,.481,-.093),(0,0,1),.0061,BRIGHT,DULL)
    for x,y,z in ((.113,.394,-.1158),(.099,.622,-.1378),
                  (.055,.394,-.1115),(.041,.621,-.1335)):
        button((x,y,z),(0,0,1),.0092,MARK,DULL,10)
    cuff((.113,.402,-.106),(.110,.414,-.104),.0066,SILVER)
    cuff((.092,.587,-.119),(.097,.599,-.122),.0062,MARK)
    cuff((.081,.516,-.107),(.083,.533,-.109),.0053,DULL)
    cuff((.051,.490,-.104),(.047,.502,-.105),.0058,SILVER)
    cuff((.036,.550,-.110),(.036,.562,-.112),.0054,CAST)
    # Foot and paired dimples give the receding lid a less planar edge.
    for x,y in ((-.099,.284),(.065,.284),(-.099,.221),(.065,.221)):
        button((x,y,-.0939),(0,0,1),.005,MARK,DULL)
    slab(part,(-.062,.295,-.094),(.027,.295,-.094),.005,.003,MARK,.0018)
    # Ring shoulders and subdued catches across the cast base.
    for x in [-.085,-.067,.010]:
        cuff((x-.005,.731,-.106),(x+.005,.731,-.106),.0268,MARK,.72)
    button((.012,.731,-.106),(1,0,0),.0183,SILVER,CAST,12)
    button((.029,.731,-.106),(1,0,0),.0148,MARK,HOSE,8)
    # Flat fasteners around the perimeter and two folded tab shoes.
    for x,y,z in [(.084,.152,-.068),(-.121,.152,-.068),(.065,.394,-.111),
                  (-.119,.394,-.111),(.018,.622,-.134),(-.087,.621,-.134),
                  (.049,.726,-.138),(-.126,.720,-.139)]:
        button((x,y,z),(0,0,1),.0056,MARK,DULL)
    return part


def apply():
    scene=bpy.context.scene
    assert scene.frame_current==1
    paints=palette()
    sidecoat=metal('WornSide',(.467,.507,.493),.537,.186,.044)
    def replace(obj,i,mat):
        slot=obj.material_slots[i]
        assert 'Brake' in slot.material.name
        slot.material=mat
    replace(scene.objects['SM_TJ_Body'],3,paints[BED])
    replace(scene.objects['SM_TJ_Body'],4,sidecoat)
    created={}
    for side,sign in (('L',1),('R',-1)):
        axis=scene.objects['REF_TJ_AirBrakeAxis_'+side]
        lining=scene.objects['SM_TJ_AirBrakeLining_'+side]
        assert lining.parent==axis
        casts(lining,paints)
        ease_stroke(scene.objects['SM_TJ_V1_BrakeLine_'+side],sign,paints)
        replace(scene.objects['SM_TJ_V1_BrakeSide_'+side],2,sidecoat)
        part=art()
        if sign<0:
            for p in part.points:p.x*=-1
            part.faces=[(tuple(reversed(f)),k,smooth) for f,k,smooth in part.faces]
        key='SM_TJ_V5_Recess_'+side
        created[key]=part.attach(key,axis,axis,lining.users_collection[0],paints)
    return dict(added=created,adjusted=['Body']+[k+'_'+s for s in 'LR' for k in ('AirBrakeLining','V1_BrakeLine','V1_BrakeSide')],
                source=['f05347','f05350'],scope='Visual traces on fixed recess only')
