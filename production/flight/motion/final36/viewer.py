"""Make the four-camera page from the existing offline player template.
Requires a successfully decoded film. Use --test N for a scratch preview.
"""
import argparse,json
from record import CAMS,CUTS,DIGEST,FRAMES,RATE,HERE,TEMP,OUT,W,H,sha,read

p=argparse.ArgumentParser()
p.add_argument('--test',type=int,default=0)
n=p.parse_args().test
dest=TEMP/f'test-{n}' if n else OUT
count=n or FRAMES
film=read(dest/'film.json')
test=read(dest/'decode.json')
assert DIGEST==test['source']==film['source'] and test['encode']==sha(dest/'film.json')
assert film['frames']==count and film['layout']==CAMS and film['cuts']==CUTS and film['cell']==[W,H]
assert bool(n)==film['preview'] and film['rate']==RATE and film['registration']==sha(dest/'film-frames.json')
for way in ('forward','reverse'):
    assert film['files'][way]['sha256']==test['results'][way]['sha256']==sha(dest/(way+'.mp4'))
for f,digest in film['stills'].items():assert sha(dest/'stills'/f'{int(f):04d}.webp')==digest

chapters=[
 (1,'Parked','Select one view to enlarge it. In the cockpit, the forward bow and the rim above it provide separate landmarks.'),
 (25,'Canopy opens','Compare the lifting port rim in Detail with the overhead arc from the seat. The front pane stays fixed.'),
 (73,'Open hold','Look under the port rim for the small loop and behind the seat for the gap to the shell.'),
 (97,'Canopy closes','The cockpit camera stays still through the return. Watch the edge and the trace on the glass approach the windscreen.'),
 (145,'Turn and lamps','Follow the front pair turning together and the lamp faces above them. Tank pair now shows the left main tyre from behind.'),
 (193,'Roll and rise','Use the floor lines to follow the tread. Check how the aircraft lifts on its gear before the camera moves underneath.'),
 (241,'Gear folds','The nose pair moves forward and up across two openings. Each main wheel moves aft and up beside its attached cover.'),
 (289,'Inside the bays','Compare the close view with both lower angles. The three lower display marks are illustrative. The overlap between doors is easiest to judge by stepping.'),
 (337,'Stowed','Check both lower contours before the cut to the trailing edges.'),
 (349,'Rear surfaces','Watch all four panels and the rudder from behind through the first displacement. The two broad views show the upper skin.'),
 (373,'Left display','The eye turns left. Check the shorter key rows, paired windows and the separate upper face.'),
 (421,'Opposite pose','Inspect the other direction of travel from the same rear camera. The seated view turns right before the panels return.'),
 (457,'Doors reopen','The underside view uses extra light to expose the two slots. The first movement begins after the hold at 469.'),
 (501,'Main slots','Track the narrow dark openings beside the marked covers. Follow them as the surfaces separate.'),
 (517,'Gear returns','Compare both main covers and the separate openings. Tank pair gives another view of the nose wheels below the fuselage.'),
 (565,'Gear down','Follow the exposed supports before the ground view returns.'),
 (577,'Settle and brakes','Tank pair drops to floor level for the two main contacts. Detail looks down on both moving plates while the cockpit turns towards the seat.'),
 (601,'Raised plates','Check both dark openings. The bright striped loop remains separate from the grip. The rear view is the better test of wheel contact.'),
 (614,'Right brake','The lower left tile cuts to the right side. Look for the perforations and the two short forward steps.'),
 (625,'Brake return','Watch the raised plate descend. The overhead view keeps both openings visible.'),
 (657,'At rest','Check the two closed outlines, the wheels at rest and the final forward sightline.')]
captions=dict(parked='Port quarter',groundRoll='Roll',lift='Fold',bank='Rear quarter',extend='Extension',finish='Rollout',
    atSeat='Fixed eye',otherSide='Starboard',tread='Left main',pairedLift='Underside',overhead='Planform',
    pairedReach='Gear return',foot='Wheel contact',otherFinish='Right brake',rim='Moving rim',lamp='Turn and lights',
    nose='Front bays',rear='Trailing edges',wells='Main bays',leaves='Both brakes')
assert set(captions)=={l for shots in CUTS.values()for _,l in shots}
data=dict(key='combined',revision=36,frames=list(range(1,count+1)),rate=RATE,cell=[W,H],digest=DIGEST,
    layout=CAMS,holds=list(map(int,film['stills'])),cuts=CUTS,kicker='Four cameras',
    chapters=[c for c in chapters if c[0]<=count],title='The complete visual cycle',
    about='All four tiles share a frame. Only the lower left aircraft carries tanks. The timing, lighting and cockpit data are visual studies. At selected pauses Original opens the full lossless picture.')
s=(HERE.parent/'player.template').read_text()
s=s.replace('@@TITLE@@',('Preview · 'if n else '')+data['title'])
s=s.replace('/*RECORD*/',json.dumps(data,ensure_ascii=False,separators=(',',':')))
s=s[:s.index('const camNames=')]+'const camNames='+json.dumps(captions)+s[s.index('\nlet pos='):]
s=s.replace('#window.focus video{','#window.focus video,#window.focus #hold{')
s=s.replace("v.style.top=i>=2?'-100%':'0'", """v.style.top=i>=2?'-100%':'0'
 $('hold').style.left=v.style.left
 $('hold').style.top=v.style.top""")
s=s.replace('Original ↗','Original grid ↗')
s=s.replace('id="views"></div>', 'id="views"></div><button id="captions" aria-pressed="true">Labels</button>')
s=s.replace('const buttons={}',"""const buttons={}
$('captions').onclick=()=>{
 const el=$('labels')
 el.hidden=!el.hidden
 toggle('captions',!el.hidden)
}""")
s=s.replace("if(e.key===' ')", """if(/^[0-4]$/.test(e.key)){setFocus(['all',...data.layout][Number(e.key)]);return}
 if(e.key===' ')""")
s=s.replace('<kbd>F</kbd> full screen','<kbd>F</kbd> full screen · <kbd>0–4</kbd> view')
# Every supplemental link points to the revision that produced it.
s=s[:s.index('function support(f)')]+"""function support(f){
 const a=$('support')
 const link=f<=144?['33 · Port rim','33/review.html#B-0073/three/marks']
   :f<=240?['28 · Wheel study','28/review.html#rollR-0205/change']
   :f<=348?['30 · Front joins','30/review.html#detail-0337/change']
   :f<=456?['35 · Key spacing','35/review.html#'+(f<406?'port':'star')+'/three/marks']
   :f<=576?['24 · Door sequence','../mac-doors-24/review.html#opening/500']
   :f<=613?['36 · Seat and grip','36/review.html#gap/change']
   :['23 · Raised plates','23/review.md']
 a.href=link[1].startsWith('../')?link[1]:'../mac-visual-r'+link[1]
 a.textContent=link[0]+' ↗'
 a.hidden=false
}
"""+s[s.index('function refresh(i)'):]
(dest/'review.html').write_text(s)
print(dest,count,'frames',len(data['holds']),'lossless holds')
