"""Assemble the 09 review from stored captures. Run at the project root."""
from profile_delta import *
from atlas import *
sys.path.insert(0,str(root/'production/flight/visual/r07'))
from compare import guide_plate,evening_plate
f=Atlas('09','09 · Fin and front strips')
f.meta.update(before='Visual 06',after='Visual 09',sources=f.local(REF/'Finish-19f/README.md'))
f.index.scan('06',f.base/'v06',study_sha('06'))
sides=[('R','Starboard'),('L','Port')]
a,b,c,d,e,g,h='Runway','Fin','Moving edge','Front strips','Photographs','Whole aircraft','Unchanged areas'
eye='The point of view and sightlines are visual choices. The model contains test graphics. The preferred front panel and early side consoles are unchanged.'
tail='The height gain is an artwork choice constrained by the published envelope. The real wheel loading, fit and fin dimensions remain unknown.'
move='A held frame of the original review motion. Check the narrow bright or dark wedge close to the pivot. No physical travel or timing is specified.'
fit='Angle, lens, pitch and external fit differ. Judge the direction of the change across several photographs. No photograph supplies a physical dimension.'
lit='Light direction, balance and background are studio choices. The camera, light and frame are matched across the two model versions.'
def insert(area,k,name,title,note,limit,ids,l='day',shot=None,photo=None,**kw):
    f.panel(area,k,name,title,note,limit,ids,lights=l,shot=shot,photo=photo,earlier='06',**kw)
for s,side in sides:
    k='run'+s
    for source in ('06','09'):
        p,rec,dig=f.index.keys[source,k+'@1-day.png']
        assert read(p)['near_registration']==digest(profiles.near/'registration.json')
        profiles.check(k,rec['recipe'])
    ph='AFP · R21' if s=='R' else 'L21'
    note=('The apparent crown shortage above the rear foot falls from 31 to 23 px. The strip is about 1 px high relative to the roundel. The raised air brake in the photo is missing in both builds.' if s=='R' else 'The apparent crown shortage falls from 27 to 21 px. The forward strip comes level with the photographic offset from the roundel to within 1 px. The horizontal offset remains.')
    insert(a,k,ph,side+' · LA-5021',note,
      'These are offsets in the original reading grid. The nose, rim and hub separation set the camera. The main wheels sit low. The two views share a serial. '+('The external fit and loaded stance differ.' if s=='R' else 'The image credit and date are uncertain.'),
      'profile tail body livery small nosegear maingear state',shot=k+'@1',photo=profiles.plate(k),marks=profiles.pins(k,new),start='three')
    f.items[-1]['earlier_marks']=profiles.pins(k,old)
for s,side in sides:
    insert(b,'rise'+s,side,side+' · crown and gap',
        'Compare the top of the fin against the fixed aft fairing. Look at the thin line above the rear face, the leading insert and the flag. Try both directions of grazing light, then low sun and night.',tail,
        'tail panels livery finish small rear','day rake reverse sunset night','rise'+s+'@337')
for fr in [373,397,421]:
    for s,side in sides:
        lights='day' if fr==397 else 'day sunset'
        if (s,fr)in [('L',373),('R',421)]:lights+=' rake'
        insert(c,'rise'+s+str(fr),side+' · '+str(fr),side+' · panel at frame '+str(fr),
            'The new return sits behind the break. Inspect the former strip of sky, the upper corner below the cap and the lower corner above the rounded fairing.',move,'tail rear edges motion panels',lights,'rise'+s+'@'+str(fr))
    insert(c,'back'+str(fr),'Aft · '+str(fr),'From directly behind · '+str(fr),'Look up the fin to the crown, then check the unchanged trailing edges at the same pose.',move,'motion tail edges wings rear',shot='back@'+str(fr))
for s,side in sides:
    insert(d,'beak'+s,side,side+' · below the roundel',
        'Follow the cream strip along the lower surface. Its narrow border should remain visible without cutting through a stencil or lifting away from the skin. Check each grazing direction.',
        'The roundel and nearby panels are unchanged. The insert moved down at its existing lengthwise location. The angle of the nose and the painted details still differ from LA-5021.',
        'body panels small livery finish','day rake reverse','beak'+s+'@337')
