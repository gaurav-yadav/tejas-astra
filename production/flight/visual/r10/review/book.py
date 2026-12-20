"""Integrated 10 review. Run in the project Python after capturing and reopening."""
from display import *
from PIL import Image, ImageChops
import evidence as E
f=Review('10 · Whole aircraft')
brake_source=REF/'Airbrakes-19/README.md'
fit='The camera is an estimate. The real light, external fit, lens and aircraft attitude vary. Compare silhouettes across views.'
gear='These are poses on the existing timeline. Gaps, wheel loading and depth remain estimates. The stills cannot prove continuous clearance.'
shade='Lighting is illustrative. The pale grey body, dull tyre, glazing and warmer metal respond differently to it. No simulator has been used.'
eye='The front layout remains as in 03. The viewing point, trim and depth are artistic choices. Side controls await better photographs.'
close='Use the Air brakes link above for the landing sequence, much closer views and a comparison of static settings on both sides.'
turn='Compare the dark seat edge and the view past the canopy. A 144° turn is an illustration. What a real pilot can see around the head box remains uncertain.'
sides=[('R','Starboard'),('L','Port')]
wanted={}
missing=[]
draft='--audit' in sys.argv or '--preview' in sys.argv
def add(group,k,label,title,note,limit,ids,lights='day',shot=None,photo=None,marks=None,start='pair',prior=None,raised=False):
    n=shot or k
    for l in lights.split():wanted[n+'-'+l+'.png']=k
    absent=[(l,n)for l in lights.split()if ('10',n+'-'+l+'.png')not in f.index.keys]
    if absent and draft:
        missing.extend(absent)
        return
    if photo and start=='pair':start='three'
    f.panel(group,k,label,title,note,limit,ids,shot=n,lights=lights,photo=photo,marks=marks,start=start)
    item=f.items[-1]
    for l,p in item['pairs'].items():
        shot0=prior or n
        version=next(v for v in ('09','06')if (v,shot0+'-'+l+'.png')in f.index.keys)
        left,a=f.pick(shot0,l,version)
        right,b=f.pick(n,l,'10')
        wa,ha=a['resolution'];wb,hb=b['resolution']
        assert abs(wa/ha-wb/hb)<.004,(k,l,wa,ha,wb,hb)
        match=dict(id=k,light=l,earlier=left['url'],current=right['url'],source_size=[wa,ha],current_size=[wb,hb])
        if raised:
            assert version=='09'
            left['label']='09 · fixed surface'
            right['label']='10 · raised study'
            p.update(pose='Frame 1  /  fixed to raised')
            match.update(angles=[0,50])
        p.update(before=left,after=right)
        f.matches.append(match)
    return item
A='First look'
for side,label in sides:
    add(A,'whole'+side,label,label+' quarter · parked',
        'Read the stance, shoulder, fin and warm ring at normal size. Use 320 px to see how little of the closed panel remains against the silhouette.',
        shade+' The smaller image checks readability only.','profile state nosegear maingear body tail wings livery finish rear',
        'day shade sunset night',start='after')
add(A,'brake','Air brake','Above the rim · starboard',
    'The earlier file had dark marks on the fuselage. The raised example has a separate curved plate and a dark opening under it. The pale insert stays on the body.',
    'The photo shows LA-5021. This is a different livery and the pose is provisional. '+close,
    'rear panels small livery state finish',shot='raisedCropR',prior='cropR',raised=True,
    photo=ref('Finish-19f/AFP-LA5021.jpg','R21 · LA-5021 • AFP',E.bounds('runR'),True,source=brake_source))
add(A,'brakeL','Closed · Port','A flush surface on the other side',
    'In L21 the port brake is closed. Compare the forward notches and paired openings with the flat treatment in 09. The strip and the red symbol remain fixed.',
    'The source is small and the camera fit approximate. Use the Air brakes viewer for the raised example and opposite-side clips.',
    'rear panels small livery state finish',shot='cropL',
    photo=ref('Finish-19f/LA5021-port.jpg','L21 · LA-5021 • port',[824,211,288,194],True,source=brake_source))
