"""Build a local, paired H01 and H01-V1c shot index from actual Blender sidecars.
Run from project root after both capture series. --partial indexes only completed pairs.
"""
from pathlib import Path
import argparse, csv, hashlib, json
from PIL import Image

C = Path(__file__).resolve().parent
E = C.parents[2] / 'evidence/h01-v1'
P = E.parents[2]
R = P / 'References/Mk1-fZs1dI_lHNo'
T = E / 'tests'
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
read = lambda path: json.loads(path.read_text())
photo_index = json.loads((R/'data.js').read_text().split('=',1)[-1].strip().rstrip(';'))
cards = {c['id']:c for c in photo_index['cards']}
frames = {s['k']:s for s in photo_index['seconds']+photo_index['extras']}
caps = {'gear':[820,1318,1450,582], 'return':[1090,1450,900,550],
        'front':[728,1060,1270,1100], 'lamps':[1210,510,650,720]}
assert len(cards)==26
with (R/'traces.csv').open() as f: traces=list(csv.DictReader(f))
studio = sha(C/'photos.py')
extra = sha(C/'more.py')
study = read(E/'study-c.json')
before,after=sha(P/'Tejas-Mk1.blend'),sha(E/study['file'])
assert before==study['upstream_sha256'] and after==study['sha256']
assert study['direct_parent_sha256']==sha(E/study['parent'])
for name,h in study['scripts'].items():assert sha(C/name)==h,name

# Camera matches are hand selected. Omit a photo where the only alternative
# would imply that the opposite side, pose or tank fit was photographed.
data={}
groups=[]
def group(title):
    groups.append(dict(name=title,shots=[]))

def add(k,title,ref,text,note='',key=None,box=None):
    assert k not in data,k
    shot=dict(id=k,title=title,text=text)
    if note:shot['note']=note
    if ref:
        c=cards[ref]
        shot['study']=ref
        if key is not False:
            f=frames[key or c['source']]
            t=round(f['t']*100)
            photo=R/f['src']
            with Image.open(photo) as im:w,h=im.size
            crop=box or ([0,0,w,h] if key else caps.get(ref,c['box']))
            x,y,a,b = crop
            assert 0<=x<x+a<=w and 0<=y<y+b<=h,(k,crop,w,h)
            shot.update(ref='../../../References/'+R.name+'/'+f['src'],crop=crop,
                        time=f'{t//6000:02}:{t%6000/100:05.2f}')
    data[k]=shot
    groups[-1]['shots'].append(shot)

def variant(k,base,tag,txt='',note=None):
    shot=dict(data[base])
    shot.update(id=k,title=shot['title']+' · '+tag)
    if txt:shot['text']=txt
    if note is not None:shot['note']=note
    assert k not in data,k
    data[k]=shot
    groups[-1]['shots'].append(shot)

group('Start here')
add('front','Main covers','gear','Compare the air between the 97s, the tyres and the new short steps. T toggles separate traces on each image.','Blue marks the wheels, green spans the inside tips and amber follows the lower edges. The model tyres project smaller.')
add('floor','Under the aircraft','belly','Read from the 97s towards the tail. Four slots, a divided dark inset, two unequal wedges and a pair of grilles break up the underside.','Surface relief only. The source has tanks and a different angle.')
add('closeL','Nose leg · left','front','Look for the pale upper panel, dark loop, separate light housing and tapered fork.','The stencil strokes stand in for lettering that cannot be read reliably.')
add('paintR','Right-side livery','canopy','Look below the rim and around the roundel. Compare the warning arch, grille diamond, small cheek marks and the lettering that stays in place.','The project aircraft is fictional. Red weight and yellow marks vary with the light.',key='0276',box=[495,615,3300,1545])
add('skinL','Wing printing · left','wing','Look along the upper panel for intermittent fasteners, the thin inherited red boundary and the re-used NO STEP print.','The photograph is banked. Individual fasteners and their spacing remain approximate.')
add('brakeR','Raised brake · right','brake','The pale wall continues around the dark round mark. Follow the fine line, diagonal and eight rounded openings.','Only this side is clear at this scale. The lower openings still appear a little square.',key='f05350',box=[560,0,2380,1450])
add('rollout','Spread chute · right','chute','A new optional still shows the open end, line fan and crossed fabric. The baseline has a closed housing.','Both images use frame 601. The cloth is switched on separately. There is no deployment animation.',key='f11271',box=[0,932,2780,1130])
add('runR','Whole aircraft · right',None,'Step back from the details. Check the wing, canopy, paired gear and tail together at normal viewing size.','H01 remains the selected working aircraft.')
group('Main gear')
add('returnR','Right lower edge','return','Follow the inside step to the support, joint and tyre. The new cover leaves more of the diagonal visible.','Taxi turn, lens and suspension pose are approximate.')
add('returnL','Left lower edge','return','Check the corresponding corner and diagonal on the left. The painted 97 belongs to LA-5097.','Opposite-side symmetry check. Use the study for the right-side source.',key=False)
add('running-pair','Arrival with tanks','return','Check the gap around the support where the nearer tank cuts across the view.','The retained wheels and support centres help isolate the change in cover silhouette.',key='0222',box=[815,465,2400,1590])
for side,label in [('R','right'),('L','left')]:
    add('profile'+side,'Leg profile · '+label,'return','Look past the edge of the 97 at the short diagonal and dark joint.','Model profile for comparison. The reference only gives an oblique view.',key=False)
