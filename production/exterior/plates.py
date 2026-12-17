"""Captions and removable SVG annotations for the local photo comparisons.
Coordinates use the display grid of each photograph, origin at top left.
A point and label position below are hand-picked locations, never dimensions.
"""
from pathlib import Path
from PIL import Image
from registration import fit
import json
root=Path(__file__).resolve().parents[2]
# A dot lies at the first pair. The second pair places its numbered badge.
plates=[]
def add(key,label,file,credit,marks,note,advice,tanks=True):
    src=root/'References'/file
    with Image.open(src) as image:
        w,h=image.size
        image.verify()
    if key in ('nw','pf'):
        a,b,c,d=(114,302,1710,668)if key=='nw'else(80,132,1840,780)
        W,H=(930,364)if key=='nw'else(940,398)
        scale=W/c
        # Preserve the original aspect ratio through the tiny crop rounding.
        top=b+d/2-H/(2*scale)
        rect=[-a*scale,-top*scale,w*scale,h*scale]
        frame=1 if key=='nw'else 241
        crop=[0,0,W,H]
        info=dict(pixel_grid_width=W,crop=crop,source_crop=[a,top,c,H/scale],
           picks=dict(nose=[164,175],rim=[874,182])if key=='nw'else dict(nose=[875,103],rim=[94,286]),
           method='Two-anchor similarity fit. Wheel points withheld. Same camera as P5-r02.')
    else:
        info=fit(key)
        W=info['pixel_grid_width']
        rect=[0,0,W,h*W/w]
        frame=337 if key in ('v01','v02','v03','v04','event')else 1
        crop=info['crop']
    x0,y0,x1,y1=crop
    assert all(x0<x<x1 and x0<u<x1 and y0<y<y1 and y0<v<y1 for x,y,u,v,t in marks)
    name=f'{key}_{frame:03d}'
    entry=dict(key=key,label=label,ref='../../../References/'+file,credit=credit,
           original=[w,h],image=rect,box=[x0,y0,x1-x0,y1-y0],marks=marks,
           note=note,advice=advice,renders={'new':(name if key in ('nw','pf')else 'new_'+name)+'.png','old':'old_'+name+'.png'})
    if tanks:entry['renders']['opt']='opt_'+name+'.png'
    plates.append((entry,info))
def aw(key,title,stamp,marks,note,limits,tanks=True):
    add('v%02d'%key,'V%02d   ·   '%key+title,'AviationWall/AW_'+stamp+'.jpg',
        'Aviation Wall  /  '+stamp[:5].replace('-',':')+('.5' if stamp.endswith('-5') else ''),marks,note,limits,tanks)

aw(8,'Shoulder and glass','00-34',
   [(369,226,297,175,'Grille on the body'),(431,249,321,309,'Separate tapered recess'),
    (661,269,704,360,'End of the wing root'),(601,208,557,105,'Aft glass and sill')],
   'The root reaches under the aft part of the glass. A separate sloping recess lies below the grille. The old diagonal slash at the mouth has narrowed to a thin divider.',
   'The forward sill still lands farther forward in the render. The slot is subtler here than in the photograph. The camera and the taxi aircraft’s exact fit are uncertain.')
aw(9,'Rear wing level','00-39',
   [(193,308,123,423,'Centre of the opening'),(355,328,398,424,'Fixed ledge at the collar'),
    (467,296,562,383,'Pale strip'),(521,235,610,120,'Two columns of marks')],
   'Follow the ledge from the painted body to the metal collar. The previous junction ended early and high. The revised wing sits lower and the metal liner remains visible.',
   'The upper strip still reads a little high. Camera height changes the overlap with the far wing. The flag and trim are approximate landmarks. The tab count is an art choice.')
aw(6,'Cheek and main cover','00-25',
   [(548,315,619,402,'Inner divider'),(485,319,360,234,'Rounded lip'),
    (321,412,228,507,'Tank end'),(418,458,514,521,'Cover follows the leg')],
   'A flatter inside edge meets a curved return. The tank tip, wheel and marked cover should still read as separate shapes. The surface around the divider remains simplified.',
   'A wheel contact contributed to this camera fit. Use the runway and climb plates for independent wheel-height comparisons. Exposure and lens flare differ.')
aw(5,'Front and stance','00-14',
   [(422,230,302,145,'Rising root line'),(466,350,378,392,'Narrow body gap'),
    (237,393,113,478,'Near tank cap'),(628,305,708,238,'Nose centre')],
   'The upper contour falls gently toward the tips. Look for a clear gap between each main wheel and tank. The offset projection leans away from the centre of the screen.',
   'This camera is off-centre. Outer tips and the fin are cropped. Wheel contacts help fit the view, so it cannot establish track or stance. The reference lamps are bright.')