add(A,'pilot','Seat view','At the proposed eye',
    'Look through the glass, along the combiner and down to the three display areas. Only the seated artwork and labelled test graphics appear here.',
    eye,'glass interior finish state','day shade sunset night',start='after')
add(A,'flight','In flight','Clean silhouette above the wing',
    'Read the large surfaces first. Then compare the rear edge and the small dark groups beside the fin.','The gear is stowed at this inspection frame. '+shade,
    'wings tail livery body edges state profile finish','day sunset night')
for k,label,note,ids,shot in [
 ('plan','Plan','Compare both roots, narrow tips, wing breaks and the two small aft rectangles.','profile body wings edges rear panels','plan'),
 ('front','Front','Read the dark cheek openings and the canopy above the nose. Only the starboard side carries the bent projection.','profile glass cheeks body maingear nosegear','front'),
 ('back','Rear','Check the two curved shoulders above the rim and the outline below the fin. Both panels are shut.','rear tail edges finish wings','back'),
 ('belly','Underneath','Trace the lower edge of the belly covers to the intake and check both sides for exposed gear.','body cheeks nosegear maingear doors wings','belly@337')]:
    add(A,k,label,label+' · clean aircraft',note,shade,ids,'day shade sunset night'if k=='back'else 'day',shot)
for side,label in sides:
    add(A,'profile'+side,label+' profile',label+' · silhouette','Use the clean side to separate the glass, root, belly, gear and tail. Follow the outline past the pointed nose.',
        'An orthographic view of the model. The nose point and tip caps change the span of the visible outline.','profile body glass tail rear maingear nosegear livery')
B='Photographs'
for side,label in sides:
    k='run'+side
    raised=side=='R'
    shot='raisedRunR@1' if raised else 'runL@1'
    item=add(B,k,label+' · 21','LA-5021 · '+label.lower(),
        ('The photo and 10 show the raised face. The 09 comparison keeps its earlier marks.' if raised else
         'Both renders show the flush fit seen on this side. Compare the aft strip and wing overlap.')+
        ' The visible fin is still short above its foot even though the total height is close.',
        'The original scale used the opaque nose, rim and main hub separation. These are two photos of one serial. '+fit,
        'tail rear profile state panels livery nosegear maingear',shot=shot,photo=profiles.plate(k),marks=profiles.pins(k,new),prior=k+'@1',raised=raised)
    if item:profiles.check(k,f.pick(shot,'day','10')[1])
add(B,'bank','M · Port','LA-5018 · over the port wing',
    'Follow the fin foot and curved rear hatch. The flag helps locate the much smaller dark openings below the fairing.',
    fit,'wings tail edges rear finish panels',photo=ref('Finish-19/MoD-LA5018-first.jpg','M · MoD • LA-5018',[0,0,4000,2668],True))
add(B,'p21','P21 · Right','LA-5020 · looking down on the starboard wing',
    'The rear panel is oblique here. Read its location relative to the wing, exhaust and tail, then compare the opposite bank.',
    'The alignment drifts at the vent and roundel. '+fit,'wings body edges tail rear small profile',shot='p21@337',
    photo=ref('Finish-19e/MoD-LA5020.jpg','P21 · MoD • LA-5020',[1050,100,2200,2100],True))
add(B,'hal','H · Apron','LA-5018 · parked',
    'The earlier fin adjustment is in both renders. Check the height above the rear fairing, the main hub and the light strip below the roundel.',
    fit,'body profile tail small nosegear maingear',photo=ref('Finish-19/HAL-LA5018.jpg','H · HAL • LA-5018',[0,400,2304,840],True))
for k,title in [('nw','NW · Runway'),('pf','PF · Climb')]:
    snippet='The main wheels read low on the parked model.' if k=='nw'else 'This view puts the main wheels closer. The suspension is unloaded.'
    add(B,k,title,title,snippet+' The two readings do not justify a tyre or overall height change.',
        'A nose and rim fit. The undercarriage and upper outline remained separate tests. '+fit,'profile nosegear maingear doors tail',
        photo=ref('Gear-17/'+('NW_0384.jpg' if k=='nw'else 'PF_0417.jpg'),title,read(EV/'P5-r04/registration.json')['views'][k]['source_crop'],True))