add('front-145','Front · lit','gear','At the lit pose the lamps sit either side of the centreline. Compare the stepped edges behind them.','The source is used for cover spacing only.')
add('well','Closed pair','belly','Check the two 97 prints, the shared seam with the rear leaves and the tapered fixed strip.','The reference aircraft carries 21.',box=[832,1120,1270,877])
for side,label in [('L','left'),('R','right')]:
    add('low'+side,'Seated · '+label,'belly','Check the closed joint in oblique light on the '+label+' side.','Diagnostic angle with the aircraft clean.',key=False)
group('Nose & lights')
add('closeR','Nose leg · right','front','Check the pale rectangle, lamp backs and fork in the opposite profile.','The leg photograph is from the left.',key=False)
add('leg','Fork and brace','front','The lower outline is narrower. The upper diagonal keeps its original mesh and receives a two-tone finish.','Compare the shape of the support before judging metal highlights.')
add('leg-217','Fork · unloaded pose','front','The support moves with the original control. Check that the new trim remains seated.','The source is a profile cue only.')
add('lamps','Lamp pair · lit','lamps','Two tall stacks flank a dark separation. The light follows the original keyed strength.','Glare obscures the internal layout. The optics and brightness are estimates.')
add('lamphead','Reflectors · off','lamps','Inspect the two dished fields, cover, collar edges and centre gap at rest.','The source shows the bright state only.',key=False)
variant('lamphead-145','lamphead','lit','Same camera with the inherited lighting key active. Compare centre separation and the upper loop.','The emission colour is an artistic choice.')
data['lamphead-145']['title']='Reflectors · lit'
add('lampface-145','Lamp faces · oblique','lamps','The individual stacks stay distinct as the camera moves off the nose.','The takeoff shot shows a different load and camera elevation.')
add('headL','Vane · left','probes','A short blade and circular seat sit below the title. Separate the painted ticks from the blade shadow.','The position and size are estimates.',box=[1090,898,1070,751])
add('headR','Vane · right','probes','Find the circular base and small yellow wave towards the nose.','The right-side photo shows a different aircraft and lighting.',key='0276',box=[2380,1300,790,805])
add('cheek','Left lower cheek','probes','Look for the short dark port triangle and two yellow marks. Compare their weight against the existing panel line.','Low contrast and shadow limit the outline.',box=[1090,890,1360,850])
add('noseL','Forward body · left','probes','The existing thin nose tip and lower blade stay in place. The cheek gets a smaller secondary vane and local paint.','Avoid counting cast shadows as additional fittings.')
add('noseR','Forward body · right','probes','Inspect the cheek seat, ticks and right paint in the context of the refuelling probe.','The top fitting masks part of the right surface.',key='0276',box=[2194,730,1576,1416])
group('Lower surface & tanks')
add('belly','Lower plan · clean','display','The central additions stay subordinate to the main wing and body. Compare the uninterrupted double-delta outline.','The clean reference is a broader silhouette check. The close underside study carries tanks.')
add('belly-pair','Tank proportions','tanks','Use T for the nozzle-to-nose span, broad tank lengths and pair spacing. The silhouette and placement are preserved.','Image ratios only. The pale bodies are at different depths in the photograph.')
add('row','Four slots','belly','The four dark strokes belong to the fixed central strip. A smaller divided field follows them towards the tail.','Shallow projected artwork. Depth, interior and exact panel ownership are not established.',box=[1010,1262,880,427])
add('vents','Aft lower skin','grilles','Find two shallow lipped grilles, the unequal triangular fields and the smaller adjacent marks.','The rib count and shadow thickness are provisional.')
add('grille','Grille · right','grilles','A narrow rim wraps the dark centre, with a shallow tapered return towards the nose.','Camera shows the construction of the artwork. The source has a steeper angle.')
add('grilleL','Grille · left','grilles','Check the second lip at the opposite angle.','The inboard edges are partly obscured in some passes.')
add('chin','Lower nose','chin','The existing door seams gain end divisions, two dark cues and a pale pair under the nose.','The tiny shapes are treated as visual marks only.')
add('tankL-pair','Left tank highlight','join','Look at the upper tonal break and thin lip. The shell size and its relationship to the body stay unchanged.','Watch the change of highlight across the curvature. The interface is partly hidden.')
add('tankR-pair','Right tank highlight','layers','Check how the upper lip and lower tone read below the body.','The near and far contours overlap. This does not locate any hidden attachment.',key='0841',box=[704,1250,1940,635])
group('Canopy & paint')
add('paintL','Left-side livery','probes','Compare the cheek accents, triangle, red shoulder marks, existing rescue arrow, title and roundel.','The original fictional identity stays intact.',box=[630,397,2890,1490])
add('edgeR','Grille & shoulder','shoulder','The opening sits on the fuselage above the root. Check the small projection, the red diamond and the three rays.','Finish and stroke weight are estimated. The wing outline is unchanged.')
add('edgeL','Left shoulder','shoulder','Check separation between the grille, new shoulder paint and wing.','The left image is a contextual check for mirrored details.',key='0296',box=[1100,619,1910,1050])
add('shoulder','Right root overlap','shoulder','Read the light edge of the wing below the darker grille. Look along the broken canopy rail above it.','The oblique camera changes how far the lip appears to extend.')
add('sillR','Right canopy rim','sill','Check the interrupted rail, small dot groups and contrast through the glass.','The parked shot is a surface reference. The cockpit and its controls are inherited.')
add('sillL','Left canopy rim','sill','Look for the quieter rail on this side. The concentrated right-hand details have not been mirrored wholesale.','Local visible trim only.',key='0296',box=[0,547,1740,1155])
add('canopy','Open canopy','canopy','The moving rim takes its interruptions with it. The fixed fasteners remain below.','Pose check only. No changes to the canopy action or glass shader.',key=False)
add('skinR','Wing printing · right','wing','The same packed lettering is placed on the opposite wing. Look for legibility, spacing and edge glints.','Supporting upper-wing study from another angle.')
add('tailR','Right fin and skin','flush','Keep the inherited fin numbers, flash, tail seam and stripe. Check the smaller aft diamond, arc and dark panel below.','Our plate is open here. Use Closed brake for the corresponding seated view.',key='0674',box=[570,18,2350,1660])
add('tailL','Left fin and skin','skin','The serial and national markings stay in place. Inspect the aft diamond and warm ring under the tail.','The photo shows a closed plate while the model is raised.',key='0100',box=[898,0,2562,1520])
group('Brakes & tail')
add('brakeL','Raised brake · left','brake','Check the pale inside wall, dark mark and rounded apertures on the other side.','The clearest evidence is on the right. This treatment is mirrored provisionally.',key=False)
add('holeR','Brake openings','brake','Look through the apertures and under the plate. The raised panel has the inherited sweep.','The photo is more side-on. Eight openings are retained. Apparent lengths change with foreshortening.')
add('flush','Closed brake','flush','Look for the closed outline, fine interruptions near the tabs, shoulder line and red diamond.','Close-up fastener count and line weights remain uncertain.')
add('rear','Paired wells','spread','Read the two diagonal highlights against both beds and the unchanged nozzle.','The reference is much wider and has tanks. Use Rear span with tanks for the trace.')
add('spread','Rear span · clean','spread','Check the two raised silhouettes above the wing. Compare their outer extremes and the amount of bed visible.','The source has tanks. This view isolates the airframe.')
add('spread-pair','Rear span with tanks','spread','T shows wing span in blue and width across the raised pair in green.','Camera roll and yaw are estimates. A projected ratio cannot establish the true opening angle.')
add('tail','Nozzle and strip','nozzle','The aft warning graphic is now segmented. Inspect the nozzle, light strip, lip and dark recess separately.','The nozzle finish is inherited. The reference has an open tail housing.')
add('cup','Closed housing','cap','Check the split down the middle and the fit of the rounded lips around it.','The guide resolves the open state much more clearly. The closed seam remains an estimate.',key=False)
add('cap','Housing · oblique','cap','The outer rim meets a pair of closed leaves. The stripe above the nozzle remains visible.','The evidence does not give the seam depth.',key='0841',box=[115,895,845,590])
group('Optional chute stills')
add('cup-empty','Empty housing','cap','Study the dark centre, inset, olive inner faces and two pale windows straight on.','The baseline keeps the closed end. The open leaves are an optional still.')
add('cap-empty','Open leaves · oblique','nozzle','The paired leaves sit on opposite edges of the opening. Check the near rim against the far window.','Thickness, travel and the rear wall are estimates.',box=[703,4,1670,945])
add('tail-empty','Empty tail · close','nozzle','The housing reads separately from the petals and rim under it.','H01 has no empty state. This is a manual visibility choice in the copy.')
add('rear-empty','Empty tail · rear','cap','Compare the empty housing above the nozzle with the original rounded cap.','No connection to the timeline. The plate position in the photograph differs.')
add('rollL','Spread chute · left','chute','Compare line visibility and the open sectors from the opposite side.','Opposite inspection angle. H01 has no fabric. The study records the right side.',key=False)
add('fan','Fan and crown','chute2','Compare the open sectors, rib direction and slender line fan.','The baseline looks into the space behind the aircraft. The line count and clocking are artistic estimates.')
add('folds','Crossed ribs','chute','Look through the spaces between the curved arms. The seams are deliberately sparse.','The actual cloth twists differently through the sequence. H01 has no fabric.',key='0481',box=[1530,780,2220,1200])
add('cloth','Fabric · aft','chute2','Inspect the folds, central crossing and open sectors in isolation.','This is a different camera from the source. The static grid remains more regular than moving fabric.',key=False)
add('line','Line to housing','chute2','The line reaches into the middle of the recess, clear of both leaves. Look for a gap at the rim.','The depth of the dark attachment is estimated. H01 has no line.',key='0674',box=[450,535,868,516])
group('Whole aircraft')
add('runL','Whole aircraft · left',None,'Read the visible silhouette first. Check how much of the intervention survives at normal distance.')
for label in ('R','L'):
    variant('run'+label+'-pair','run'+label,'tanks','The optional paired shells retain their existing length and separation. Compare surface highlights and the clear space around the wheels.')
