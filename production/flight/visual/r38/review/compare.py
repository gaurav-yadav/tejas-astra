"""Project corner points on the visible side of each display. The old
pin uses the corner of the active plane. The new pin uses the diagonal
point on the rounded inside edge. The common key is independent of both.
"""
from pathlib import Path
import sys,math,numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'r34/review'))
from compare import compare,stack,sha,read,base

stack=stack+['retract','rest']
prior=read(base/'mac-visual-r35/fit-check.json')
study=read(base/'mac-visual-r38/study.json')
edits=study['changes']
aperture=read(base/'mac-visual-r38/aperture-check.json')
assert study['sha256']==aperture['source']
assert sha(here.parent/'pass_art.py')==aperture['script']
assert sha(here/'aperture.py')==aperture['method']
# Full-frame pixels picked by eye. LIMA corners are in deep shade
# and the first point on the vacant right is affected by glare.
marks={
 'port':[(368,349),(368,533),(460,548)],
 'star':[(1011,320),(1043,471),(963,500)],
 'lima':[(1034,921),(1033,1042),(964,1054)],
 'vacantL':[(175,420),(177,533),(236,551)],
 'vacantR':[(646,461),(618,566),(560,576)]}
def project(d,point):
    m=np.array(d['transform'])
    a=(np.array(point)-m[:3,3])@m[:3,:3]
    w,h=d['size'];dx,dy=d['shift']
    assert a[2]<0.
    p=a[:2]/-a[2]*d['lens_mm']*w/36.*np.array([1.,-1.])+np.array([w*(.5-dx),h*.5+w*dy])
    return p.round(2).tolist()
def point(u,t,d):
    a=math.radians(11)
    return [3.422+.001*(t*math.sin(a)-d*math.cos(a)),-u*.001,2.38+.001*(t*math.cos(a)+d*math.sin(a))]
def guides(k):
    left=k in ('port','vacantL')
    sg=-1 if left else 1
    side='left' if left else 'right'
    key=prior['sides']['L' if left else 'R']['landmarks']['rows']['lower'][2]
    u,t,z=edits['inserts'][side]['centre']
    h,r,d=edits['profile_art'][-2]
    rows=[]
    for n in [37,38]:
        data=read(Path('.research')/f'mac-visual-r{n}'/'shots/edges37'/(k+'-0001.json'))
        assert data['source']==(study['direct_parent_sha256']if n==37 else study['sha256'])
        reach=57.25 if n==37 else h-r*(1.-math.sqrt(.5))
        pts=[point(u+sg*reach,t+sign*reach,z+(0 if n==37 else d))for sign in (1,-1)]
        rows.append([project(data,p)for p in pts+[key]])
    x,y,*_=data['crop']
    return [[a-x,b-y]for a,b in marks[k]],rows,['Upper outer corner','Lower outer corner','Middle key']
if __name__=='__main__':compare(38,stack,guides,__file__,'edges37')
