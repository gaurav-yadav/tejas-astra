"""Pair each of the 26 Aviation Wall studies with the saved V1c response.
Reads the local research guide and comparison inventory. No Blender access.
"""
from pathlib import Path
import csv,html,json
from collections import Counter
C=Path(__file__).resolve().parent
E=C.parents[2]/'evidence/h01-v1'
R=E.parents[2]/'References/Mk1-fZs1dI_lHNo'
# One principal decision per photographic question. Repeated observations of
# the same part are not counted as independent edits or as progress points.
rows=[
('gear','Changed','front',
 'Narrowed both numbered covers and re-cut the adjacent leaves. Reprojected the packed 97 on each face. Wheel centres and the outer bay outline stay in place.',
 'The lower run is closer in projection. Tyre height and the last corner step still differ. Use T on the front comparison.'),
('return','Changed','returnR',
 'Shortened the inside tips, squared the steps and exposed the joint, diagonal and dark return beside each wheel.',
 'The exact lower profile is uncertain through the turn. The near tank hides part of the opposite leg in other shots.'),
('front','Changed','closeL',
 'Separated the pale upper panel from the lamp block. Added a dark loop and small graphic strokes. Slimmed the lower fork with mesh edits. The upper brace gets two-tone paint.',
 'The tiny panel type is unreadable. The original intersections within the upper support remain.'),
('lamps','Changed','lamps',
 'Split the reflectors into two tall stacks. Dished faces, clear covers and a darker centre replace the broad flat faces. Original keyed light strength retained.',
 'Bright footage obscures the inner pattern. Lens intensity and finish are artistic choices.'),
('climb','Kept','set',
 'Kept the wheel paths and timing. Checked the new moving outlines and their shadows with the two returning leaves. Brought the well backs in front of underlying wing and spine surfaces.',
 'The rear-quarter pass cannot establish timing or inner structure. Well paint divisions are illustrative.'),
('belly','Changed','floor',
 'Fitted the fixed centre strip and blended the outer margins into the skin. Added four long dark slots, an offset divided field and two unequal triangular accents.',
 'Shallow surface relief. The photo does not establish actual depths or panel ownership.'),
('grilles','Changed','vents',
 'Added two lipped aft grilles with ribs and tapered returns. Masked the yellow fragments at the rims. The original lower amber and glass cues remain.',
 'The exact number of cells and depth under the lip cannot be resolved.'),
('display','Kept','belly',
 'The lower artwork remains visible in the clean configuration. The existing clean flight silhouette is unchanged.',
 'The paired trails in this display sequence do not justify a generic condensation effect. No effect was added.'),
('tanks','Kept','belly-pair',
 'Kept both optional shells at the existing size and lateral spacing. Compare their broad tapered bodies and the clear strip between them using T.',
 'The spread of the photographed pair is a projected interval. Other configurations remain untested.'),
('join','Changed','tankL-pair',
 'Adjusted the sheen of the existing grey shell and thin upper lip independently. The difference is subtle even in grazing light.',
 'Only sheen changed. The profile, taper and cap are inherited. A red circle and dense stencil group seen at 01:40 are unresolved.'),
('layers','Kept','tankR-pair',
 'Kept the existing independent shell and upper strip. Compared the right and left silhouettes without merging the overlapping contours in the footage.',
 'Overlap hides the far side. The source is insufficient to reconstruct hidden surfaces.'),
('probes','Changed','headL',
 'Added short tapered vanes on round seats, yellow ticks, a left triangular mark and small cheek accents. Retained the long nose tip, existing tabs and lower blade.',
 'A shadow can resemble a second vane. Small lettering and a coloured spot at the radome seam seen on some examples remain absent.'),
('chin','Changed','chin',
 'Kept the long existing seams. Added the paired pale cues, small end breaks, dots and short stencil-like strokes.',
 'Positions are inferred from the underside projection. Fine lettering and exact boundaries remain open.'),
('canopy','Kept','paintR',
 'Retained the glass, bows, coaming and interior. The neighbouring rim has its own finish pass. Wider open views show the inherited right-side pivot.',
 'The strong, changing green and magenta reflection in the film remains less apparent. The new work does not retune the glass.'),
('sill','Changed','sillR',
 'Applied satin paint to both moving outer rims, with three interruptions on the right. Separate groups of small dark marks stay on the fixed right shoulder.',
 'The band looks heavy. The three pieces turn downward in the model. No open-side source tracks those exact pieces.'),
('shoulder','Changed','edgeR',
 'Added the small adjacent right projection and shoulder dots. Redrew the local warning strokes. The grille stays on the fuselage above the wing lip.',
 'The wing root and grille geometry are inherited. The exact lip extension is still perspective dependent.'),
('spread','Kept','spread-pair',
 'Retained paired width and the overall raised silhouette. T compares the width of the two raised panels against the wing span.',
 'Foreshortening, roll and heat shimmer limit the precision of the trace.'),
('brake','Changed','brakeR',
 'Lengthened and rounded eight apertures per plate. Added pale continuous walls, round dark marks and fine lines. Varied the finish of the beds and diagonals.',
 'The right side has stronger evidence. The mirrored interior is provisional. Lower slots still appear a little square and the wall is sparse.'),
('angle','Kept','land',
 'Kept the inherited 50° Blender end pose. Inspected the interval between flush and open in both directions.',
 'This is a setting of the existing artwork. An oblique image cannot establish the actual opening angle.'),
('flush','Changed','flush',
 'Retained the rudder silhouette and strip. Reworked the aft warning diamonds, opening outlines, amber arc and nearby dots.',
 'Fastener count, seam weight and exact placement near the tabs remain estimates.'),
('cap','Changed','cup-empty',
 'Replaced the solid end with a hollow recess, closed pair and optional open olive leaves. Added pale inset windows, a dark centre and a lower rectangular inset.',
 'Open and closed are separate visibility states. Thickness, seam shape and interior depth are provisional.'),
('chute','Partial','rollout',
 'Added one optional spread silhouette behind the aircraft. Its bundle of lines reaches into the open cup. The baseline has no fabric.',
 'No packed, emerging, collapsing or dropped cloth poses. No time-based deployment or automatic switching.'),
('chute2','Partial','fan',
 'Added curved ribbed panels, crossing seams, open sectors, a pale line fan and loose threads. Smoothed the main line and varied the fold depth.',
 'Grid spacing and highlights remain more regular than the real cloth. Both sequences inform one pose.'),
('nozzle','Kept','tail-empty',
 'Preserved the exhaust metal, layered petals and lower strip. The changed housing sits above them, with a new warm marking nearby.',
 'No additional lip weathering, interior shading or exhaust animation in this pass.'),
('wing','Changed','skinL',
 'Added sparse fastener and glint groups. Reused the existing packed NO STEP graphic at ten locations per wing with two added UV layers. The thin red boundary stays.',
 'The ten placements are an art choice. The spacing and contrast look more regular than in the footage.'),
('skin','Changed','edgeR',
 'Redrew the diamonds and three-ray arch. Added amber housing arcs and small cheek marks. Re-seated the printed mesh along the body curvature.',
 'One warning stroke touches the arch. The arrow border is simpler. Fine lettering, a full repaint and alternate liveries remain outside this pass.'),
]