add('face','Taxi head-on','gear','Compare the spacing of the supports, intake shadows and canopy in a broader crop.','Use Main covers for the actual traces.',box=[0,263,3380,1790])
add('taxi','Taxi · left quarter',None,'Check the leading-edge line, the two lit stacks and legibility below the windscreen.')
variant('taxi-pair','taxi','tanks','The paired shells can obscure the return behind the leg. Compare with the preceding clean view.')
add('tarmac','Taxi · right quarter','gear','Check the main covers in perspective and the nose lighting in the wider scene.','The photograph is a taxi turn with a different yaw.',key='0270')
add('sideR','Right profile',None,'Compare canopy, surface breaks, projected gear height and the extent of the wing at its root.')
add('sideL','Left profile','front','Inspect the nose panel and main cover at whole-aircraft scale.','Useful for stance and silhouette. The reference is a moving aircraft.',key='0255')
add('port','Left profile · tanks','layers','Read the overlap of the lower contour and paired shells in profile.','Treat the shadows and intermediate contours separately.',key='0296')
add('land','Right arrival','angle','Check the overall stance with raised plates, extended wheels and tanks.','The reference has a different load. The projected opening varies with viewpoint.',key='0667')
add('top','Upper plan','wing','Check that the extra edge and print detail do not disrupt the delta outline.','The reference is a banked pass. Only the two model cameras are matched.',key='0771')
add('bank','High quarter','wing','Find the thin edge line, different finishes on the upper panels and subdued stencilling.','Aircraft roll is simulated by the camera. The photo is an opposing bank.',key='0771')
add('under','Low quarter','display','Inspect the leading-edge silhouette and the strength of the new belly group at distance.','The earlier display pass is for grouping only.',key='0640')
add('seven','Left rear quarter','angle','Check the paired plates, dark beds, fin and round housing from behind.','Other-side diagnostic view. The study is on the right.',key=False)
variant('seven-pair','seven','tanks','Read the rear spread and spacing of the two shells together.')
group('Gear motion')
for k,tag in [('set','Gear leaving view'),('turn','Late retraction'),('fold','Closed during climb')]:
    add(k,tag,'climb','Check the decreasing exposed wheel and door silhouettes against the receding view.','Illustrative camera roll only. Model frames are not synchronised to the footage.',key='f07178')
