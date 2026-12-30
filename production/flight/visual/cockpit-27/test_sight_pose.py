"""Standalone checks for the seven parked V91 detail captures."""
from copy import deepcopy
import unittest

import numpy as np

import sight_gallery as gallery
import sight_views as views


def capture(job):
    """Build a receipt independently using single-precision camera axes."""
    name,light=job.split('.')
    eye,target,span,aspect=views.DETAIL[name]
    width,samples=next((w,n) for w,n,jobs in views.FRESH.values() if job in jobs)
    forward=np.array(target,dtype=np.float32)-np.array(eye,dtype=np.float32)
    distance=np.linalg.norm(forward)
    forward/=distance
    right=np.cross(forward,[0.,0.,1.])
    right/=np.linalg.norm(right)
    pose=np.eye(4,dtype=np.float32)
    pose[:3,:3]=np.column_stack((right,np.cross(right,forward),-forward))
    pose[:3,3]=np.array(eye)-(0.,0.,.266)
    night=light=='night'
    settings=dict(view=job,frame=1,size=[width,round(width/aspect)],samples=samples,
                  lens=float(36*distance/span),pose=pose.tolist(),
                  world='C08 • Midnight' if night else 'Review • Sea haze',
                  panel=[.633,.279,.698,.263,.205,0.] if night else [.346,.025,.697,.654,.027,0.],
                  lights=[['AREA',watts] for watts in
                          ((.8216,.3884) if night else (3.3264,1.57248,2.55,.135,.135))])
    return dict(settings=settings,matched=gallery.fingerprint(settings),input=[0.,0.],
                moving={k:np.eye(4).tolist() for k in gallery.c09.geometry.MOVING})


class SightPose(unittest.TestCase):
    def reject(self,job,pair):
        # A matching receipt (even on both sides) cannot establish the requested camera.
        pair['matched']=gallery.fingerprint(pair['settings'])
        with self.assertRaises(ValueError):
            gallery.setup(job,pair,{})

    def test_declared_cameras(self):
        for job in views.ADDITIONS:
            with self.subTest(job=job):
                gallery.setup(job,capture(job),{})

    def test_mirrored_pedals_share_size_and_lens_only(self):
        left,right=capture('hoodL.day'),capture('hoodR.day')
        for key in ('size','lens'):
            self.assertEqual(left['settings'][key],right['settings'][key])
        left['settings']['pose']=right['settings']['pose']
        self.reject('hoodL.day',left)

    def test_lap_at_same_eye(self):
        # Rounded scout transform, followed by a lap substitution at the same eye.
        for job in ('rimCheck.day','rimCheck.night'):
            with self.subTest(job=job):
                pair=capture(job)
                s=pair['settings']
                s.update(lens=75.52108765,pose=[
                    [-.60086972,.55833870,-.57202548,2.875],
                    [-.79934669,-.41970378,.42999211,0.],
                    [-.00000002,.71561593,.69849372,2.38999987],
                    [0.,0.,0.,1.]])
                pair['matched']=gallery.fingerprint(s)
                gallery.setup(job,pair,{})
                s['pose']=[[0.,.65619075,-.75459504,2.875],[-1.,0.,0.,0.],
                           [0.,.75459504,.65619075,2.38999987],[0.,0.,0.,1.]]
                self.reject(job,pair)
                s['lens']=13.51723862
                self.reject(job,pair)

    def test_camera_drift_even_with_new_fingerprint(self):
        for job in views.ADDITIONS:
            good=capture(job)
            for field in ('x','y','z','roll','aim','lens','frame','width','height','samples'):
                with self.subTest(job=job,field=field):
                    pair=deepcopy(good)
                    s=pair['settings']
                    if field in ('x','y','z'):
                        s['pose']['xyz'.index(field)][3]+=.001
                    elif field=='roll':
                        for row in s['pose']:
                            row[0],row[1]=row[1],-row[0]
                    elif field=='aim':
                        for row in s['pose']:
                            row[1],row[2]=row[2],-row[1]
                    elif field in ('width','height'):
                        s['size'][int(field=='height')]+=1
                    else:
                        s[field]+=.01 if field=='lens' else 1
                    self.reject(job,pair)

    def test_invalid_pose_or_lens(self):
        job='hoodL.day'
        pose=capture(job)['settings']['pose']
        for key,value in (('pose',pose[:3]),('pose',[row[:3] for row in pose]),
                          ('pose',pose[:3]+[[0.,0.,0.,2.]]),
                          ('pose',pose[:3]+[[0.,float('nan'),0.,1.]]),
                          ('lens',float('inf')),('lens',float('nan')),('lens',None),
                          ('frame',True)):
            with self.subTest(key=key,value=value):
                pair=capture(job)
                pair['settings'][key]=value
                self.reject(job,pair)

    def test_daylight_relabelled_as_night(self):
        day=capture('rimCheck.day')['settings']
        job='rimCheck.night'
        for field in ('world','lights'):
            with self.subTest(field=field):
                pair=capture(job)
                pair['settings'][field]=day[field]
                self.reject(job,pair)

    def test_night_keeps_camera_and_changes_each_light_setting(self):
        day,night='rimCheck.day','rimCheck.night'
        pairs={job:capture(job) for job in (day,night)}
        gallery.check_nights(pairs)
        for field in ('world','lights','panel','pose','lens','frame'):
            with self.subTest(field=field):
                bad=deepcopy(pairs)
                settings=bad[night]['settings']
                if field in ('world','lights','panel'):
                    settings[field]=bad[day]['settings'][field]
                elif field=='pose':
                    settings[field][0][3]+=1e-7
                else:
                    settings[field]+=1
                bad[night]['matched']=gallery.fingerprint(settings)
                with self.assertRaises(ValueError):
                    gallery.check_nights(bad)

    def test_existing_receipt_and_moving_checks(self):
        job='edge.day'
        for field in ('matched','moving','input'):
            with self.subTest(field=field):
                pair=capture(job)
                pair[field]={'matched':'stale','moving':{},'input':[1.,0.]}[field]
                with self.assertRaises(ValueError):
                    gallery.setup(job,pair,{})


if __name__=='__main__':
    unittest.main()