def publish(preview=False):
    guide=json.loads((R/'data.js').read_text().split('=',1)[-1].strip().rstrip(';'))
    frames={m['k']:m for m in guide['seconds']+guide['extras']}
    pairs=json.loads((E/'review-data.js').read_text().removeprefix('window.V1=').strip().rstrip(';'))
    inventory={s['id']:s for g in pairs['groups'] for s in g['shots']}
    assert pairs['source']==json.loads((E/'reopen-c.json').read_text())['sha256']
    assert len(rows)==26 and [c['id']for c in guide['cards']]==[x[0]for x in rows]
    totals=Counter(row[1]for row in rows)
    escape=html.escape
    items=[]
    summary=[]
    for i,((ref,status,view,description,limits),card) in enumerate(zip(rows,guide['cards'],strict=True),1):
        key=card['source']
        photo=frames[key]
        name=card['title']
        sec=round(photo['t']*100)
        time=f'{sec//6000:02}:{sec%6000/100:05.2f}'
        guide_link=f'../../../References/{R.name}/index.html#study/{ref}'
        img=f'../../../References/{R.name}/'+photo['small']
        assert (E/img).is_file()
        link='review.html#'+view+'/side'
        assert preview or (view in inventory and (E/inventory[view]['after']).is_file())
        if view in inventory:
            action=f'<a class="see" href="{link}">Compare →</a>'
        else:action='<small>Rendering</small>'
        summary.append([i,ref,name,status,time,guide_link,link,description,limits])
        items.append(f'''<article id="{ref}" class="{status.lower()}">
  <a class="photo" href="{guide_link}" aria-label="Source study {i}"><img src="{img}" loading="lazy" alt=""><small>{time} ↗</small></a>
  <div><span class="tag">{i:02} &nbsp; {status}</span><h2><a href="{guide_link}">{escape(name)}</a></h2>{action}</div>
  <p>{escape(description)}</p><p class="limit">{escape(limits)}</p>
</article>''')
    with (E/'study-log.csv').open('w',encoding='utf8',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(['index','id','study','decision','source_time','local_source','local_comparison','action','limitations'])
        writer.writerows(summary)
    page='''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src 'self' file:; base-uri 'none'">
<meta name="referrer" content="no-referrer">
<title>Tejas Mk1 · From footage to model</title>
<style>
:root{color-scheme:dark;--paper:#0b1218;--ink:#edf4f7;--soft:#acc0ce;--line:#293945;--mint:#98ebd2;--gold:#ffce85}
*{box-sizing:border-box}body{margin:0 auto;padding:24px clamp(18px,4vw,72px) 48px;max-width:1530px;background:var(--paper);color:var(--ink);font:16px/1.47 -apple-system,BlinkMacSystemFont,system-ui,sans-serif}
nav,footer{display:flex;align-items:center;gap:12px 26px;flex-wrap:wrap;padding:0 0 18px;border-bottom:1px solid var(--line)}
b{font-weight:720}nav b{margin-right:auto}a{color:var(--mint);text-decoration:none}
a:hover{text-decoration:underline;text-underline-offset:4px}small,.tag,label,nav b{font:650 12px/1.4 ui-monospace,Menlo,monospace;letter-spacing:.07em;text-transform:uppercase}
h1{font-size:clamp(2rem,4.4vw,4.4rem);letter-spacing:-.048em;line-height:1.03;margin:40px 0 15px}p{margin:0}
header p{font-size:18px;color:var(--soft);max-width:920px}header{margin-bottom:30px}strong{color:var(--ink)}
input{position:absolute;opacity:0}label{display:inline-block;padding:10px 14px;margin:0 5px 14px 0;border:1px solid var(--line);border-radius:6px;cursor:pointer;color:var(--soft)}
input:checked+label{background:var(--mint);color:var(--paper);border-color:var(--mint)}input:focus-visible+label{outline:2px solid var(--gold);outline-offset:3px}
#changed:checked~main article:not(.changed),#kept:checked~main article:not(.kept),#partial:checked~main article:not(.partial){display:none}
article,.legend{display:grid;grid-template-columns:minmax(126px,.66fr) 1fr 1.76fr 1.49fr;gap:clamp(14px,2.15vw,30px);align-items:start}
.legend{color:var(--soft);padding:19px 0 10px}article{border-top:1px solid var(--line);padding:23px 0;font-size:15px;scroll-margin-block:18px}
article:target{background:#10232a;box-shadow:0 0 0 12px #10232a}
h2{font-size:19px;line-height:1.2;letter-spacing:-.025em;margin:6px 0 9px}
h2 a{color:var(--ink)}.limit,.kept .tag{color:var(--soft)}.partial .tag{color:var(--gold)}.changed .tag{color:var(--mint)}
.photo{position:relative;display:block}.photo img{width:100%;aspect-ratio:16/9;display:block;object-fit:contain;background:#132430;border-radius:6px}
.photo small{position:absolute;left:6px;bottom:5px;padding:3px 6px;color:white;background:#071015de;border-radius:4px;font-size:10px}
.see{font-size:14px;font-weight:600}footer{padding-top:20px;border-top:1px solid var(--line);border-bottom:0;font-size:14px}
@media(max-width:850px){article{grid-template-columns:140px 1fr}.legend{display:none}article p{grid-column:1/-1}article p.limit{border-left:2px solid var(--line);padding-left:14px}nav b{flex-basis:100%}}
@media(max-width:460px){article{grid-template-columns:104px 1fr}nav{font-size:14px}label{font-size:11px;padding:9px}h2{font-size:17px}}
</style></head><body>
<nav><b>Tejas Mk1 &nbsp; / &nbsp; H01-V1c</b><a href="markings.html">Paint &amp; details ↗</a><a href="review.html#front/side">Compare models ↗</a><a href="../../../References/Mk1-fZs1dI_lHNo/index.html#time/0">Film index ↗</a><a href="study-log.csv" download>CSV ↓</a></nav>
<header><h1>From footage to model</h1>
<p>One fictional aircraft, <strong>LA-5097</strong>, informed by several Mk1s. Select a photograph for its source study or <strong>Compare</strong> to see the change on the saved model. The 26 entries count photographic questions. Several cover the same part.</p></header>
'''
    for label,count in [('All',26),*[(k,totals[k])for k in ('Changed','Kept','Partial')]]:
        k=label.lower()
        page+=f'<input id="{k}" type="radio" name="group" {"checked" if k=="all" else ""}><label for="{k}">{label} · {count}</label>\n'
    page+='''<main><div class="legend"><small>Aviation Wall</small><small>Study</small><small>Model decision</small><small>Limits and open work</small></div>
'''+'\n'.join(items)+'''
</main>
<footer><a href="review.html#front/side">Open comparison viewer →</a><a href="../../../References/Mk1-fZs1dI_lHNo/README.md">Source notes</a><a href="QA.md">Visual QA notes</a><a href="#top">Back to top ↑</a></footer></body></html>
'''
    if not preview:
        markings(page.split('<title>')[0],inventory)
    (E/'research.html').write_text(page)
    print(totals, 'ready',sum(row[2]in inventory for row in rows))

def markings(meta,inventory):
    """A short visual answer to the livery question using only verified proof pairs."""
    panels=[
        ('paintR','Fuselage','Right side','The yellow arrow, roundel and script survive from H01. Compare the redrawn arch, segmented diamond and revised yellow marks.'),
        ('paintL','Fuselage','Left side','The cheek gains small accents. The rescue border stays simplified. Left-side placement has weaker photographic support.'),
        ('edgeR','Shoulder','Warning marks','Three broken rays sit above the wing lip. The fuselage grille keeps its position. One red stroke touches the arch. A small stray dash remains visible.'),
        ('skinL','Wing','Left upper surface','Ten NO STEP placements reuse the packed lettering. The thin red boundary stays. The exact stencil count is uncertain.'),
        ('skinR','Wing','Right upper surface','Compare the leading-edge orientation and scattered glints. Fastener intervals remain more uniform than in the film.'),
        ('tailR','Fin','Serial and stripe','LA-5097 and the tricolour carry over. The revised diamond and new amber strokes sit lower on the aft skin.'),
        ('tailL','Fin','Opposite side','Check the inherited identity against the right side. Local wear and rivets remain sparse.'),
        ('returnR','Main gear','Numbered cover','The retained 97 follows the reshaped panel. The shorter lower edge reveals more of the diagonal behind the cover.'),
        ('well','Underside','Both numbers','Read both 97s, the four dark slots and the divided inset. The closing seams are still heavy.'),
        ('chin','Nose','Pale panels','The two forward shapes and short strokes are graphic approximations. The footage cannot establish the fine lettering.'),
        ('grilleL','Underside','Grille and panel','A shallow lattice sits among the older lines and dots. Its depth, rib count and exact rim colour are provisional.'),
        ('tankR-pair','Optional tanks','Edge highlight','The lip and upper tone change with light. Tank spacing and artwork are inherited. The red circle and dense print visible on one example remain unresolved.'),
    ]
    page=meta+'''<title>LA-5097 · Paint and small details</title>
<style>
:root{color-scheme:dark;font:16px/1.48 -apple-system,system-ui,sans-serif;background:#0b1218;color:#edf4f7;--mint:#98ebd2;--line:#293945}
*{box-sizing:border-box}body{margin:0 auto;max-width:1560px;padding:24px clamp(16px,4vw,60px) 45px}
nav,footer{display:flex;align-items:center;gap:10px 24px;flex-wrap:wrap;padding-bottom:16px;border-bottom:1px solid var(--line)}
nav b{margin-right:auto}nav b,small,label{font:650 12px/1.4 ui-monospace,Menlo,monospace;text-transform:uppercase;letter-spacing:.065em}
a{color:var(--mint);text-decoration:none}a:hover{text-decoration:underline;text-underline-offset:4px}
h1{font-size:clamp(2rem,4vw,4.2rem);letter-spacing:-.045em;line-height:1.07;margin:36px 0 12px}
p{margin:0;color:#afc2cf}header p{font-size:18px;max-width:960px;margin-bottom:25px}strong{color:white}
input{position:absolute;opacity:0;width:1px;height:1px}label{display:inline-block;padding:10px 15px;border-radius:6px;border:1px solid var(--line);margin:0 6px 8px 0;cursor:pointer}
input:focus-visible+label,a:focus-visible{outline:2px solid #ffce85;outline-offset:3px}
input:checked+label{background:var(--mint);color:#0b1218;border-color:var(--mint)}
#before:checked~main .new,#after:checked~main .old{display:none}
main{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:26px;margin:14px 0 30px}
article{border-top:1px solid var(--line);padding-top:14px;min-width:0}small{color:var(--mint)}
h2{font-size:21px;letter-spacing:-.025em;margin:4px 0 12px}article p{font-size:15px;margin-bottom:9px}
img{display:block;width:100%;aspect-ratio:1.75;object-fit:contain;border-radius:6px;background:#141e27;margin-bottom:14px}
article>a{font-size:14px;font-weight:600}footer{padding-top:20px;border:0;border-top:1px solid var(--line)}
@media(max-width:1024px){main{grid-template-columns:repeat(2,minmax(0,1fr))}nav b{flex-basis:100%}}
@media(max-width:650px){main{grid-template-columns:1fr}header p{font-size:16px}nav{font-size:14px}label{padding:9px 10px}}
</style></head><body>
<nav><b>Tejas Mk1 &nbsp; / &nbsp; Paint and details</b><a href="research.html">All 26 studies ↗</a><a href="review.html#paintR/side">Compare close-ups ↗</a></nav>
<header><h1>LA-5097 in detail</h1><p>One fictional IAF identity, with <strong>97</strong> on both main covers. Switch all twelve views together to see what changed. Select an image to inspect the two models at full size. Notes describe V1c.</p></header>
<input type="radio" id="after" name="version" checked><label for="after">V1c · After</label>
<input type="radio" id="before" name="version"><label for="before">H01 · Before</label><main>'''
    for number,(key,area,title,note) in enumerate(panels,1):
        shot=inventory[key]
        assert all((E/shot[k]).is_file() for k in ('before','after'))
        pair=html.escape('review.html#'+key+'/side')
        photo=' · Photo' if 'ref' in shot else ''
        page+=f'''<article id="{key}"><small>{number:02} &nbsp; {area}</small><h2>{html.escape(title)}</h2>
<a href="{pair}"><img class="new" alt="V1c · {title}" src="{shot['after']}"><img class="old" alt="H01 · {title}" src="{shot['before']}"></a>
<p>{html.escape(note)}</p><a href="{pair}">H01 · V1c{photo} ↗</a></article>'''
    page+='''</main><footer><a href="research.html#skin">Evidence and limits</a><a href="review.html#runR/side">Whole aircraft</a><a href="#top">Back to top ↑</a></footer></body></html>'''
    (E/'markings.html').write_text(page)
if __name__=='__main__':
    import sys
    publish('--partial' in sys.argv)