for f in (241,265,277,289,297,306,319,324,337,469,481,500,517,529,541,565):
    text='Check both leaves and the fixed centre strip through the short interval of closest approach.' if 297<=f<=324 or f==500 else 'Follow both tyres, the dark inner returns and the stepped edges against the fixed central strip.'
    add(f'sweep-{f}', ('Retraction' if f<400 else 'Extension')+f' · {f}','climb',text,'A sampled pose from the original action. The climb footage does not show the inside of the wells from here.',key=False)
for k,label in [('cross','right'),('crossL','left')]:
    add(k,'Crossing · '+label,'climb','A second angle checks the lining and the separating shadows behind both numbered covers.','Internal shading is estimated. This is an inspection angle.',key=False)
for f in (290,319):
    for side,label in [('L','left'),('R','right')]:
        add('low'+side+'-'+str(f),'Low '+label+' · '+str(f),'climb','Look along the moving edge to check the tuck and the depth beneath the centre strip.','Fixed camera and posed gear. No inferred timing change.',key=False)
group('Brake & rim motion')
for f in (577,589,601,641,657):
    add('brakeR-'+str(f),'Brake · '+str(f),'angle','Watch how much of the pale wall and bright diagonal remain visible as the plate moves.','The inherited 50° end pose is an art setting. No angle has been recovered from the photograph.',key=None if f==601 else False)
