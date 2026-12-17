"""Optional nonfunctional cosmetic pair. Collection checkbox controls both views.
All forms are fictitious visual approximations. No fittings, interfaces or animation.
"""
OPT=bpy.data.collections.new('10  |  Tank pair')
bpy.data.collections['01  •  Tejas Mk1'].children.link(OPT)
OPT['Use']='Enable the collection in the Outliner. Disable to restore the clean exterior.'
OPT['Study']='Aviation Wall 02, 04, 05, 06, 08, 10, 18 and 19. End treatment and contours provisional.'
tank=Art(OPT,'Tank')
# Use the complete paint finish without any of the airframe masks.
m=mat('Satin').copy()
m.name='M_TJ_TankGrey';m.diffuse_color=colour('77848a')
m.node_tree.nodes['Color'].outputs[0].default_value=m.diffuse_color
finish('TankCap','374857',.337,.13)
finish('TankJoin','65757b',.51)
finish('TankMark','344249',.54)
finish('TankAccent','9c635b',.5)
artist('tanks.py',tank)
shell=tank.items[0]
for p in list(shell.data.polygons)[-2:]:p.use_smooth=False
shell.data.update()
update()
# Short contact blends serve only to join the two projected silhouettes. They
# are intentionally spare and do not depict any separate hardware.
offset=1.877;zc=1.170
rows=[]
for x,w,lower in [(-2.443,.011,.274),(-2.365,.042,.302),(-2.238,.063,.31),(-1.862,.075,.317),(-1.266,.081,.318),(-.754,.073,.319),(-.525,.056,.322),(-.431,.035,.33),(-.389,.01,.331)]:
    top=surf(ob('Wing_L'),(x,offset,0),(0,0,1)).z-zc+.028
    low=lower-.036
    mid=(top+low)*.5
    sweep=.392*mix((x+1.266)/.88)-.254*mix((-x-1.76)/.69)
    rows.append([(x+sweep*(.74*(z-low)/(top-low)-.21),y*w,z)for y,z in [(1.87,low),(1.19,low+.084),(.71,mid),(.926,top-.081),(1.2,top),(0,top+.004),(-1.2,top),(-.926,top-.081),(-.71,mid),(-1.19,low+.084),(-1.87,low),(0,low-.022)]])
tank.ring('TankBlend',rows,'Satin',True)
# Sparse face marks follow the actual finished curvature. The mirrored masks
# are a new graphic simplification of V08, never sampled camera pixels.
vs=[];fs=[];idx=[]
for sign in (1,-1):
    def patch(points,index):
        b=len(vs)
        for x,z in points:
            p=surf(shell,(x,sign*.8,z),(0,-sign,0));p.y+=sign*.00145
            vs.append(tuple(p))
        fs.append(tuple(range(b,len(vs)))[::-sign]);idx.append(index)
    for x in [-1.259,-.034,1.096]:
        patch([(x+u,-.116+z)for u,z in [(-.013,.046),(-.013,-.012),(-.031,-.012),(0,-.052),(.031,-.012),(.013,-.012),(.013,.046)]],0)
    for x in (-.73,1.15):
        for z,w in [(.15,.125),(.136,.153),(.122,.107)]:
            patch([(x-w*.5,z),(x+w*.5,z),(x+w*.5,z+.006),(x-w*.5,z+.006)],1)
tank.mesh('TankGraphic',vs,fs,['TankMark','TankAccent'],indices=idx)
for a in list(tank.items):
    a.name+='_L'
    a.location=(0,offset,zc)
    b=a.copy()
    OPT.objects.link(b)
    b.name=a.name[:-2]+'_R'
    b.location=(0,-offset,zc)
    assert b.data==a.data
record('tanks','One optional left/right pair shares editable shell, upper-blend and graphic meshes. Darker rounded tips, a near-straight middle and gently raised tails. Clean is the default.')