for k,n,source,label,note,ids in [
 ('event','event','event','D · High rear','Check the diagonal leading edge of the fin against the wing sweep.','wings edges tail profile'),
 ('v02','v02@337','v02','V02 · Clean','Compare the upper outline, belly and location of the casing behind the cockpit.','body profile wings rear glass'),
 ('v08tanks','v08tanks','v08','V08 · Root','The grille sits on the body above the wing. The shoulder still runs forward a little far in this view.','cheeks wings glass small tanks'),
 ('v09','v09','v09','V09 · Panel','Count four paired rows above the wing line and two front tabs on the panel. Watch the contrast change near the rim.','rear panels finish wings small')]:
    add(B,k,label,label,note,fit,ids,shot=n,photo=guide_plate(source))
add(B,'nightPair','U · Night','LA-5025 · night on the apron','Compare the bright and shaded sides of the nose, tank tops, glass and dark shoulder.',
    'The real apron has coloured light and a different background. '+shade,'livery glass finish state tanks','night',photo=evening_plate('ramp25','U · IAF • LA-5025'))

C='Rear surfaces'
for side,label in sides:
    add(C,'plate'+side,label+' · seam',label+' · flush panel',
        'Compare 09 and 10 at the same position, then try grazing and opposite lights. The old short lines and dark marks give way to an actual opening behind each row.',
        'Some reflections now show through the holes. The seam is a little more prominent. '+close,
        'rear panels small finish body','day rake reverse')
    add(C,'rearJoin'+side,label+' · strip',label+' · aft strip and wing edge',
        'Follow the curved body down to the pale strip and the thin projecting wing edge. The red symbol and strip stay fixed in the revised file.',
        fit,'rear livery panels wings small',shot='rearJoin'+side+'@337')
    add(C,'engine'+side,label+' · metal',label+' · behind the wing',
        'Compare the warm rim with the duller upper metal. Check the outer brake outline where a broad highlight moves across the skin.',shade,
        'rear finish small livery','day sunset night')
    add(C,'rearHi'+side,label+' · quarter',label+' · upper rear quarter',
        'Follow the upper shoulder to the metal band. The closed brake should follow the side of the fairing without changing the fin silhouette.',
        shade,'wings tail rear panels profile finish',shot='rearHi'+side+'@337')
    add(C,'rise'+side,label+' · fin',label+' · fixed crown',
        'Check the cap above the serial, the narrow leading stripe and the dark rudder boundary. The crown is unchanged from 09.',
        'The standing height and the visible height above the fairing are separate questions. Keep the stance and crown together in any follow-up.',
        'tail small livery rear panels edges','day rake reverse sunset night',shot='rise'+side+'@337')
    for pose in ['373','397','421']:
        lights='day' if pose=='397' else 'day sunset'
        if (side,pose) in [('L','373'),('R','421')]: lights+=' rake'
        add(C,'rise'+side+pose,label+' · '+pose,label+' · rudder at '+pose,
            'Look for bright background showing through the return and for the thin line maintained at the upper and lower ends.',
            'The new air brakes stay closed. The rudder uses an inherited frame. '+shade,
            'tail edges motion panels',lights,'rise'+side+'@'+pose)
for key,title in [('tailAxis','Exhaust axis'),('tailRoof','High rear')]:
    add(C,key,title,title+' · closed',
        'Check both shoulders together. Use Air brakes to compare these closed shapes with the raised pair in the same camera.',
        'The camera intentionally exposes each side equally. '+close,'rear tail body panels finish edges')
for n in (373,397,421):
    add(C,'back'+str(n),'Rear · '+str(n),'Across the tail · '+str(n),
        'Use the adjacent three rear views to inspect the narrow rudder return, paired upper surfaces and the two wing edges.',
        'These poses were inherited. They illustrate the existing animation only.','tail rear edges wings motion',shot='back@'+str(n))
