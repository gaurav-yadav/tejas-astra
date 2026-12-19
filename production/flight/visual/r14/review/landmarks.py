"""Match the static airframe, keeping wheel centres out of the camera fit.
The older PF view reuses the project's 860 x 356 marked crop and the span method
in gear_views.py. The LIMA views are estimated separately from fixed silhouettes.
"""
from pathlib import Path
import numpy as np

origin=np.array([-6.58,0,2.02])
nose=np.array([6.6,0,1.73])
points=np.array([nose,origin,[-5.84,0,4.486],[-4.39,4.1,1.791],[2.97,0,2.98]])
frames={}
for time,pose,n,e,span,tyres in [
 (75,241,(749,119),(178,248),(-431,18),[(336,299),(456,296),(591,256)]),
 (90,268,(697,132),(211,247),(-436,26),[(336,284),(442,277),(575,253)]),
 (99,277,(677,134),(225,246),(-437,28),[(336,270),(432,263),(566,250)]),
 (107,285,(658,136),(234,247),(-436,25),[]),
 (117,294,(637,140),(245,247),(-429,29),[]),
 (125,303,(624,144),(250,245),(-418,15),[])]:
    frames['T'+str(time)]=dict(source=f'Gear-17/PF_{time:03d}.jpg',layout=(860,356),
          crop=(562,242,1140,472),time=time/10,pose=pose,anchors=[n,e],span=span,tyres=tyres)
for code,pose,xywh,picks,tyres in [
 (493,490,(446,287,240,144),[[207,116],[77,96],[83,55],[51,107],[153,91]],[]),
 (494,508,(353,278,240,144),[[199,106],[82,89],[87,49],[53,97],[151,84]],[]),
 (495,529,(466,285,240,144),[[197,94],[94,75],[98,36],[63,83],[154,69]],[(121,101),(145,98),(174,103)]),
 (495.5,540,(468,245,240,144),[[198,100],[99,83],[101,45],[66,91],[163,77]],[(125,110),(151,107),(174,112)]),
 (498,556,(620,78,416,230),[[350,179],[144,144],[151,55],[74,161],[276,130]],[(200,205),(257,196),(294,212)])]:
    frames['L'+str(code).replace('.','')]=dict(source=f'Motion-19/LIMA2019-Long-{code:.1f}s.png',
        layout=xywh[2:],crop=xywh,time=code,pose=pose,anchors=picks,tyres=tyres)


def basis(x):
    az,el,roll=np.deg2rad(x[:3])
    c,s=np.cos,np.sin
    eye=np.array([c(az)*c(el),s(az)*c(el),s(el)])
    u=np.array([-s(az),c(az),0])
    v=np.cross(eye,u)
    return np.array([u*c(roll)+v*s(roll),v*c(roll)-u*s(roll),eye])


def solve(item):
    e=np.array(item['anchors'][1],dtype=float)
    n=np.array(item['anchors'][0],dtype=float)
    if 'span' in item:
        axis=nose-origin
        length=np.linalg.norm(axis)
        ex=axis/length
        ey=np.array([0,1,0])
        col=np.column_stack((ex,ey,np.cross(ex,ey)))
        b=np.column_stack(((n-e)/length,np.array(item['span'])/8.2))
        scale=np.linalg.svd(b,compute_uv=False)[0]
        values,vectors=np.linalg.eigh(scale**2*np.eye(2)-b@b.T)
        c=np.sqrt(max(values[-1],0))*vectors[:,-1]
        if c[1]>0:c=-c
        matrix=np.column_stack((b,c))@col.T
        u,v=matrix[0]/scale,-matrix[1]/scale
        rows=np.array([u,v,np.cross(u,v)])
    else:
        def residual(x):
            uv=(points-origin)@basis(x)[:2].T
            uv=uv*[x[3],-x[3]]+x[4:]
            return ((uv-item['anchors'])*np.array([2.,2.,1.3,1.,.84])[:,None]).ravel()
        x=np.array([-141,-10,2,(n[0]-e[0])/.60/13.18,*e])
        for _ in range(16):
            d=np.eye(6)*1e-4
            j=np.stack([(residual(x+h)-residual(x-h))/2.e-4 for h in d],axis=1)
            x-=np.linalg.lstsq(j,residual(x),rcond=None)[0]
        rows=basis(x);scale=x[3];e=x[4:]
    assert np.allclose(rows@rows.T,np.eye(3),atol=1e-5) and scale>0
    w,h=item['layout']
    focus=origin+(w/2-e[0])*rows[0]/scale+(e[1]-h/2)*rows[1]/scale
    return rows,focus,w/scale


def project(item,xyz):
    rows,goal,span=solve(item)
    w,h=item['layout']
    return (np.asarray(xyz)-goal)@rows[:2].T*[w/span,-w/span]+[w/2,h/2]


if __name__=='__main__':
    for k,z in frames.items():
        cam,focus,span=solve(z)
        uv=project(z,points)[:len(z['anchors'])]
        print(k,cam[-1].round(3),round(span,2),np.linalg.norm(uv-z['anchors'],axis=1).round(1).tolist())