aw(7,'Bow and offset outline','00-30',
   [(210,161,111,119,'Low crest behind glass'),(466,202,517,120,'Front bow'),
    (749,177,839,128,'Elbow and tip'),(704,325,806,408,'Fine side projection')],
   'The sill is flatter and the end of the dark bent outline catches several short highlights. A blank reflective edge breaks up the coaming under the fixed screen.',
   'The pilot and strong reflected colours obscure the interior. Seat folds and the shape inside the glass are interpretations. This comparison uses the clean configuration.',False)
add('event','D   ·   High rear quarter','Exterior-17/D.jpg','Government of India  /  LA-5022  /  9 Sep 2024',
   [(160,516,208,600,'Metal rim'),(227,522,334,594,'Rear junction'),
    (735,432,630,338,'Long recess'),(821,429,930,529,'Root below the glass')],
   'The top surface, short inner ledge and mouth under the root can be read together. The close V08 and V09 crops show why the two junctions need different treatment.',
   'The camera fit is approximate. The glare on the wing is lighting. The far tip may meet the edge of the crop. The comparison omits unrelated external equipment.',False)
aw(1,'Right profile','03-34',
   [(116,177,219,139,'Stepped cap'),(167,382,210,446,'Low rear stripe'),
    (448,305,392,224,'Dark dorsal blade'),(684,431,792,452,'Tank nose')],
   'Check the shallow spine, the height of the wing at the rear of the body and the tank ends in profile. The low dorsal blade is now seated against the surface.',
   'The very front tip is cropped. The rim and fin cap pull in opposite directions in this fit. Several views appear to be the same LA-5021 pass.')
aw(2,'Left profile','02-49',
   [(210,368,159,305,'Offset projection'),(304,381,330,298,'Aft edge of glass'),
    (526,447,592,486,'Overlapping tank tails'),(669,426,670,360,'Rim')],
   'Compare the shallow rise behind the glass with the two overlapping shapes below the wing. The opposite profile checks how the markings read from the other side.',
   'The aircraft occupies a small part of the source frame. The slight angle changes which tank is seen first. No size or capacity follows from it.')
aw(3,'Banked upper view','02-52-5',
   [(674,209,587,204,'Clipped end'),(431,301,337,246,'Leading sweep'),
    (475,396,564,446,'Inset below grille'),(468,506,344,532,'Visible shell')],
   'The near wing hides much of the body. The far wing end and the raised shoulder are better checks here than the area of the near panel.',
   'This is a banked view with a cropped near tip. A small camera-angle change moves the far tip appreciably. Use the separate full plan to judge symmetry.')
aw(4,'Lower view','03-00',
   [(552,302,458,221,'Rounded rear of shell'),(614,378,714,325,'Belly between forms'),
    (708,433,824,484,'Opposite shell'),(367,377,305,449,'Rear silhouette')],
   'Two grey shells flank the centre of the belly. Compare their rounded front ends and taper at the back. The clean alternative exposes both moving cover outlines.',
   'The tip positions do not coincide exactly. Apparent length is strongly affected by bank and yaw. Other visible items are outside the artwork scope.')
add('nw','NW   ·   Runway','Gear-17/NW_0384.jpg','Nigel Woolley  /  03.84 s  /  apparent LA-5009',
   [(164,175,101,102,'Pale nose point'),(874,182,842,99,'Rim centre'),
    (374,250,292,306,'Nose hub'),(607,246,700,302,'Main hub')],
   'The rendered main hub still falls below the apparent hub in this runway frame. Tyre diameter is close in projection. Both the old and new aircraft retain the same wheel centres.',
   'Only the nose and rim set the fit. Motion blur, angle and compression affect the comparison. Compare PF before interpreting the vertical difference.',False)
add('pf','PF   ·   Climb','Gear-17/PF_0417.jpg','Praneeth Franklin  /  04.17 s  /  apparent LA-5019',
   [(875,103,825,46,'Pale nose point'),(94,286,57,215,'Rim centre'),
    (408,305,493,354,'Near main hub'),(667,245,742,296,'Nose wheels')],
   'The nearer main wheel is much closer to the model in this fit. Together the two profile checks support keeping the stance provisional. No whole-airframe stretch was applied.',
   'Only the nose and rim set the fit. The photograph shows a second overlapping wheel and a pitched aircraft. The model uses the extended pose at frame 241.',False)
def evidence(folder):
    data=dict(method='Photo grids in display pixels. Hand-selected annotations are separate from the correspondence points used to estimate each camera. Errors give projected model landmark minus photo point, in grid pixels. The camera stays fixed across versions. Weak perspective, approximate visual landmarks and no calibrated lens.',views={p['key']:info for p,info in plates})
    target=folder/'registration.json'
    if target.exists():assert json.loads(target.read_text())==json.loads(json.dumps(data))
    else:target.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    return [p for p,info in plates]