D='Shoulders and wings'
for side,label in sides:
    for stem,tag,description,ids,lights,frame in [
      ('shoulder','root','The wing turns below the rear of the glass. Look for the grille on the fuselage and the adjacent slot above the wing surface.','cheeks wings body glass panels small','day',''),
      ('beak','cheek','The pale strip sits below the rescue arrow. Its position relative to the roundel is retained from 09.','livery body small finish','day rake reverse','@337'),
      ('lips','intake','Check how much of the dark opening survives the shadow from the shoulder. The lower intake crease stays angular.','body cheeks finish','day shade',''),
      ('fullWing','wing','Follow the wing sweep past the body, breaks and tip. Compare the opposite side from the same height.','wings profile edges panels livery','day','@337'),
      ('tipLight','tip','The small passive lens is a subdued part of the thin cap at this viewing distance.','wings small edges state','day','@337'),
      ('under','underside','Check the closed body slots and the landing gear covers between the wings. Compare the corresponding optional tank view.','wings doors body nosegear maingear panels','day','@337')]:
        add(D,stem+side,label+' · '+tag,label+' · '+tag,description,
            'The root position and extent remain visual estimates. Read the V08 reference alongside these obliques.' if stem=='shoulder'else shade,
            ids,lights,stem+side+frame)
    for tag in ['373','421']:
        add(D,'edge'+side+tag,label+' · '+tag,label+' · wing edge at '+tag,
            'Compare the changing wing edge, narrow breaks and shadow beneath the fixed rear surface.',
            'These stills show the two existing extremes on the review timeline. They give no real travel limits.',
            'wings edges state panels motion',shot='edge'+side+'@'+tag)
F='Tanks'
for side,label in sides:
    add(F,'tanks'+side,label,label+' · parked pair','Check the tank tops, shoulder, lower clearance and visible part of the main wheel. Compare the clean quarter view.',
      'The optional pair represents one visual configuration. Apparent contact and tank length vary with viewing angle.','state tanks finish profile maingear','day shade')
    add(F,'tankUnder'+side,label+' · lower',label+' · below the wing','Look for the gap between each tank, lower fuselage and closed body slot. Compare the same clean angle.',
      'The curved upper transition remains estimated. The game fitting has not been tested.','tanks body doors state wings',shot='tankUnder'+side+'@337')
for k,title,note,shot in [
 ('tankFlight','In flight','Read the larger lower silhouette against the clean airborne view.','tankFlight'),
 ('tankPlan','Plan','Check the caps beyond both leading edges and the unchanged wing plan.','tankPlan@337'),
 ('tankV02','V02 · Broadside','The nearer tank and wing hide most of the opposite side. Check the depth behind the nose.','tankV02@337')]:
    add(F,k,title,title+' · optional pair',note,fit,'profile wings tanks state body',shot=shot,photo=guide_plate('v02')if k=='tankV02'else None)
G='On the ground'
for n,tag in [(1,'Parked'),(601,'Returned')]:
    add(G,'stance'if n==1 else 'return',tag,tag+' · frame '+str(n),
        'The doubled front contact and the two main wheels should read against the floor. Inspect both ends of the original timeline.',
        gear,'nosegear maingear doors state profile motion',shot='stance'if n==1 else 'stance@601')
for side,label in sides:
    add(G,'main'+side,label+' · hub',label+' · main wheel and attached cover',
        'Compare the thin hub lip, dark tyre and the small attached cover. The adjacent slot stays on the body.',
        gear,'maingear finish doors livery')
    add(G,'track'+side,label+' · tyre',label+' · main contact',
        'Look at the tyre where the tread reaches the ground. The photographic stance is sensitive to load and focal length.',
        gear,'maingear finish state')
