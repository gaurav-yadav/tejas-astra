"""Prepare the side-by-side viewer. Only artist renders are included in the
bundle. The browser reads the original photographs locally with the exact
same image-plane rectangles. Run from the project root with project Python.
"""
from pathlib import Path
from PIL import Image
import json,hashlib,math
E=Path('production/evidence')
P=E/'mac-visual-r28'
dest=P/'views'
dest.mkdir(exist_ok=True)
here=Path(__file__).parent
read=lambda f:json.loads(f.read_text())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
src={v:E/f'mac-visual-r{v}' for v in (27,28)}
studies={v:read(p/'study.json')for v,p in src.items()}
raw={v:Path('.research')/d['revision']/'shots'for v,d in studies.items()}
for v,d in studies.items():
    assert sha(src[v]/d['file'])==d['sha256']==read(src[v]/'reopen.json')['sha256']
assert studies[27]['sha256']==studies[28]['direct_parent_sha256']
# x, visible crown and possible bottom edge at original comparison grid size.
# Estimates include the ambiguous few pixels where shadow meets rubber.
photos={
    'runR':['LA-5021 · Right','AFP / Bengaluru', [916,417,449],2,
            'The lit boxes sit ahead of a broad diagonal. Follow the gap from the short pale panel down to the tyre. The model wheel still reads slightly forward and lower.',['Finish-19f','https://www.scmp.com/week-asia/politics/article/3360123/why-india-turning-retired-jets-sustain-its-depleted-air-force']],
    'runL':['LA-5021 · Left','Careers360', [400,338,365],2,
            'The opposite side shows the diagonal behind the short face. The lower fork and the height above the ground still differ. Both profiles depict the same aircraft.',['Finish-19f','https://news.careers360.com/afcat-2025-registration-from-june-2-afcat-cdac-in-for-284-flying-ground-staff-posts']],
    'hal':['LA-5018 · Factory','HAL / SP18', [385,345,374],2,
           'The wheel size agrees more closely here. The larger forward panel is down in the photo. The saved parked pose keeps that panel closed. Compare the bare upright and different loading.',['Finish-19','https://commons.wikimedia.org/wiki/File:HAL_Tejas_SP18_fresh_off_the_production_line.jpg']],
    'nw':['LIMA · Runway','Nigel Woolley / 3.84 s', [373,240,260],2,
          'Apparently LA-5009. The near-profile fit is almost parallel to the floor, which disappears in this projection. Use the locked floor cameras to judge contact.',['Gear-17','https://www.youtube.com/watch?v=2BkQXDwDsfQ&t=3s']],
    'pf':['Departure · Climb','Praneeth Franklin / 4.17 s',[667,234,256],2,
          'Free pose, frame 241. The reference shows a flatter diagonal and longer exposed portion below the lamps. Compression, angle and the small image limit confidence.',['Gear-17','https://www.youtube.com/watch?v=4y6Wn_BEPbA&t=4s']]}
repeats={
    'rollR':[(1,'Parked'),(205,'Rising'),(217,'Raised')],
    'rollL':[(1,'Parked'),(589,'Settling'),(601,'Down')],
    'lowR':[(241,'Low right')],'lowL':[(241,'Low left')],
    'quarterR':[(289,'Folding')],'quarterL':[(517,'Returning')],
    'caseR':[(324,'Last gap')],'caseL':[(482,'Opening')],
    'under':[(337,'Stowed')],'cross':[(157,'First turn'),(181,'Opposite turn')]}
ui={'studies':{v:d['sha256']for v,d in studies.items()},'photos':{},'details':{}}
records={}
def export(v,frame,key,title,folder,output,check,field):
    stem=key+('Rake'if key.startswith('joined')else '')+f'-{frame:04d}'
    origin=raw[v]/folder
    file=origin/(stem+'.png')
    rec=read(file.with_suffix('.json'))
    assert rec['source']==studies[v]['sha256'] and rec['image']==sha(file)
    assert rec[field]==sha(check) and rec['lens']==key and rec['frame']==frame
    target=dest/f'{v}-{output}.webp'
    with Image.open(file)as im:
        assert list(im.size)==rec['size']and im.mode=='RGB'
        if not target.exists():im.save(target,method=3,lossless=True)
        with Image.open(target)as image:assert image.convert('RGB').tobytes()==im.tobytes()
    rec.update(webp=sha(target))
    records[target.name]=rec
    return rec
