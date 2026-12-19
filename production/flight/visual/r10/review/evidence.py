"""Project real points from the local artwork alongside manually read photo positions.
Run in the project Python after landmarks.py. Retain the five views of the same pass.
"""
from pathlib import Path
import sys, json, hashlib
import numpy as np
base=Path('production/evidence/mac-visual-r10')
folder=base/'brakes'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
near=read(base.parent/'mac-visual-r08/near/registration.json')
passage=read(folder/'registration.json')
mesh=read(folder/'landmarks.json')
art=read(base/'study.json')
assert mesh['sha256']==art['sha256'] and passage['source']==art['direct_parent_sha256']
# The high rear corner is a point of the panel, not the end of its shadow.
# The short has only a handful of useful pixels on the plate in each frame.
picks=dict(runR=(761,1634),pass18=(247,1125),pass19=(282,1130),pass20=(344,1135),
           pass21=(284,1104),pass22=(241,1080))
other=dict(runR=(896,1847))
def proj(q,p):
    return (np.array(q['translation'])+
        ((np.asarray(p)-[0.,0.,2.02])@np.array(q['basis']).T)[:2]*[q['scale'],-q['scale']])
def photo(k):return near if k=='runR' else passage
def lens(k):return photo(k)['views'][k]
def bounds(k):return [220,1440,960,648] if k=='runR' else lens(k)['crop_xywh']
def fraction(k,p):
    x,y,w,h=bounds(k)
    return [round(100*(p[0]-x)/w,4),round(100*(p[1]-y)/h,4)]
def pixel(k,ang,name):
    if name in ['rear_high','front_low']:
        return (picks if name=='rear_high'else other)[k],mesh['positions'][str(ang)]['R'][name]
    return lens(k)['points'][name],photo(k)['coordinates'][name]
def pins(k,ang):
    tags=[('rear_high','Rear corner'),('front_low','Front corner'),('aftBarR','Fixed strip')] if k=='runR' else [
        ('rear_high','Rear corner'),('rim','Exhaust rim'),('radome','Nose'),('canopy','Canopy')]
    return [[tag,*fraction(k,point),*fraction(k,proj(lens(k),xyz))]for n,tag in tags
        for point,xyz in [pixel(k,ang,n)]]
def check(k,rec):
    q=lens(k)
    assert rec['type']=='ORTHO' and rec['frame']==1
    assert np.max(np.abs(np.array(rec['transform'])[:3,:3]-np.array(q['basis']).T))<.000005
    assert np.max(np.abs(np.array(rec['transform'])[:3,3]-q['eye']))<.00001
    x,y,w,h=bounds(k)
    shift=[(.5*w+x-q['translation'][0])/w,(q['translation'][1]-y-.5*h)/w]
    assert abs(rec['span']-w/q['scale'])<.00002
    assert np.max(np.abs(np.array(rec['shift'])-shift))<.000005
def offsets():
    data={}
    for k,pt in picks.items():
        data[k]={'clicked':pt}
        for method in ['views','alternative']:
            q=photo(k)[method][k]
            value={a:np.round(proj(q,pt3['R']['rear_high'])-pt,2).tolist()
                   for a,pt3 in mesh['positions'].items()}
            data[k][method]=value
            print(k,method,'closed',value['0'],'raised',value['50'])
    return dict(art=mesh['sha256'],script=sha(__file__),model_points=sha(folder/'landmarks.json'),
        video_fit=sha(folder/'registration.json'),profile_fit=sha(base.parent/'mac-visual-r08/near/registration.json'),
        deltas=data,note='Offsets in native source pixels. Positive is right and down. Clicks are approximate and become ambiguous as the face turns edge-on. The same corner and the same pose are used in every camera. Neither fit used the brake. The alternate projection is a sensitivity check and has no separate render. Different angles of one run are correlated. No real dimensions, kinematics or settings follow from these numbers.')
if __name__=='__main__':
    report=offsets()
    with (folder/'offsets.json').open('x')as stream:json.dump(report,stream,indent=1);stream.write('\n')
