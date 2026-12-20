"""A visual comparison of static poses, with optional crops in the exact video frames.
Run at the project root. Use --proof to check the early photographs in scratch only.
"""
from display import *
import evidence as E
import spacing

f=Review('10 · Air brakes',brakes=True)
proof='--proof'in sys.argv
if proof:
    f.base=ROOT/'.research/mac-visual-r10/brakes'
    f.base.mkdir(exist_ok=True)
    f.meta.update(blend=f.local(variant('10')/f.doc['file']),sources=f.local(REF/'Airbrakes-19/README.md'))
art=variant('10')
log=REF/'Airbrakes-19/README.md'
same='Both images use the same camera, light and parked frame. The 50° view is an illustration. It does not set an operational angle.'
interior='The depth, dark liner, narrow lower edge and diagonal highlight are estimates from partly shadowed views. No claim about the concealed equipment.'
video='One continuous pass with an unreadable serial. The camera approximates pitch on a stationary model. Wheel loading, perspective, external fit and field of view can differ.'
apron='The serial is LA-5021. The model wears fictional LA-5097 markings. Equipment, lens, light and the load on the wheels differ.'
sides=[('R','Starboard'),('L','Port')]
def upper(stem):return stem[0].upper()+stem[1:]
def paired(group,k,name,title,note,limit,stem,photo=None,lights='day',mark=None,
        start=None,first=None,last=None,detail=None):
    # Each entry uses one file and a fixed view. The only variable in a pair is
    # the manual opening angle, in the same disposable Blender setup.
    closed=first or stem
    open_=last or 'raised'+upper(stem)
    if mark:
        per=E.pins(mark,50)
    else:per=None
    f.panel(group,k,name,title,note,limit,shot=open_,lights=lights,photo=photo,marks=per,
        start=start or ('reference' if photo else 'pair'))
    item=f.items[-1]
    if mark:
        item['earlier_marks']=E.pins(mark,0)
        assert digest(photo['file'])==E.lens(mark)['photo_sha256']
    if detail:item['detail']=detail
    titlemap={0:'Closed',24:'Part open',50:'Raised'}
    for light,p in item['pairs'].items():
        x,a=f.pick(closed,light,'10')
        y,b=f.pick(open_,light,'10')
        if mark:
            E.check(mark,a);E.check(mark,b)
        low,high=[int(r['air_brakes']) for r in [a,b]]
        assert low!=high
        names=[titlemap[low],titlemap[high]]
        for im,pos,word in zip((x,y),(low,high),names):
            im.update(label=word+' · '+str(pos)+'°')
        p.update(before=x,after=y,first=names[0],last=names[1],pose='Frame '+str(b['frame'])+'  /  '+str(low)+'° and '+str(high)+'°')
        f.matches.append(dict(id=k,light=light,earlier=x['url'],current=y['url'],angles=[low,high]))

def detail(k):
    x,y,w,h=E.bounds(k)
    u,v=E.picks[k]
    x0=max(0,u-x-101)
    y0=max(0,v-y-65)
    assert x0+195<w and y0+124<h
    return [x0/w,y0/h,195/w,124/h]

crop=ref('Finish-19f/AFP-LA5021.jpg','R21 · AFP • LA-5021',E.bounds('runR'),True,source=log)
paired('Runway','r21','AFP · Direct sun','The raised panel on LA-5021',
   'Look for the curve of the rear edge, four pairs of holes, the two small steps and light spots in the shadow. Switch to All three to see what changes at the same camera.',
   'The original camera fit gives a rear corner about 15 px low. A second plausible fit puts it 18 px high in the 960 px crop. Neither used the brake. '+apron,
   'sunCropR',crop,mark='runR',detail=[.383,.221,.451,.545])
paired('Runway','studio','Soft light','Read the edge against the fin fairing',
   'The same view under softer light separates the pale diagonal from the dark lining. The red symbol and lower light strip stay on the body.',
   interior,'cropR',crop,mark='runR',detail=[.383,.221,.451,.545])
for k,stamp,title,comment in [
 ('pass18','18.8','The pale face','The lifted rear corner stands above the strip. The two main wheels nearly overlap.'),
 ('pass19','19.4','The side silhouette','Read the tab against the point where the rear fairing meets the wing. The two dark rows start to turn away from the camera.'),
 ('pass20','20.0','Turning away','The light on the panel narrows. A dark opening remains under the edge even where the holes disappear.'),
 ('pass21','21.4','The dark wedge','The rear edge is nearly end-on. Follow the wedge above the bright side strip. The model fin also falls lower in the frame.'),
 ('pass22','22.4','Looking into the recess','The far wing and the metallic rim appear around the dark recess. A thin silver reflection is still visible under the face.')]:
    q=E.lens(k)
    photo=ref('Airbrakes-19/'+q['file'],'A · Ankit Meena • '+stamp+' s',q['crop_xywh'],True,source=log)
    controls=('The bank hides the main wheels. Estimated wing corners replace the hub separation in this fit.' if k=='pass22'
       else 'The opaque nose, rim and difference between the main hubs set the camera. The upper corner and canopy were held out.')
    paired('Landing short',k,stamp+' s',stamp+' s · '+title,comment+' Use Tail crop to enlarge the same part of both pictures.',
        controls+' '+video,k,photo,mark=k,detail=detail(k))