reg=read(EV/'P5-r04/registration.json')['views']
insert(e,'hal','H · Apron','LA-5018 · port apron','Judge the upper silhouette and the space below the roundel against a second serial. Check whether the pale insert approaches the belly line.',fit,'body nosegear maingear profile tail small livery',photo=ref('Finish-19/HAL-LA5018.jpg','H · HAL • LA-5018',[0,400,2304,840],True))
for k,name,note in [('nw','NW · Runway','The parked wheels and the fin give opposing cues. Hold the stance until there is a stronger camera match.'),('pf','PF · Climb','The wheels are unloaded. Compare the crown with the base of the fin rather than using the wheels as a vertical scale.')]:
    insert(e,k,name,name,note,fit,'profile tail nosegear maingear body',photo=ref('Gear-17/'+('NW_0384.jpg' if k=='nw' else 'PF_0417.jpg'),name,reg[k]['source_crop'],True))
insert(e,'v02','V02 · Clean','Port in flight','Compare the new upper outline and the front insert against the airborne profile. The underside has a different external fit.',fit,'tail profile body glass',shot='v02@337',photo=guide_plate('v02'))
insert(e,'tankV02','V02 · Tanks','Same angle with the optional pair','Look above the tanks at the upper tail and the new height of the pale strip under the nose.',fit,'tail profile tanks state',shot='tankV02@337',photo=guide_plate('v02'))
insert(e,'event','D · Rear','High rear quarter','Follow the slope from the crown to the leading edge. The glint varies with the camera and light.',fit,'tail rear panels wings',photo=guide_plate('event'))
insert(e,'v08tanks','V08 · Root','The shoulder behind the cockpit','The vent still sits on the body. Follow the wing to its forward end under the rear cockpit frame. The shoulder can run a little long in this view.','The fit drifts at the canopy and intake. The visible tank changes the depth below the wing. No root change was made.','tanks wings glass cheeks small',photo=guide_plate('v08'))
insert(e,'p21','P · Bank','LA-5020 · starboard bank','Check the rear silhouette against the bright sky, then follow the ventilation marks behind the wing. Their panel remains fixed in 09.',fit,'wings edges tail rear small profile',shot='p21@337',photo=ref('Finish-19e/MoD-LA5020.jpg','P · MoD • LA-5020',[1050,100,2200,2100],True))
insert(e,'bank','M · Bank','LA-5018 · port bank','Compare the sky line and the rear outline against the wing. Keep the painted markings subordinate to the silhouette.',fit,'wings edges tail rear livery',photo=ref('Finish-19/MoD-LA5018.jpg','M · MoD • LA-5018',[0,0,4000,2668],True))
insert(e,'nightPair','U · Ramp','LA-5025 at low light','Check how far the pale strip below the roundel sits above the lower edge. The tanks stay visible in both renders.',fit+' Illumination is illustrative.','tanks tail livery small state','night',photo=evening_plate('ramp25','U · Indian Air Force • LA-5025'))
for s,side in sides:
    for prefix,head,ids,note,lights,pose in (
       ('whole','Parked','profile livery state finish nosegear maingear','Look at the tail against the sky and under the nose near the rescue marking. Toggle 320 px to check whether either change dominates the aircraft.','day sunset night',''),
       ('tanks','With tanks','tanks body state profile','The additional mass under the wing changes the balance. Compare the same clean angle on the adjacent page.','day',''),
       ('profile','Side','profile nosegear maingear','Check stance against the long edge of the wing and the clearance under the forward strip.','day',''),
       ('rearHi','Rear quarter','tail wings rear','Read the fin against the leading and trailing edges of the delta.','day','@337'),
       ('fullWing','High quarter','tail wings edges','Check that the upper wing, shoulder and tail form a single silhouette.','day','@337')):
        insert(g,prefix+s,side+' · '+head.lower(),side+' · '+head,note,lit,ids,lights,prefix+s+pose)