for name,key in [('Nose pair','nose'),('Nose · left','noseL')]:
    add(G,key,name,name+' · parked',
        'Check the two tyres and the front cover, then look up to the stepped recess. The approved nose shape and positions stay unchanged.',
        gear,'nosegear doors finish small')
for n,state in [(145,'On'),(169,'Off')]:
    add(G,'lamp'+str(n),'Lamps · '+state.lower(),'Nose lamps · '+state.lower(),
        'Compare the faces of the two lenses in daylight and at night. They share the inherited lamp state.',
        'This is a visible material response in Blender. There is no live aircraft system behind it.',
        'state motion nosegear finish small','day night','nose@'+str(n))

H='Gear travel'
states=[(241,565,'Extended'),(274,532,'First part'),(289,517,'Midway'),(306,500,'Near shut'),(337,469,'Stowed')]
for side,label in sides:
    for a,b,word in states:
        for frame in [a,b]:
            tag=str(frame);sense='raising'if frame==a else 'lowering'
            note='Follow the main wheels aft and into the body while the nose pair moves forward. The adjacent frame on this page samples the return at the same stage.'
            if a==306:note='The small dark gap above the main cover also appears on the return. Compare the next closure at 337 with this frame in both lights.'
            if a==337:note='Check the retracted outline, then compare it with the opposite direction at the same stage.'
            add(H,'down'+side+tag,label+' · '+tag,word+' · '+label.lower()+' · '+sense,note,gear,
                'motion doors nosegear maingear state profile','day shade' if frame in (274,306,337) else 'day','down'+side+'@'+tag)
for side,label in sides:
    for frame in (241,274,532,289,517,306,500):
        tag=str(frame)
        add('Main wells','well'+side+tag,label+' · '+tag,label+' main well · '+tag,
            'Check the dark body recess and the smaller attached cover as the tyre rises or descends. The narrow opening is strongest just before closure.',
            gear,'motion doors maingear panels finish',shot='well'+side+'@'+tag)
for a,b,word in states[:4]:
    for frame in [a,b]:
        tag=str(frame)
        add('Nose well','nose'+tag,word+' · '+tag,'Nose opening · '+tag,
            'Look for the front pair moving together and the two stepped openings remaining distinct from the adjacent body. The original approved assembly is retained.',
            gear,'nosegear doors motion body',shot='frontWell@'+tag)
J='Inside'
add(J,'levelEye','Level gaze','The forward sightline',
    'Follow the horizon between the upper supports. Check the contrast of the static markings in four lighting conditions.',eye,'glass interior finish','day shade sunset night','level-eye')
for key,title,desc in [
    ('leftEye','Left','the frame above the grip'),
    ('rightEye','Right','the keypad and the outer dial edges'),
    ('upperEye','Up','the combiner and the underside of the brow'),
    ('lowerEye','Down','the lower display edges and grip')]:
    add(J,key,title,'Eye offset · '+title.lower(),
        'Check '+desc+'. The test offsets are 55 mm sideways or 28 mm vertically on the model.',
        eye,'interior glass','day shade')
for side,label in sides:
    add(J,'turn'+side,label+' turn','Over the '+label.lower()+' shoulder',
        'Compare how much of the horizon the seat hides. Look at the belt crossing the shoulder. Change the light to separate dark trim and reflections.',turn,
        'interior glass finish','day shade sunset night','turn-'+side)
    add(J,'canopy'+side,label+' · closed',label+' · closed glass',
        'Check the seats of the front pane and rear arch, then follow the sill for a double edge or a bright leak.',
        eye,'interior glass panels')
    add(J,'arch'+side,label+' · raised',label+' · raised glass',
        'Inspect the rear arc, dark edge around the clear panel and vacant seat at frame 73.',
        'The inherited open gap appears large in comparison with the walkaround. Actual opening travel and the hidden pivot remain uncertain.',
        'interior glass motion state','day shade','arch'+side+'@73')
add(J,'openSeat','Empty seat','Belt drape and head box','Look for the layered edges, subdued wear, separate straps and dark gap behind the back support.',
    'The vacant seat is an interpretation of the installed proportions. The grip base and resting positions of the belts remain estimates.','interior glass finish','day shade sunset night')
