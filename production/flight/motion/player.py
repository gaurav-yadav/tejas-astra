"""Generate the offline review HTML. Run after single.py or combined/film.py
and decode.py. With --test N use only that scratch prefix. The pages need the
adjacent film files, no server, web access, JavaScript libraries or DCS.
"""
import json,argparse,hashlib
from pathlib import Path
arg=argparse.ArgumentParser()
arg.add_argument('key',choices=['scan','nose','combined','cycle'])
arg.add_argument('--test',type=int,default=0)
opt=arg.parse_args()
key=opt.key
n,folder={'combined':(21,'reel'),'cycle':(30,'cycle-reel'),'scan':(27,'scan-reel'),'nose':(28,'nose-reel')}[key]
src=Path(__file__).resolve().parent
root=Path('production/evidence')
dest=(Path('.research')/f'mac-visual-r{n}'/folder/f'test-{opt.test}')if opt.test else root/f'mac-{key}-{n}'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
meta=read(dest/'film.json')
check=read(dest/'decode.json')
assert check['encode']==sha(dest/'film.json')and meta['source']==check['source']==read(root/f'mac-visual-r{n}/study.json')['sha256']
assert bool(opt.test)==meta['preview']
for d in ('forward','reverse'):assert sha(dest/(d+'.mp4'))==check['results'][d]['sha256']==meta['files'][d]['sha256']
series=meta.get('scene_frames',list(range(1,meta['frames']+1)))
assert len(series)==meta['frames'] and series==sorted(set(series))
data=dict(key=key,revision=n,frames=series,rate=meta['rate'],cell=meta['cell'],digest=meta['source'],
          layout=meta['layout'],holds=list(map(int,meta.get('stills',{}))))
for f in data['holds']:assert sha(dest/'stills'/f'{f:04d}.webp')==meta['stills'][str(f)]
if key=='scan':
    rec=read(dest/'film-frames.json')['records']
    data.update(title='A look around the panel',kicker='Seat view',gaze=[rec[str(f)]['gaze']for f in series],
        about='One fixed eye. The camera turns and changes its field of view. No seat or canopy action was added. The instruments show original test art.',
        chapters=[
            [277,'Straight ahead','The canopy frame, forward view and glare shield establish the first sightline. The lower faces drop below the frame.'],
            [285,'Turn left','Watch the front bow and the grip pass across the frame as the field narrows.'],
            [333,'Left display','Hold on the small blue and brown face, the five keys and the left display. The older amber mark is still outboard in this revision.'],
            [345,'Look down','Follow the boundary between the display and its bezel. The grip hides part of the lower edge.'],
            [381,'Lower panel','Inspect the lower centre card and its surround. The eye stays put. Card changes are staged visual fixtures.'],
            [401,'Turn right','Follow the keypad cheek, the lower screen and the upper-right green face.'],
            [443,'Right display','The dark and amber surround is painted. Small pale marks are provisional. The centre menu uses original study lettering.'],
            [455,'Return','The field widens again. Watch the HUD glass and top of the glare shield as the view settles.'],
            [499,'Forward hold','The final framing repeats the opening eye direction. Card content can differ between the two frames.']])
elif key=='nose':
    data.update(title='Nose gear in motion',kicker='Two sides',about='Two uninterrupted ranges from the same file. The edit jumps from 337 to 469 while the wheels are inside. Camera cuts are marked. Timing and floor travel are illustrative.',
        chapters=[
            [145,'Turn and lamps','Fixed frontal camera. The nose carrier turns in both directions. The pair of lamps stays with the support.'],
            [193,'Rise','Right side, studio floor fixed. Look behind the short door as more of the diagonal is revealed.'],
            [217,'Support extended','The body has risen and the tyres are still at the studio floor. The next camera follows the aircraft without a floor.'],
            [241,'Fold forward','Right underside. The front wheels move toward the nose and up relative to the fuselage. Follow both door fields.'],
            [289,'Into the opening','Check the lower fork and the more distant edges. The openings become hard to see toward the end.'],
            [324,'Last gap','The last side edges close. The rear lines are more visible than adjacent panel detail.'],
            [469,'Cut · opposite side','Frames 338–468 are omitted. The left underside now shows the stowed pair as the doors start to open.'],
            [517,'Return','The front support drops back down. Watch where the short door, lamps and diagonal separate.'],
            [566,'Settle','Left side, fixed ground. Watch the lower fork and the change in the diagonal through 577–601.'],
            [601,'Loaded position','Check the contact edge with the body settled. This studio depiction does not measure wheel load.'],
            [618,'Roll to rest','Front view. The tyres finish turning while the visible gear stays down.']])
