"""Refine exposed shadows on the main covers and hubs within the old clearances.
The coat, shapes and relief are artistic. Do not alter the wheels or their paths.
"""
# Make all three open linings face the visible cavity. Their positions and
# apertures are preserved. The right well arrived with mirrored walls and
# the other two had their ceiling faces pointing away from the opening.
for n in ('FrontWell','Main_LWell','Main_RWell'):
    d=ob(n).data
    assert d.polygons[-1].loop_total>140
    if n=='Main_RWell':d.flip_normals()
    d.polygons[-1].flip()
    d.update()
    assert d.polygons[-1].normal.z<-.99
record('doors','Aligned lining normals on the three open wells. No change to cutouts, wheel centres or tracks.')
finish('WellRelief','697881',.53,.105)
finish('HubReturn','69727a',.342,.52)
finish('InsertMetal','999c9d',.46,.34)
finish('HubShade','555c62',.478,.34)
for sg,end in sides:
    art=Art(collection(7 if sg>0 else 8),'Accents')
    # Existing shell is a complete plate. Pull down the centre of its two
    # visible fields, with the border and adjoining support contacts retained.
    plate=ob('MainDoorInset'+end)
    m=plate.data
    assert len(m.vertices)==690 and len(m.polygons)==688
    inset=len(m.materials);m.materials.append(mat('WellRelief'))
    for i in range(345):
        j,k=divmod(i,23)
        w=mix(min(abs(j-7)*.65,j*.66,(14-j)*.66))*mix(min(k,22-k)*.53)
        m.vertices[i+345].co.z-=.0055*w
    for p in m.polygons[308:616]:
        j,k=divmod(p.index-308,22)
        if j in (0,6,7,13) or k in (0,21):p.material_index=inset
    m.update()
    # A light roll breaks up the flat rim of the old dark cap. These parts use
    # the existing carrier's parent matrix. No additional tracks are added.
    def carry(o,parent):
        o.parent=parent.parent
        o.matrix_parent_inverse=parent.matrix_parent_inverse.copy()
        o.matrix_basis=parent.matrix_basis.copy()
        return o
    support=ob('MainInnerCap'+end)
    support.data.bevel_depth=.093
    support.data.materials[0]=mat('HubShade')
    mid=support.data.splines[0].points[0].co.xyz
    def disc(name,levels,c):
        a=art.tube(name+end,[(V((mid.x,y*sg,mid.z)),r)for y,r in levels],c,32)
        return carry(a,support)
    disc('MainHubLip',[(1.065,.093),(1.071,.105),(1.083,.108),(1.111,.108),(1.115,.098)],'InsertMetal')
    disc('MainHubInner',[(1.057,.05),(1.06,.081),(1.067,.087)],'HubReturn')
    disc('MainHubButton',[(1.054,.037),(1.058,.044),(1.065,.048)],'InsertMetal')
    disc('MainHubShoulder',[(1.14,.095),(1.145,.106),(1.161,.106),(1.172,.094)],'HubReturn')
    # Small contrasting centre inside the existing exterior rim. It rolls
    # with the tyre. Retain a dark circular break beneath the raised centre.
    centre=ob('Main'+end+'Centre')
    p=centre.data.vertices
    y=max(sg*v.co.y for v in p)
    group=[v.co for v in p if sg*v.co.y>y-.0001]
    origin=sum(group,V())/len(group)
    def outer(name,levels,c):
        a=art.tube(name+end,[(V((origin.x,(y+delta)*sg,origin.z)),r)for delta,r in levels],c,36)
        return carry(a,centre)
    outer('MainOuterRecess',[(-.006,.072),(.001,.072),(.002,.067)],'HubShade')
    outer('MainOuterBoss',[(.014,.034),(.018,.032),(.02,.022)],'InsertMetal')
    # Shallow metal returns on the exposed part of each dark leg.
    cuff=ob('Cuff'+end)
    left,right=[sum([v.co for v in cuff.data.vertices[k:k+16]],V())/16 for k in (0,16)]
    if left.z>right.z:left,right=right,left
    for j,(loc,c) in enumerate([(.118,'InsertMetal'),(.168,'HubReturn'),(.651,'InsertMetal')]):
        a=art.tube('MainCuffCatch'+str(j)+end,[(left.lerp(right,loc+t),r)for t,r in [(-.013,.074),(-.009,.078),(.003,.078),(.006,.074)]],c,20)
        carry(a,cuff)
record('maingear','Differentiated the recessed inner hubs and rim highlights on both sides. Reused original wheel and support parents unchanged. Preserved tyre size and stance.')
record('doors','Added two shallow inner fields to both existing moving covers. Kept the outer contour, digits and door action.')
