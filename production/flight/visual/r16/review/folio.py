"""Collect selected renders. Keep local reference pixels out of the distribution.
Independently picked screen-space correspondences are recorded on native grids.
"""
import hashlib,sys,json,copy
from pathlib import Path
import numpy as np
from PIL import Image
here=Path(__file__).resolve().parent
flight=Path('production/flight')
base=Path('production/evidence')
ev=base/'mac-visual-r16'
out=ev/'views'
out.mkdir(exist_ok=True)
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
load=lambda p:json.loads(p.read_text())
save=lambda name,o:(ev/name).write_text(json.dumps(o,indent=1,ensure_ascii=False)+'\n')
sys.path.insert(0,str(here.parents[1]/'r10/review'))
import spacing
d={}
data={}
full={}
for v in (15,16):
    src=base/f'mac-visual-r{v}'
    d[v]=sha(src/f'Tejas-Mk1-visual-r{v}.blend')
    assert d[v]==load(src/'reopen.json')['sha256']==load(src/'study.json')['sha256']
assert load(ev/'study.json')['direct_parent_sha256']==d[15]
for k in ('edge','motion','wing'):
    assert load(ev/(k+'-check.json'))['sha256']==d[16]
cameras={}
coverage={}
def add(v,folder,script,keys=None):
    tag=Path(f'.research/mac-visual-r{v}/shots')/folder
    for path in sorted(tag.glob('*.png')):
        name=path.stem
        lens=name.split('-')[0]
        if keys and lens not in keys:continue
        if folder in ('inspect','join','joind') and lens.endswith('Plus'):continue
        if lens=='stern':continue
        m=load(path.with_suffix('.json'))
        assert m['source']==d[v] and sha(path)==m['image']
        if not script:
            assert m['persistence']==False and m['wrapper']==sha(here.parents[1]/'r12/review/fresh.py')
            assert m['capture']==sha(flight/'motion/capture.py')
        else:
            assert m['capture']==sha(here/(script+'.py'))and m['base']==sha(flight/'motion/capture.py')
        if 'temporary_brakes'in m:
            assert (folder=='stress')==m['temporary_brakes']==lens.endswith('Plus')
            assert set(m['angles'].values())=={50 if m['temporary_brakes']else 0}
        if 'photo'in m:
            assert sha(Path('References')/m['photo'])==m['photo_digest']
            assert sha(m['origin'])==m['registration']
        im=Image.open(path)
        assert im.size==tuple(m['size'])
        output=out/f'{v}-{name}.webp'
        im.save(output,quality=94,method=5,exact=True)
        colors=im.mode=='RGBA'
        if colors:
            plane=np.asarray(im)[:,:,3]
            assert np.array_equal(plane,np.asarray(Image.open(output))[:,:,3])
            if lens in ('riseL','riseR'):
                if lens=='riseL':plane=plane[:,::-1]
                zones={'top':plane[143:185,164:229],'foot':plane[533:571,249:406]}
                coverage.setdefault(name,{})[v]={k:dict(under_half=int(np.sum(a<128)),clear=int(np.sum(a==0)))for k,a in zones.items()}
        key=lens+'-'+str(m['frame'])
        meta=data.setdefault(key,dict(camera=lens,frame=m['frame'],size=m['size'],alpha=colors))
        assert str(v)not in meta
        meta[str(v)]=str(output.relative_to(ev))
        if 'photo'in m:
            meta.update(photo=m['photo'],crop=m['crop'])
        full[str(output.relative_to(ev))]=dict(m,webp=sha(output))
        common={a:m.get(a)for a in ['size','samples','frame','lens','span','shift','transform','photo','crop','light','angles','temporary_brakes']}
        if key in cameras:assert cameras[key]==common,key
        else:cameras[key]=common