for k,title,note,ids,L,t in [
    ('flight','In flight','Check the new silhouette against bright and dark backgrounds.','profile wings tail state','day sunset night',''),
    ('tankFlight','In flight with tanks','Check for any change of the clean upper surfaces with the paired tanks visible.','tanks state wings tail','day',''),
    ('front','Front','Follow the outline above the canopy and both shoulders.','profile glass wings cheeks','day',''),
    ('back','Rear','Check the fin, wings and metal mouth from behind.','rear tail edges','day sunset night',''),
    ('plan','Plan','The leading edges, wing root and body grilles stay fixed. Compare the clearances near the top of the fin.','body wings tail profile','day',''),
    ('belly','Belly','Look at the closed door covers and the unchanged intake shoulders.','doors nosegear maingear cheeks','day','@337')]:
    insert(g,k,title,title,note,lit,ids,L,k+t)
for s,side in sides:
    for k,title,groups,note,fr in [
      ('shoulder','Shoulder','cheeks wings small glass','Check the forward shoulder, vent and canopy against the unchanged front panel.', ''),
      ('rearJoin','Aft marks','rear panels finish','The dark marks remain fixed on this skin. The missing air brake is a separate follow-up to the three corrections here.','@337'),
      ('main','Main wheel','maingear doors','Look at the pale rim, paint and tyre where the cover crosses the wheel.',''),
      ('well','Main well','maingear doors motion','Check the exposed middle pose. No change to the return movement.','@289'),
      ('down','Near closure','doors maingear nosegear motion','The dark edge of the door is still apparent before full closure.','@306')]:
        insert(h,k+s,side+' · '+title.lower(),side+' · '+title,note,lit,groups,shot=k+s+fr)
for k,title,note,ids,fr in [
 ('pilot','Front panel','Check the selected layout and both static readings against the forward view.','interior glass finish',''),
 ('openSeat','Open canopy','Inspect the empty harness, rear rise and canopy rim from outside.','glass interior motion',''),
 ('nose','Nose wheels','The tyres, lamps and approaching doors have not moved.','nosegear small doors',''),
 ('noseL','Port nose','Compare the nose pair and lamp face in profile.','nosegear small',''),
 ('frontWell','Nose opening','The twin nose wheels return into the pair of cutouts. Check both narrow leaves.','doors nosegear motion','@289'),
 ('stance','Back on the ground','The last saved pose returns to ground contact. The nose and main wheels are unchanged.','state maingear nosegear profile','@601')]:
    insert(h,k,title,title,note,eye if k in ('pilot','openSeat') else lit,ids,shot=k+fr)
def recipe(url):return read(f.base/f.evidence[url]['recipe'])['photos'][Path(url).name]['recipe']
for m in f.matches:
    x,y=recipe(m['earlier']),recipe(m['current'])
    keys=set(x)&set(y)-{'samples','resolution'}
    diff={k:(x[k],y[k])for k in keys if x[k]!=y[k]}
    assert not diff,(m['id'],diff)
    m.update(compared=sorted(keys),missing_in_one_record=sorted(set(x)^set(y)))
assert set(f.evidence)==set(f.local(p)for v in ['v06','v09'] for p in (f.base/v).glob('*.png')) | {u for u in f.evidence if u.startswith('..')}
f.write()
# Previous and current landmarks occupy different pixels in the three-way view.
page=f.base/'review.html'
src=page.read_text()
oldline='const [x,y]=kind===\'reference\'?[rx,ry]:[ax,ay];'
assert src.count(oldline)==1
src=src.replace(oldline,"const [x,y]=kind==='reference'?[rx,ry]:kind==='before'&&item.earlier_marks?item.earlier_marks[i].slice(3):[ax,ay];")
src=src.replace("img.onerror=()=>{by('alert').textContent='Missing comparison file '+source.url};", """img.onerror=()=>{
 if(kind==='reference'&&item.reference?.url===source.url){
    item.reference=null;go(item.id,light,'pair');by('alert').textContent='The source photo is available on the research Mac. Showing both Blender studies.';
 }else by('alert').textContent='Missing comparison file '+source.url
};""")
page.write_text(src)
m=f.base/'pictures.json'
info=read(m)
info['page']=digest(page)
info['note']='06 against 09. Shared camera and light fields are verified per pair. Some older 06 captures did not record lamp colour. Sampling and resolution can differ at the same aspect. R21 and L21 have separate landmarks for each file. Read the camera limitations before interpreting offsets.'
m.write_text(json.dumps(info,indent=1)+'\n')