elif key=='cycle':
    rec=read(dest/'film-frames.json')['records']
    data.update(title='From parked to rollout',kicker='Complete cycle',
        anchors=[rec[str(f)]['anchor'] for f in series],
        about='Unbroken scene time on the saved clean aircraft. All ten camera shots use the same visual 30 copy. The cockpit graphics and ground travel are staged. There is no flight simulation.',
        chapters=[
            [1,'Parked','The front bay, clear shell, upper fuselage and cockpit share one model. The camera moves in to show the empty seat.'],
            [25,'Open','The canopy rises and holds at 73. Follow the rim and look behind the rear edge.'],
            [85,'Inside','The eye turns from the left sill towards the forward displays. The canopy closes from 97 to 145. The camera stays at the same eye.'],
            [145,'Steering','The front pair turns both ways. Look at the lamps above the fork and the two main wheels beyond. The camera is fixed to the studio.'],
            [193,'Rise','From the right, watch the lower diagonal, contact edge and stance. The illustrated roll stops as the aircraft rises.'],
            [241,'Fold','The body stays in frame. Follow the nose pair forward and up and the two main supports aft and up. Compare each cover with its wheel.'],
            [289,'Into the bays','Watch the doors close and the short lines behind the forward opening. The underside holds at 337.'],
            [346,'Panel sweep','The eye crosses the corrected left surround and its five lower keys. The screens are animated test cards, with the right surround retained.'],
            [399,'Rear surfaces','Follow the rudder and the trailing panels back to rest. For the earlier deflection while the camera faces the panel, see the separate rear check.'],
            [457,'Opposite side','A view from the right underside, starting stowed. Look for both forward openings, then the attached main covers as the wheels come down.'],
            [517,'Gear return','The main wheels become harder to separate in this projection. Check the main cover and the two short forward edges through the hold at 565.'],
            [577,'Air brake','The starboard plate rises over its lined recess. Follow the steps along the forward edge and the holes across the face. The body settles.'],
            [601,'Deployed','The plate pauses, then starts down after 625. Its pose and timing are visual estimates.'],
            [639,'Rollout','The left rear view covers the last part of the return. The wheels finish rolling and the aircraft holds through 673.']])
else:
    data.update(title='One complete motion cycle',kicker='Four cameras',about='All four views share the same video frame. Compare the clean aircraft with the opposite angle carrying tanks. This is the integrated 21 study. Later cockpit and front gear changes have their own reviews.',
        cuts=meta['cuts'],chapters=[
            [1,'Parked','Check the canopy, filled cockpit and the front edge of the hood before movement.'],
            [25,'Open canopy','Watch the rim lift in the close view while the forward view opens from the seat.'],
            [73,'Open hold','Look behind the seat and compare the two sides. The hinge and strut travel are visual estimates.'],
            [97,'Close canopy','Check the approach to the closed rim. The seat camera changes to a lower view after 145.'],
            [145,'Turn and lamps','Watch the direction change at the nose. The detail camera follows the carrier, then the right main wheel.'],
            [193,'Rise and roll','Use the side view, floor bars and tread in the detail tile. The body changes height as the gear unloads.'],
            [241,'Retract gear','Front moves toward the nose. The main gear travels aft. Compare the opposite view for clearance near the tanks.'],
            [289,'Mid-fold','Follow the short and long openings and the main wheel covers. The seat display changes are synthetic.'],
            [337,'Stowed','Compare the closed underside on each side before the camera moves above the wing.'],
            [349,'Rear controls','The rudder and four trailing panels move. Look across both tips in the close view and check the return.'],
            [457,'Gear return','The camera moves below. Follow the covers from the first opening at 469.'],
            [517,'Main wells','The camera at the main gear shows the opposite side to the broad clean view. Watch the cover travel around the wheels.'],
            [565,'Gear down','Inspect the extended position before both broad views change to the rollout.'],
            [577,'Settle and brake','Check the paired rising plates near the tail. Ground shadows obscure the wheel contact in the broad shot. The ground study has matched close views.'],
            [601,'Brakes out','Compare the raised plates and the perforations on the visible side. Review both wheels in the ground study.'],
            [625,'Brake return','Follow the plate edges as they settle against the skin. Watch the floor and wheel roll through 657.'],
            [657,'Rest','All moving groups settle. Review the parked aircraft and the final seat image through 673.']])
data['chapters']=[c for c in data['chapters'] if c[0]in series]
assert series[0]==data['chapters'][0][0]
html=(src/'player.template').read_text()
assert html.count('/*RECORD*/')==1
title=('Test · ' if opt.test else '')+data['title']
html=html.replace('@@TITLE@@',title).replace('/*RECORD*/',json.dumps(data,ensure_ascii=False,separators=(',',':')))
(dest/'review.html').write_text(html)
print(key,n,len(series),dest)