for f in (577,589,601,641,657):
    add('brakeL-'+str(f),'Left brake · '+str(f),'angle','Check the matching left opening through the same five sampled poses.','The fixed lining and bright stroke stay with the body. The mirrored finish is provisional.',key=False)
for f in (25,49,73,121,145):
    add('sillR-'+str(f),'Canopy rim · '+str(f),'sill','The rail follows the moving rim. Fixed shoulder fittings and the small dot group stay on the body.','Geometry and seating check. The key photograph depicts the closed state.',key=None if f in (25,145) else False)
group('Light checks')
for k in 'front returnR returnL floor well belly brakeR brakeL cup headR headL lamps sillR runR runL'.split():
    variant(k+'-shade',k,'shade','Check the silhouette and separation under a weaker key. '+data[k]['text'].split('. ')[0].rstrip('.')+'.')
for k in 'floor skinR skinL tankR-pair brakeR brakeL'.split():
    variant(k+'-rake',k,'raking light','The low light tests lip height, abrupt seams and highlight changes. '+data[k]['text'].split('. ')[0].rstrip('.')+'.')

group('Inside the wells')
for k,title in [('centres','Directly underneath'),('bayR','Open bay · right'),('bayL','Open bay · left'),('cornerL','Corner · left'),('cornerR','Corner · right'),('joins','Seated · under light')]:
    add(k,title,'climb','A strong light along the camera axis separates the well back and return from the shadow cast by the moving cover.','Diagnostic lighting. These views test the model itself. No photograph resolves this inside surface.',key=False)

group('Rim travel')
for f in (25,49,73):
    for side,label in [('R','right'),('L','left')]:
        add(f'glass{side}-{f}',f'Whole canopy · {label} {f}','sill','The canopy pivots about the right side. Compare the high moving left edge and the much smaller displacement on the right.','Wider check on a side-opening canopy. The forward pane remains fixed.',key=False)
    add(f'hinge-{f}',f'Looking up · {f}','sill','From below the right shoulder, follow the three accents on the moving rail as its outer face turns down.','The dot group on the skin stays put. The rim is close to the pivot.',key=False)
group('Rear close checks')
add('lineL','Line · left side','chute2','Inspect where the pale line meets the recess from the left, with the open leaves either side.','The model is in the optional spread pose. A different aircraft is in the film.',key=False)
add('lineBack','Line · behind','cap','Check the line and both leaves head on. The line can hide the dark centre at this angle.','Camera alignment only. The photograph has an empty housing.')
for side,name in [('L','left'),('R','right')]:
    add('bed'+side,'Low brake view · '+name,'brake','Look along the exposed side lining, dark circle and pale diagonal.','Low angle to separate the highlights from the sides of the recess.',key='f05350' if side=='R' else False,box=[420,0,2440,1440])
