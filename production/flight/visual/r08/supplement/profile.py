"""Attach unmodified photographs and removable landmarks to the late check.
Do not move a photo camera to favour the result of an edit.
"""
from pathlib import Path
import json,sys,math
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from atlas import *
near=variant('08')/'near'
d=read(near/'registration.json')
def display(k,p):
    x,y,w,h=d['views'][k]['crop_xywh']
    return [round(100*(p[0]-x)/w,3),round(100*(p[1]-y)/h,3)]
def plate(k):
    q=d['views'][k]
    return ref('Finish-19f/'+q['file'], 'R21 · AFP • LA-5021' if k=='runR' else 'L21 · LA-5021',q['crop_xywh'],True)
def pins(k,coords=None):
    q=d['views'][k];end=k[-1]
    results=[]
    for name,title in [('fin','Crown'),('foot','Fin foot'),('round'+end,'Roundel'),('bar'+end,'Forward strip'),('main'+end,'Main hub')]:
        a=q['points'][name]
        if coords is not None and name in coords:
            b=projection(q,coords[name])
        else:b=np.array(a)+q['errors_render_minus_photo'][name]
        results.append([title,*display(k,a),*display(k,b)])
    return results
def projection(q,v):
    return np.array(q['translation'])+((np.array(v)-[0,0,2.02])@np.array(q['basis']).T)[:2]*[q['scale'],-q['scale']]
def check(k,record):
    q=d['views'][k]
    r=record
    assert r['type']=='ORTHO' and r['frame']==1
    assert np.max(np.abs(np.array(q['basis']).T-np.array(r['transform'])[:3,:3]))<.000005
    assert abs(q['span']-r['span'])<.00002
    assert np.max(np.abs(np.array(q['eye'])-np.array(r['transform'])[:3,3]))<.00001
    assert np.max(np.abs(np.array(q['shift'])-np.array(r['shift'])))<.000005
    assert sha_ok(k)
def sha_ok(k):
    q=d['views'][k]
    return digest(plate(k)['file'])==q['photo_sha256']
def more():
    f=Atlas('08','07 + 08 · Independent views')
    f.base=near
    f.meta.update(before='Original turn',after='Other framing',sources=f.local(REF/'Finish-19f/README.md'),blend=f.local(variant('06')/'Tejas-Mk1-visual-r06.blend'))
    for k,title,caveat in [('runR','Starboard · AFP','A line trails behind the tail. Panels behind the wing stand open and the visible load differs. The clean model retains its parked stance.'),('runL','Port','This second image shows the same serial. The photographer and exposure date are uncertain. Individual items overlap the underside of the wing.')]:
        q=d['views'][k];shot=f.index.keys['06',k+'@1-day.png'];rec=read(shot[0])
        assert rec['near_registration']==digest(near/'registration.json') and rec['script']==digest(near_code/'runway.py')
        check(k,shot[1]['recipe'])
        f.panel('LA-5021',k,title,title+' · held-out fin',
          'Switch off the pins for the silhouette, then slide from the original to the 06 study. The top is low while the rear foot lies close. The pale strip sits too high. The scale and orientation use the opaque nose, the metal rim and the displacement between main hubs.',
          caveat+' The camera approximates a long lens. The crown, foot, roundel, insert and absolute hub positions were withheld.',shot=k+'@1',photo=plate(k),marks=pins(k))
    for side,name in [('L','Left'),('R','Right')]:
        for key,label,deg,angle in [('wide','Wider',144,112),('cross','115°',115,92),('glance','95°',95,92)]:
            title=key+side
            f.panel('From the seat',title,name+' · '+label,name+' shoulder · '+str(deg)+'° turn',
                'The original view is a 144° turn and 92° horizontal field. The second has a '+str(deg)+'° turn and '+str(angle)+'° horizontal field. Both are at the same point, pitched down 11°. Look at the headrest edge against the outside view.',
                'These view directions are deliberate inspection choices. There is no measurement of head travel. The horizon and headrest are provisional. The forward eye is unchanged.',
                lights='day' if key=='glance' else 'day night',start='pair')
            for light,pair in f.items[-1]['pairs'].items():
                before,r=f.pick('turn-'+side,light,'06')
                right,cur=f.pick(title,light,'06')
                assert r['frame']==cur['frame']==1 and r['light']==cur['light']==light
                assert all(abs(a[3]-b[3])<.00001 for a,b in zip(r['transform'],cur['transform']))
                assert abs(math.degrees(2*math.atan(18/r['lens_mm']))-92)<.001
                assert abs(math.degrees(2*math.atan(18/cur['lens_mm']))-angle)<.001
                pair['before']=dict(**{**before,'label':'144° turn · 92° field'})
                pair['after']=dict(**{**right,'label':str(deg)+'° turn · '+str(angle)+'° field'})
    Folio.write(f)
    page=near/'review.html'
    s=page.read_text().replace('href="overview.png">Overview','href="../review.html">Whole aircraft').replace('href="../../flight/','href="../../../flight/')
    s=s.replace("['pair','wipe','before','after']","['pair','before','after']").replace('1 / 2 Versions','1 / 2 Views').replace('W Wipe','Photo overlay')
    page.write_text(s)
    rec=read(near/'pictures.json')
    rec.update(page=digest(page),references=f.refsha,note='Two separately fitted photographs. Eye pairs alter the angle or field of view, with fixed eye point and tilt. A comparison slider is offered only for the fitted photographs.')
    (near/'pictures.json').write_text(json.dumps(rec,indent=1)+'\n')
near_code=Path(__file__).resolve().parent
if __name__=='__main__':more()