add(J,'grip','Grip','Grip and inner trim','Check the clearance to the lower edge of the panel and the difference between rubber and adjacent metal.',eye,'interior finish small','day shade')
cards={}
for state,title,description in [
 ('level','Level','245 KT and zero vertical speed'),
 ('climb','Climb','286 KT and +1500 FT/MIN'),
 ('descent','Descent','312 KT and −1000 FT/MIN'),
 ('zero','Zero','a valid zero on both sides'),
 ('lost','Unavailable','unavailable data with the stale digits and needles gone'),
 ('restored','Restored','268 KT and +500 FT/MIN with a single restored pointer on the right')]:
    if not all((f.base/'cards'/(l+'.json')).is_file()for l in ('day','shade'))and draft:continue
    f.panel('Test cards',state,title,title+' · synthetic readings',
        'Check for '+description+'. The centre stays unavailable. Change from day to shade at the same point in the seat.',
        'Only the level presentation is stored on the front panel. The other settings are temporary stills from the offline test. No live aircraft data is connected.',
        'interior glass finish state',card=state,lights='day shade')
    for light in ['day','shade']:
        prev=variant('08')/'cards'
        a=read(prev/(light+'.json'));b=read(f.base/'cards'/(light+'.json'))
        for key in a.keys()-{'sha256','file','images'}:assert a[key]==b[key],(key,state,light)
        prior=a['images'][state]
        current=b['images'][state]
        assert a['sha256']==study_sha('06') and prior['sha256']==digest(prev/prior['file'])
        assert prior['cards']==current['cards'] and prior['labels']==current['labels']
        with Image.open(prev/prior['file']) as old, Image.open(f.base/'cards'/current['file']) as now:
            assert old.size==now.size and old.mode==now.mode
            changes=ImageChops.difference(old,now).getbbox(alpha_only=False)
        cards[state+'-'+light]=dict(source=prior['sha256'],current=current['sha256'],
            same_file=prior['sha256']==current['sha256'],same_pixels=changes is None,
            changed_region=changes,artwork=prior['cards'])
if draft:
    f.verify()
    if '--preview' in sys.argv:
        f.finish('Work in progress. These verified views are available while the remaining checks run.')
    print('Collected',len(f.items),'pages.',len(f.matches),'compared. Waiting on',len(missing),'renders and',12-len(cards),'test states.')
    print('Covered by planned jobs',len(wanted))
    raise SystemExit

# Ensure every displayed r10 still is from the saved study. Cross-check
# evidence paths in both pages so that an orphan capture cannot stand in for a view.
brakes=read(f.base/'brakes/pictures.json')
assert brakes['sha256']==f.meta['digest']
merged=set((f.base/k).resolve()for k in f.evidence)
merged.update((f.base/'brakes'/k).resolve()for k in brakes['art'])
ret=read(f.base/'return/pictures.json')
assert ret['sha256']==f.meta['digest']
merged.update((f.base/'return'/k).resolve()for k in ret['art'])
local={p.resolve()for v in ['v09','v10','cards'] for p in (f.base/v).glob('*.png')}
assert not local-merged,sorted(q.name for q in local-merged)
assert len(cards)==12
(f.base/'card-comparison.json').write_text(json.dumps(dict(sha256=f.meta['digest'],compared_with=study_sha('06'),checks=cards,
    note='The earlier 08 card inspection used the 06 study. Camera, lighting, card hashes and labels are identical across the two versions. Each record checks the file hash and decoded pixel differences separately.'),indent=1)+'\n')
f.finish('All views after the change are from the selected 10. Earlier controls use 09 when available and 06 for views from the lighting and return studies. The two raised comparisons declare the extra angle. Other pairs use matching stored poses, viewpoints and lighting. Render dimensions, sampling and the fields present in earlier records vary. The 320 px mode checks readability only. Game LODs remain untested.')
print('Matched',len(f.matches),'control pairs over',len(f.by_group),'areas')