def check_file(label,k,source):
    d=E/'proofs'/label
    item=read(d/(k+'.json'))
    file=d/(k+'.png')
    assert item['image']==sha(file) and item['source']==source,(label,k)
    assert item['model']==('source/Tejas-Mk1.blend' if label=='h01' else study['file'])
    assert item['script'] in (studio,extra,sha(C/'inside.py'),sha(C/'angles.py')),(label,k)
    assert item.get('studio',studio)==studio
    assert item['shot'].replace('@','-').replace('+','-pair').replace('~','-shade').replace('^','-rake').replace('!','-empty')==k
    with Image.open(file) as im:
        assert im.format=='PNG' and list(im.size)==item['pixels']
        im.verify()
    return item,file.relative_to(E).as_posix()

def produce(partial):
    if not partial:
        assert read(E/'reopen-c.json')['sha256']==after
        assert len(data)==162
        assert set(cards)=={s['study'] for s in data.values() if 'study' in s}
        assert set(p.stem for p in (E/'proofs/v1c').glob('*.png'))==set(data)
        assert set(p.stem for p in (E/'proofs/v1c').glob('*.json'))==set(data)
    ready=[]
    proof=[]
    count=0
    for group in groups:
        shots=[]
        for item in group['shots']:
            k=item['id']
            h=k.removesuffix('-empty')
            if partial and not all((E/'proofs'/d/(name+'.json')).is_file() for d,name in [('v1c',k),('h01',h)]):
                continue
            a,first=check_file('h01',h,before)
            b,last=check_file('v1c',k,after)
            # Explicitly compare every field that is meant to remain invariant.
            for fld in ('frame','paired','pose','span','lens','pixels','samples','eye','sun','world',
                        'key','fill','apron','script','blender','bounce','studio'):
                assert a.get(fld)==b.get(fld),(k,fld,a.get(fld),b.get(fld))
            assert not (a.get('cloth') or a.get('open_cap'))
            cloth=k in ('rollout','rollL','fan','folds','cloth','line','lineL','lineBack')
            assert b.get('cloth',False)==b.get('open_cap',False)==cloth
            shot=dict(item,before=first,after=last,frame=b['frame'])
            if k in ('front','spread-pair','belly-pair') and (not partial or (T/'v1c-landmarks.json').exists()):
                strokes=[[x['stroke'],*[float(x[q]) for q in ('x1','y1','x2','y2')]] for x in traces
                         if x['study']==shot['study'] and shot['ref'].endswith('/'+x['source_frame'])]
                assert strokes,k
                shot['traces']={'ref':strokes}
                for folder,lab,source in [('h01-c','h01',before),('v1c','v1',after)]:
                    m=read(T/(folder+'-landmarks.json'))
                    assert m['source']==source and m['script']==sha(C/'measure.py')
                    shot['traces'][lab]=m['views'][k]['traces']
            elif k in ('front','spread-pair','belly-pair'):
                shot['text']=shot['text'].split('. ')[0]+'.'
                shot['note']='Landmark comparison pending the two complete sets.'
            proof.append(dict(id=k,h01=h,frame=b['frame'],tanks=b['paired'],spread=cloth,empty=k.endswith('-empty'),
                        before=a['image'],after=b['image'],script=b['script'],render_seconds=b['seconds']))
            shots.append(shot)
            count+=1
        if shots:ready.append(dict(name=group['name'],shots=shots))
    result=dict(revision='H01-V1c'+(' · preview' if partial else ''),source=after,model=study['file'],groups=ready)
    if partial and (E/'comparisons.json').exists() and read(E/'comparisons.json')['after']==after:
        raise ValueError('Completed evidence already exists')
    if not partial:
        (E/'comparisons.json').write_text(json.dumps(dict(before=before,after=after,pairs=proof),indent=1)+'\n')
    body='window.V1='+json.dumps(result,ensure_ascii=False,separators=(',',':'))+';\n'
    if count:
        out=E/('preview-c.js' if partial else 'review-data.js')
        tmp=out.with_suffix('.tmp')
        tmp.write_text(body,encoding='utf8')
        tmp.replace(out)
    print('Verified',count,'of',len(data),'pairs.',len(ready),'sections.',after)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--partial',action='store_true')
    produce(parser.parse_args().partial)
