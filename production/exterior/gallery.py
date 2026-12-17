"""Build a local, dependency-free review. Relative links keep the whole project portable."""
from pathlib import Path
import sys,json,hashlib,zipfile
from PIL import Image
from plates import root,evidence
rev=sys.argv[1]
assert rev.startswith('P5-r') and int(rev[4:])>=3 and len(rev)==6
ev=root/'production/evidence'/rev
study=json.loads((ev/'study.json').read_text())
snapshot=root/'production'/('Tejas-'+rev+'.blend')
if snapshot.is_file():
    model_hash=hashlib.sha256(snapshot.read_bytes()).hexdigest()
else:
    with zipfile.ZipFile(root/'production/history/retired-builds.zip') as archive:
        model_hash=hashlib.sha256(archive.read('production/'+snapshot.name)).hexdigest()
assert model_hash==study['sha256']
def file(k):return k+'.png'
def pair(k,caption):return [caption,file('new_'+k),file('opt_'+k)]
hero=[pair('parked_001','On the ramp'),pair('highCross_337','Rear quarter'),
      pair('taxi_001','Taxi close-up'),pair('bankQ_337','Upper wing'),
      pair('bottomQ_337','Belly'),pair('chase_337','Chase'),pair('front_001','Head-on'),pair('qL_001','Port')]
# All comparisons use a fixed studio view and the same frame on the two files.
slide=[
 ('v08_001','Shoulder in profile','Read the near-vertical cheek edge, raised grille and thinner sill. The grille sits on the body. The long shadow below it is a separate feature.'),
 ('v09_001','Rear wing junction','The rear ledge reaches the metal collar. The stripe and the dark pairs sit above it. The rear edge sits lower while the front root still reaches under the glass.'),
 ('v06_001','Front quarter','Follow the rim from the high lip to the lower return. A narrow dark line separates the new divider from the body.'),
 ('front_001','Head-on outline','Compare the fall across the span and the angle of the dark projection. The nose wheels and main stance are unchanged.'),
 ('sideX_001','Starboard profile','Check the fine extension, change of slope behind the canopy and the level of the trailing edge against the rim.'),
 ('portX_001','Port profile','Both sides share the revised aft level. Only one bent projection crosses the screen.'),
 ('plan_337','Upper plan','The span and clipped tips are held. Look for the short extension of the fixed wing ledge at the collar.'),
 ('qR_001','Parked right','The changes are deliberately local. Read the whole silhouette against the original, including the stance.'),
 ('qL_001','Parked left','Check the opposite shoulder, tail markings and the seat through the glass.'),
 ('bottomQ_337','Belly','The large lower breaks and digits stay attached to the existing covers.'),
 ('halfR_001','Right grille and root','The narrow return below the grille is easiest to see at an angle. The sharpest part of the root still catches a bright line.'),
 ('halfL_001','Left grille and root','The bar pattern follows the raised body here too. Exact symmetry of the fine detail is an estimate.'),
 ('lipRight_001','Right opening','Check the dark internal surface and the softened lower return under the wing.'),
 ('lipLeft_001','Left opening','Watch the opposite outer curve and inside daylight gap. The lower wedge is an interpretation.'),
 ('skyGlass_001','Closed glass','The reduced trim, flatter sill and seated dorsal details leave more room for reflections.'),
 ('open_073','Open glass','The moving canopy keeps its previous action. Look at the exposed edge, side pads and empty headrest.'),
 ('highSeat_073','Empty cockpit','The recess gains layered textile folds, edge piping, rear deck lips and a blank coaming glint. Hidden shapes are artistic estimates.'),
 ('noseEnd_001','Nose outline','The small extension, pale tabs and banded elbow add separate highlights against the sky.'),
 ('finEnd_337','Fin head','The short cap accents read independently of the registration and flash.'),
 ('aftLow_337','Aft silhouette','Compare the upper overhang, shaded collar and new fixed root connection.'),
 ('straight_337','Rim and lining','The centre stays dark. Light catches the uneven edge and warm inner wall under identical illumination.'),
 ('tread_145','Left main wheel','A recessed boss and narrow rings break up the outer face. Wheel size and axis are retained.'),
 ('treadR_145','Right main wheel','The matching hub moves with the existing tyre. The cover face above it has a shallower inner relief.'),
 ('chase_337','Chase outline','Read the trailing edge and collar together at a normal exterior-view distance.'),
 ('event_337','D · High rear quarter','The camera follows the LA-5022 photograph. Check the rear connection and how much of the shoulder shows above the wing.'),
 ('smallQ_337','Reduced image','Judge the largest outlines first. Small lettering and lens colours will drop out at this size.')]
before=[[lab,file('old_'+k),file('new_'+k),hint]for k,lab,hint in slide]
if rev=='P5-r04':
    for desc,filename in [('Front','opt_v05_001.png'),('Quarter','opt_v06_001.png'),('Close','opt_tankClose_241.png')]:
        before.append(['Tank join · '+desc,'../P5-r03/'+filename,filename,'The P5-r03 hold concerned the broad vertical face above the tank. The new shorter transition uses the same shell positions. The shape is an exterior estimate.'])