if '--landing' in sys.argv:
    f.finish('First seven comparisons on the selected 10. Shared views differ only in the static angle. Linked photo assets are local.')
    page=f.base/'review.html'
    text=page.read_text().replace('../review.html">Whole aircraft','../v10/plan-day.png">Plan view').replace('../review.md#air-brake-evidence">Findings','../brief.md">Brief')
    page.write_text(text)
    doc=f.base/'pictures.json'
    data=read(doc);data['page']=digest(page)
    doc.write_text(json.dumps(data,indent=1)+'\n')
    raise SystemExit
if proof:
    f.finish('Local proof of the first seven photo pairs.')
    raise SystemExit

paired('Runway','ani','ANI · 7:00.68','Raised with the nose down',
    'The plate and bright diagonal sit immediately ahead of the exhaust. Compare the dark wedge in the ANI frame with the previous runway photo.',
    'A different view of the same serial, possibly from the same roll. No measured camera alignment. '+interior,
    'broadR',ref('Airbrakes-19/ANI-420.680.png','B · ANI News • LA-5021',[369,238,582,477],source=log))
paired('Runway','dubai','Dubai · Port','A second view from the port side',
    'Look for the separated edge and the highlight that crosses the dark opening. The face darkens as it turns away.',
    'The warm light, low resolution and changing viewpoint obscure the attachments. Serial unresolved. The model pose is held at the same 50° in both lighting sets.',
    'lateL',ref('Airbrakes-19/Dubai-11843.png','C · Dubai • 6:34.77',[533,326,514,340],source=log),lights='day sunset')
paired('Runway','l21','L21 · Port','The same serial with the panel flush',
    'Use Closed to compare the shallow seam beside the fairing. Then switch to Raised and look at the exposed rim. Only the closed state is supported by this photograph. The overlay uses that state.',
    'The source is much smaller than R21. Its date and credit remain unresolved. Treat the raised illustration here as a counterfactual.',
    'cropL',ref('Finish-19f/LA5021-port.jpg','L21 · LA-5021 • closed',[824,211,288,194],True,source=log),start='reference',first='raisedCropL',last='cropL')
for side,label in sides:
    k='run'+side
    title='LA-5021 · '+label.lower()
    for stem in (k,'raised'+upper(k)):
        profiles.check(k,f.pick(stem+'@1','day','10')[1])
    paired('Full aircraft',k,label+' · 21',title,
        'Use the full silhouette first. The tail and stance limit a local fit. The 09 crown, rudder edge and lower cheek strip remain in both states.',
        apron+(' The original shows the raised pose.' if side=='R'else ' The original shows the closed pose.'),
        k+'@1',profiles.plate(k),start='three',first=('raisedRunL@1' if side=='L' else None),last=('runL@1' if side=='L'else None))
    f.items[-1]['marks']=profiles.pins(k,new)
    paired('Full aircraft','full'+side,label+' · apron',label+' · from ahead',
       'Compare how much of the panel remains visible above the rear shoulder at ordinary viewing distance. Try 320 px before enlarging it.',same,'whole'+side)
    paired('Full aircraft','quarter'+side,label+' · high',label+' · from behind',
       'The closed plates follow the curved shoulders beside the fairing. In the raised example, check where the two tips fall against the fin and delta.',
       'The original gear-up frame 337 is used only to expose both rear quarters. The panel setting is independent of that frame.','rearHi'+side+'@337')
paired('Full aircraft','aft','Aft','Both panels from behind','The two plates should clear the fairing without crowding the outline of the fin or the rim.',same,'back')