for key,(title,credit,pick,uncert,note,citation) in photos.items():
    f=241 if key=='pf'else 1
    item=ui['photos'][key]=dict(title=title,credit=credit,frame=f,photo_pick=pick,uncertain=uncert,note=note,
        source=citation[1],ledger='../../../References/'+citation[0]+'/README.md',tyres={})
    for v in src:
        full=export(v,f,key,title,'stance',key+'-wide',here.parents[2]/'motion/stance/profile.py','capture')
        zoom=export(v,f,key,title,'portion27'if v==27 else 'portionc',key,here/'crop.py','capture')
        assert zoom['parent']==sha(raw[27]/'stance'/f'{key}-{f:04d}.json')
        # Reassigning a saved float matrix in Blender decomposes it into
        # channels. Check the resulting matrix before accepting a subregion.
        a,b=zoom['field'],full['transform']
        assert all(u[3]==v[3]for u,v in zip(a,b))
        assert max(abs(p-q)for row,r in zip(a,b)for p,q in zip(row,r))<2e-7
        if v==27:
            original=Path('References')/full['photo']
            assert sha(original)==full['photo_digest']
            with Image.open(original)as ref:width,height=ref.size
            item.update(photo='../../../'+str(original),original=[width,height],crop=full['crop'],grid=full['grid'],
                        rect=zoom['rect'],projection=full['type'],side='R'if key in ('runR','pf')else 'L')
            old=full
            previous=zoom
        else:
            for k in ['size','grid','photo_digest','crop','transform','type','shift','root_z','floor','span','lens_mm','samples','points']:
                if k=='points':
                    assert all(old[k][t]==full[k][t] for t in old[k] if t!='nose'),key
                else:assert old[k]==full[k],(key,k)
            for k in ['rect','grid','size','scale','field','samples','floor']:assert previous[k]==zoom[k]
        ft=full['tyres']['Front'+item['side']]
        item['tyres'][v]=dict(centre=ft['centre'],box=ft['box'],height=ft['height'])
    a,b=(item['tyres'][v]['height'] for v in src)
    assert abs(b/a-.1875/.225)<.007
    print(key,pick[2]-pick[1],a,b,flush=True)
for key,choices in repeats.items():
    for f,title in choices:
        stem=key+f'-{f:04d}'
        for v in src:
            meta=export(v,f,key,title,'stance-near',stem,here/'near.py','wrapper')
            if v==27:old=meta
            else:
                for t in ['field','transform','world_camera','root_z','samples','floor','size','tanks','projection','light','lens']:
                    assert meta[t]==old[t],(stem,t)
        ui['details'][stem]=dict(title=title,frame=f,anchor=meta['anchor'],key=key)
for key,title in [('plan','Full underside'),('belly','Both bays'),('joinedL','Grazing left'),('joinedR','Grazing right')]:
    stem=key+'-0337'
    for v in src:
        meta=export(v,337,key,title,'underside',stem,here/('full.py'if key=='plan'else 'belly.py'),'wrapper')
        if v==27:old=meta
        else:
            for t in ['field','transform','world_camera','root_z','samples','floor','size','tanks','projection','light','lens']:
                assert meta[t]==old[t],(stem,t)
    ui['details'][stem]=dict(title=title,frame=337,anchor=meta['anchor'],key=key)
assert len(records)==58
(P/'views.js').write_text('const evidence='+json.dumps(ui,ensure_ascii=False,indent=1)+'\n')
(P/'captures.json').write_text(json.dumps(dict(package=sha(Path(__file__)),records=records,views=sha(P/'views.js')),indent=1)+'\n')
