"""Column clearance between projected rocker and console silhouettes.

All distances in this report are vertical image pixels. A negative value
means the two outlines overlap in projection, irrespective of depth. Neither
the panel angle nor the camera of the actual aircraft can be inferred here.
"""
from pathlib import Path
import json

import numpy as np

SOURCE=Path(__file__).resolve().parents[4]/'production/evidence/cockpit-08/captures.json'
VIEWS=('instruments','lap','pilot','left','right')


def outline(obj,cam):
    w,h=cam['size']
    verts=np.asarray(obj['v'])
    inv=np.linalg.inv(cam['pose'])
    xyz=verts@inv[:3,:3].T+inv[:3,3]
    if not np.all(xyz[:,2]<0):
        raise ValueError("Object crossed camera plane")
    px=xyz[:,:2]*np.array([1.,-1.])*(-w/36*cam['lens']/xyz[:,2:3])+np.array([w,h])*.5
    faces=np.asarray(obj['f'])
    # Orient all edges left-to-right before sampling column centres.
    # The result must be independent of face winding and open boundaries.
    begin=px[faces.ravel()]
    end=px[np.roll(faces,1,axis=1).ravel()]
    flip=(end[:,0]<begin[:,0])[:,None]
    begin,end=np.where(flip,end,begin),np.where(flip,begin,end)
    valid=(end[:,0]>begin[:,0]+1.e-8)&(begin[:,0]<w)&(end[:,0]>0)
    begin,end=begin[valid],end[valid]
    low=np.full(w,-np.inf)
    top=np.full(w,np.inf)
    idx=np.arange(w,dtype=float)+.5
    starts=np.searchsorted(idx,begin[:,0])
    counts=np.searchsorted(idx,end[:,0])-starts
    col=np.repeat(starts-np.cumsum(counts)+counts,counts)+np.arange(counts.sum())
    rows=np.repeat(begin[:,1],counts)+(idx[col]-np.repeat(begin[:,0],counts))*np.repeat(
       (end[:,1]-begin[:,1])/(end[:,0]-begin[:,0]),counts)
    np.maximum.at(low,col,rows)
    np.minimum.at(top,col,rows)
    return top,low


def spacing(rocker,deck,cam):
    _,bottom=outline(rocker,cam)
    top,_=outline(deck,cam)
    gap=top-bottom
    gap[(bottom<0)|(bottom>=cam['size'][1])|(top<0)|(top>=cam['size'][1])]=np.inf
    k=gap.argmin()
    if not np.isfinite(gap[k]):
        raise ValueError('No shared rocker / console sightline')
    return dict(gap_px=round(float(gap[k]),2),x=k+.5,
                rocker_bottom=round(float(bottom[k]),2),panel_top=round(float(top[k]),2))


def from_scene(scene):
    import bpy
    scene.frame_set(1)
    deps=bpy.context.evaluated_depsgraph_get()
    cameras=json.loads(SOURCE.read_text(encoding='utf-8'))['pairs']

    def geometry(name):
        obj=scene.objects[name].evaluated_get(deps)
        get=obj.matrix_world
        return dict(v=[list(get@point.co) for point in obj.data.vertices],
                    f=[list(t.vertices) for t in obj.data.loop_triangles])

    result={'rockers':{},'shelf':{}}
    for side,label in (('L','left'),('R','right')):
        rocker=geometry('H01 • '+label+'  /  Three rockers')
        shelf=geometry('H01 • '+label+'  /  Shelf and fixings')
        deck=geometry('SM_TJ_In_SidePanel_'+side)
        keys=result['rockers'][side]={}
        base=result['shelf'][side]={}
        for name in VIEWS:
            cam=cameras[name+'.day']['settings']
            if cam['frame']!=1 or cam['size']!=[3440,1440]:
                raise ValueError('Unexpected seated framing')
            keys[name]=spacing(rocker,deck,cam)
            base[name]=spacing(shelf,deck,cam)
    return result