for side,label in sides:
    paired('Both sides','plate'+side,label+' · face',label+' · plate and opening',
        'The close pair of middle rows and the short tabs travel with the curved face. Try the wipe and the two low lights to check whether a printed edge remains.',
        same,'plate'+side,lights='day rake reverse')
    paired('Both sides','broad'+side,label+' · side',label+' · near profile',
        'Look at the edge of the fairing, the red symbol and the strip. The two tabs close into their own steps.',
        'A slight oblique view for reading the silhouette. The two shoulder cutouts are an artistic interpretation of the visible outlines.',
        'broad'+side)
    paired('Both sides','ports'+side,label+' · holes',label+' · spacing and thickness',
        'The outer rows have more clearance. Some openings pick up a light reflection from the mass behind the face. Check for dark marks left on the aircraft after it lifts.',
        'These apertures are modelled. Their exact radii, the lower lip and their apparent spacing under projection are estimates.',
        'ports'+side)
    paired('Both sides','glance'+side,label+' · forward',label+' · looking back along the body',
        'Follow the perimeter and look through the plate at the surfaces behind the eight openings. The recess stays darker than the outer skin.',
        interior,'glanceAft'+side)
    paired('Both sides','late'+side,label+' · rear',label+' · looking into the opening',
        'The end-on face narrows to an edge and reveals the pale diagonal in the shaded opening. The far side of the airframe is hidden.',
        interior,'late'+side)
    paired('Part open','start'+side,label+' · 0 to 24°',label+' · first illustration',
        'Watch the narrow dark wedge along the rear of the plate. Both forward tabs begin to separate in the same view.',
        'These are unkeyed static settings. The intermediate view gives no time, rate, opening sequence or aerodynamic effect.',
        'plate'+side,last='partPlate'+side)
    paired('Part open','end'+side,label+' · 24 to 50°',label+' · second illustration',
        'Follow the highlight beneath the moving skin to the deeper recess. Use Wipe to check for a stationary duplicate plate.',
        interior,'plate'+side,first='partPlate'+side)
paired('Across the tail','axis','Straight back','Above the metal rim',
   'In rear view, the two openings should remain separate from each other and from the spine. Both plates keep their curvature.',
   'The equal heights are a deliberate visual choice. Neither the inner skin colour nor symmetry in a particular aircraft state is measured.',
   'tailAxis',lights='day sunset')
paired('Across the tail','roof','High rear','Either side of the fairing',
   'Compare the four pairs of slots with the edge-on profile, then check how the front corners turn into the skin.',
   interior,'tailRoof')
# Return to the original M, P21 and V09 cameras. In these comparisons the
# earlier and current states are two versions, both closed.
for k,name,stem,source,title,limit in [
 ('M','Port · M','bank',ref('Finish-19/MoD-LA5018-first.jpg','M · MoD • LA-5018',[2825,1150,507,394],True,source=log),
    'LA-5018 · port in a bank','The plate is compressed along the fuselage in this bank. A strong curve at the front and rear is visible in the photograph.'),
 ('P','Starboard · P21','p21@337',ref('Finish-19e/MoD-LA5020.jpg','P21 · MoD • LA-5020',[1574,1526,455,410],True,source=log),
    'LA-5020 · starboard in a bank','The rear edge and the marks are foreshortened. The outline is more useful than individual hole widths.'),
 ('V','Starboard · V09','v09',ref('AviationWall/AW_00-39.jpg','V09 · Aviation Wall • 00:39',[1550,604,900,560],True,source=ROOT/'Tejas-Mk1-photo-guide.html'),
    'V09 · fuselage level','A green cast and soft focus affect the edges. The two outward rows are easier to distinguish than their actual size.')]:
    shot='detail'+k+('@337' if k!='V'else '')
    marks,old_marks=spacing.pins(k)
    f.panel('Closed in photos','match'+k,name,title,
        'Use Landmarks to compare the lower aft corner and the light strip. The strip lies farther aft relative to that corner in both models. Also compare the closer central rows and two steps on 10.',
        limit+' The lens and pose are estimates. Alignment was held fixed across the edits.',
        shot=shot,photo=source,earlier='09',marks=marks,start='three')
    item=f.items[-1]
    item['earlier_marks']=old_marks
    p=item['pairs']['day']
    p.update(first='Visual 09',last='Visual 10',pose='Both closed  /  frame '+str(f.recipe(p['after']['url'])['frame']))
    r=f.recipe(p['after']['url']);whole=f.pick(stem,'day','10')[1]
    for key in ['frame','type','transform','light','sun','lamps','world','look','background']:
        assert r[key]==whole[key],(k,key)
    label,full,box,multiple=r['source_inset']
    assert box==source['crop'] and abs(whole['span']*box[2]/full[2]-r['span'])<1.e-5
    x,y,w,h=full;u,v,a,b=box
    sx=(whole['shift'][0]*w+u+a*.5-x-w*.5)/a
    sy=(whole['shift'][1]*w+y+h*.5-v-b*.5)/a
    assert max(abs(p-q)for p,q in zip((sx,sy),r['shift']))<1.e-5

spacing.write(f)
f.finish('10 in static hand-chosen settings. The paired render recipes differ only in air_brakes, except for the three closed comparisons across versions. Hard and soft lighting are separate studies. Video fits hold out the brake. The photos remain in local reference folders.')