for v,fin,detail,join,strip in [(15,'fin','registered','join','prior'),(16,'find','confirm','joind','stripsd')]:
    add(v,fin,'profiles',{'finL','finR'})
    add(v,detail,'matches',set('MPVRLAB'))
    add(v,join,'edges')
    add(v,strip,None)
add(16,'inspect','edges')
add(16,'stress','challenge')
assert len(data)==104 and len(full)==147,(len(data),len(full))
save('captures.json',dict(sources=d,script=sha(__file__),stills=full))
save('coverage.json',dict(sources=d,regions='1280 by 746 native coverage masks. Right as drawn. Mirror left for matching indices. Count alpha below 128, then zero, in x[164,229) y[143,185) and x[249,406) y[533,571). These regions measure local coverage, not seam width or physical clearance.',samples=coverage))
# Upper rear, upper front, lower front, lower rear, picked separately on each crop.
fins={'finR-1':[[[117,195],[263,195],[363,600],[190,594]],
    [[116,278],[210,278],[456,702],[212,700]],[[116,278],[289,278],[404,702],[212,700]]],
      'finL-1':[[[250,72],[206,71],[183,184],[231,186]],
    [[814,252],[741,252],[554,584],[744,582]],[[814,252],[678,252],[596,584],[744,582]]]}
def outline(points):
    a,b,c,d=points
    return dict(corners=points,forward_drift=round(abs(b[0]-c[0])/(c[1]-b[1]),3),
            top_to_base=round(abs(b[0]-a[0])/abs(d[0]-c[0]),3))
landmarks={}
for key,views in fins.items():
    meta=data[key]
    meta['vectors']=[]
    landmarks[key]={}
    for n,pts in zip(('source','15','16'),views):
        grid=meta['crop'][2:]if n=='source'else meta['size']
        landmarks[key][n]=dict(grid=grid,**outline(pts))
        meta['vectors'].append([[x/grid[0]*100,y/grid[1]*100]for x,y in pts])
delta={'M':[276,305],'P':[255,255],'V':[422,259]}
offset={}
for name,new in delta.items():
    key=name+('-1' if name=='V'else'-337')
    photo,previous=spacing.points[name]
    next_image=copy.deepcopy(previous)
    next_image[3]=new
    offset[name]=dict(grid=spacing.grids[name],source=spacing.record(photo),
             prior=spacing.record(previous),selected=spacing.record(next_image))
    meta=data[key]
    if name=='V':
        # The smaller V09 detail cuts off the front of the brake. Only plot its two local picks.
        w,h=531,330
        marks=[spacing.photo_v,spacing.after_v,[(253,211),(234,252)]]
    else:
        w,h=spacing.grids[name]
        marks=[[row[i]for i in (0,1,3)]for row in (photo,previous,next_image)]
    meta['vectors']=[[[x/w*100,y/h*100]for x,y in row]for row in marks]
save('projections.json',dict(sources=d,shape=landmarks,offset=offset,
    fin_method='Upper aft, upper forward, lower forward, lower aft in image pixels. Absolute change of forward-edge x divided by its y span. Upper to lower projected widths at the chosen corners. The cap shadow and lower step make the choice ambiguous.',
    strip_method='See 10 brakes/spacing.json. Same stationary cameras. Carry forward the rough panel picks on unchanged geometry. Re-pick the light centres. V09 detail moves about 88 pixels right and 7 up on the 531 grid. Transfer to the wider 883 grid using crops of 900 and 3516.83 pixels respectively. The corner test samples all sign combinations of three-pixel offsets at four points and omits parallax, uncertainty in the cameras and the surfaces at different depths. It is not a confidence interval.',
    inherited=sha(base/'mac-visual-r10/brakes/spacing.json'),calculation=sha(spacing.__file__)))
(ev/'views.js').write_text('const shots = '+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n')
print(len(data),len(full),{k:[m[b]['strip']for b in ('source','prior','selected')]for k,m in offset.items()})
print({k:[(o['forward_drift'],o['top_to_base'])for o in m.values()]for k,m in landmarks.items()})
