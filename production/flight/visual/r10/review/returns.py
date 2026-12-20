"""Inspect both directions in the actual 10 study without changing its timeline."""
from display import *
f=Atlas('10','Gear in both directions')
f.base=variant('10')/'return'
f.base.mkdir(exist_ok=True)
f.meta.update(before='Raising',after='Lowering',sources=f.local(REF/'Gear-17/README.md'),blend=f.local(variant('10')/'Tejas-Mk1-visual-r10.blend'))
seq=[(241,565),(274,532),(289,517),(306,500),(337,469)]
stage=['Down','First part','Middle','Near closure','Stowed']
notes=[
'The main tyres and the twin nose wheels return to their starting locations. Look for a shifted door edge or a changed contact patch.',
'Follow the aft movement of the main tyres and the forward movement of the nose pair on the way up. Read the second image in reverse.',
'Check tyre overlap with the attached cover, the raised body door and the shadow beneath each wheel.',
'The dark opening is strongest at this point. It persists in both directions. The covered tyre still leaves a visible slot.',
'The exterior closes over the stowed wheels. The opposite pose is the starting point for lowering.']
for tag,lens,side_list,steps,detail in [
 ('Side view','down','LR',range(5),'Use the broadside to read the silhouette of the nose and main wheels together.'),
 ('Main wells','well','LR',range(1,4),'Check the exposed tyre, lid edge and the dark recess from below.'),
 ('Lower outline','sil','LR',range(1,4),'Use the outline against the sky to judge the attached cover on the leg.'),
 ('Nose opening','frontWell',[''],range(4),'Check the paired openings and the small overlapping leaves. The nose assembly is unchanged.')]:
 for i in steps:
  up,dn=seq[i]
  for side in side_list:
   nm=lens+side; ax={'L':'Port','R':'Starboard','':'Nose'}[side]
   note=notes[i] if lens=='down'else detail
   title=ax+' · '+stage[i].lower()
   f.panel(tag,nm+str(up),title,ax+' · '+stage[i],note,
        'Two stills of the same 10 artwork at matched phases. The wipe checks the visible return path. It cannot test continuous clearance or real timing.',shot=nm+'@'+str(dn),start='pair')
   pair=f.items[-1]['pairs']['day']
   prior,old=f.pick(nm+'@'+str(up),'day','10')
   curr,now=f.pick(nm+'@'+str(dn),'day','10')
   changes=[k for k in set(old)|set(now) if old.get(k)!=now.get(k)]
   assert sorted(changes)==['frame'],(nm,up,dn,changes)
   assert up+dn==806
   pair.update(before=prior,pose='Frames '+str(up)+' and '+str(dn))
   prior['label']='Raising · '+str(up)
   pair['after']['label']='Lowering · '+str(dn)
   f.matches.append(dict(view=nm,raising=up,lowering=dn,recipe_difference=changes,stills_identical=digest(f.base/prior['url'])==digest(f.base/curr['url'])))
assert len(f.items)==26
Folio.write(f)
page=f.base/'review.html'
s=page.read_text().replace('href="review.md"','href="../review.md#gear-and-cockpit"').replace('href="overview.png">Overview','href="../review.html">Whole aircraft').replace('href="../../flight/','href="../../../flight/').replace('1 / 2 Versions','1 / 2 Directions').replace(' &nbsp; · &nbsp; R Reference','')
page.write_text(s)
dst=f.base/'pictures.json'
info=read(dst)
info.update(page=digest(page),matched=f.matches,note='One file. Opposite directions on the existing review timeline. Every recorded field except the frame number is the same within each pair.')
dst.write_text(json.dumps(info,indent=1)+'\n')
print('Byte-identical pairs',sum(x['stills_identical']for x in f.matches))