def pose(label,keys,frames,notes):
    return [label,notes,[[f]+[file(k+'_%03d'%f)for k in keys]for f in frames]]
groups=[
 pose('Gear up',['pathL','pathR'],[241,265,289,313,337],'Port and starboard. The front pair rises forward. The main wheels fold aft and inward. The marked covers travel with their legs.'),
 pose('Gear down',['pathL','pathR'],[469,493,517,541,565],'Reverse study. Watch for a separate body slot and a travelling cover on each side.'),
 pose('Tanks and gear',['opt_pathL','opt_pathR'],[241,289,337],'The optional shells mask some of the mechanism from the side. Compare both lower quarters at the three poses.'),
 pose('Canopy',['glassL','glassR'],[25,37,49,61,73],'Port and starboard. Check the fine rim against the fixed windscreen and the empty cockpit as it opens.'),
 pose('Moving edges',['panelL','panelR'],[349,361,373,385,397,409,421,433,445],'The old rotations follow the adjusted rest positions. Track the inboard seam and the outer boundary through both directions.'),
 pose('Fin',['fin'],[349,361,373,385,397,409,421,433,445],'The original fin action is retained. Look for the stable upper joint and registration.'),
 pose('Door gap',['mainOpp','main'],[304,312],'The last narrow dark sliver changes width as the separate covers close. These are intermediate poses.'),
 pose('Nose openings',['nosePlan'],[241,289,337],'The two stepped apertures, central passage and front wheel pair keep the previous positions.'),
 pose('Wheel contact',['contact'],[1,193,205,217,589,601],'Check the ground shadow, unloading and return. Frame 601 returns to the parked contact.'),
 pose('Lamps',['lightFace'],[145,169],'The retained bright and dark appearance states. The illuminated treatment is provisional.'),
 pose('Steering',['steer'],[157,181],'The front pair turns as one assembly. The poses are visual proposals.')]
stills=[s.split('|')for s in [
'clean_337|Airborne','shade_337|In shade','parked_001|Starboard','parkedL_001|Port','broad_001|Right profile','opposite_001|Left profile',
'frontview_001|Ground stance','tail_337|Rear','bank_337|Bank','sweep_337|Aft quarter','plan_337|Plan','under_337|Underside',
'grazingL_337|Port in low light','grazingR_337|Starboard in low light','finL_337|Left markings','finR_337|Right markings',
'cheekL_001|Left shoulder','cheekR_001|Right shoulder','skyGlass_001|Bright glass','darkGlass_001|Dark glass',
'open_073|Open canopy','new_highSeat_073|Seat and trim','new_deck_073|Coaming','new_canopyAft_001|Rear glazing',
'aft_337|Exit','new_rimCheck_337|Opposite rim','new_noseEnd_001|Nose','new_finEnd_337|Fin cap',
'coverQ_241|Right plate','reverseQ_241|Left plate','digits_241|Both numbers','gearRoll_145|Rolling hub',
'transfer_289|Travelling mark','transfer_337|Closed mark','opt_tankClose_241|Tank shell','opt_smallQ_337|Reduced with pair',
'flat_qR_001|Neutral shape','flat_halfL_001|Neutral shoulder','flat_lipRight_001|Neutral opening','mip_001|Reduced profile']]
stills=[[title,file(k)]for k,title in stills]
payload=dict(rev=rev,hero=hero,photo=evidence(ev),slide=before,poses=groups,stills=stills)
def paths(a):
    if isinstance(a,str):
        if a.endswith(('.png','.jpg')):yield a
    elif isinstance(a,dict):
        for v in a.values():yield from paths(v)
    elif isinstance(a,list):
        for v in a:yield from paths(v)
target=ev/'review.html'
if '--draft'in sys.argv:target=root/'.research/exterior-17/review-draft.html'
else:
    for f in sorted(set(paths(payload))):
        item=(ev/f).resolve()
        assert item.is_relative_to(root) and item.exists(),f
    for label,first,second,*other in hero+before:
        with Image.open(ev/first) as a, Image.open(ev/second) as b:
            assert a.size==b.size,(label,a.size,b.size)
    for item in payload['photo']:
        w,h=item['box'][2:]
        for f in item['renders'].values():
            with Image.open(ev/f)as a:assert abs(a.width/w-a.height/h)<.01,(f,w,h)
template=Path(__file__).with_name('review-template.html').read_text()
page=template.replace('@REV@',rev).replace('@DATA@',json.dumps(payload,ensure_ascii=False,separators=(',',':')))
assert target.parent in (ev,root/'.research/exterior-17')
target.write_text(page)
print(target.relative_to(root),len(set(paths(payload))),'local image links')
