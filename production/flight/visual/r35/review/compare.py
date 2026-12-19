"""Five pairs of independent manual photo picks and projected model marks.
Each model version uses its own actual geometry in its matched camera.
Ratios describe appearances in one projection, never physical dimensions.
"""
from pathlib import Path
import json,sys,hashlib,math
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'r34/review'))
from compare import compare,stack,sha,read,base
target=base/'mac-visual-r35'
check=read(target/'fit-check.json')
assert check['script']==sha(here/'fit.py')
# Left and right ends of the lower square row, centre of the window
# divider and approximate centres of the two circular-key columns.
picks={
    'port':[[206,282],[312,279],[110,146],[149,177],[359,167]],
    'star':[[153,236],[248,222],[297,66],[89,139],[280,112]],
    'lima':[[171,308],[243,311],[324,210],[136,235],[282,244]],
    'vacantL':[[148,222],[218,223],[71,115],[110,161],[258,164]],
    'vacantR':[[107,223],[172,232],[265,144],None,[222,178]]}
def project(d,point):
    m=np.array(d['transform'])
    a=(np.array(point)-m[:3,3])@m[:3,:3]
    w,h=d['size'];dx,dy=d['shift']
    assert a[2]<0.
    return a[:2]/-a[2]*d['lens_mm']*w/36.*np.array([1.,-1.])+np.array([w*(.5-dx),h*.5+w*dy])
def ratio(points):
    return round(math.dist(points[0],points[1])/math.dist(points[3],points[4]),4)
def estimate(k):
    side='L'if k in ('port','vacantL')else'R'
    refs=picks[k]
    result=dict(photo=refs,photo_ratio=ratio(refs)if refs[3]else None,projections={})
    for n,s in [(34,check['parent']),(35,check)]:
        d=read(Path('.research')/f'mac-visual-r{n}'/'shots/bank'/(k+'-0001.json'))
        assert d['source']==s['source']
        a=s['sides'][side]['landmarks'];row=a['rows']['lower']
        group=[row[0],row[-1],a['divider']]
        px=[project(d,p)for p in group]+[np.mean([project(d,p)for p in column],axis=0)for column in a['rings']]
        w,h=d['size'];x,y,cw,ch=d['crop']
        loc=[(q*np.array([cw/w,ch/h])).round(2).tolist() for q in px]
        windows=[(project(d,q)*np.array([cw/w,ch/h])+[x,y]).round(2).tolist()for q in a['windows']]
        delta=np.array(loc)[2]-np.array(refs[2])
        result['projections'][n]=dict(camera_points=[q.round(1).tolist()for q in px],
            photo_crop_units=loc,ratio=ratio(px),delta_divider_px=delta.round(2).tolist(),windows_in_full_frame=windows)
    return result
studies={k:estimate(k)for k in picks}
def marks(k):
    d=studies[k]
    return d['photo'][:3],[p['camera_points'][:3]for p in d['projections'].values()],['first lower key','fifth lower key','window divider']
if __name__=='__main__':
    compare(35,stack,marks,__file__)
    report=dict(source=check['source'],parent=check['parent']['source'],script=sha(__file__),
        basis='First to fifth lower square-key centre span divided by the distance between the two side columns of round keys. Native pixels within each crop. Approximate manual photo picks. Model points are projected from the actual saved keys and divider. The two column centres use mean projected positions. Direction of positive y is down. Residual is model minus photo, expressed in photo crop pixels.',
        limit='The inner column is hidden at DDR right, so its photo ratio is omitted. Correlated views. No lens correction, partly obscured side columns, exposure and alignment differences. Ratios deserve at most two decimal places and the uncertainty is several percentage points.',views=studies)
    (target/'alignment.json').write_text(json.dumps(report,indent=1)+'\n')
