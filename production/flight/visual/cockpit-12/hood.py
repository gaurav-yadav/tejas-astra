"""Close the shallow moulding behind the centre grip with a crowned surface."""
from forms import Shape,Part
import handgrip

NAME = 'SM_TJ_In_GripCap'


def cap(depth=1.28):
    raw = Shape(NAME)
    handgrip._shell(Part(raw,lambda x,y,z:(x,y,z)))
    if len(raw.solids)!=1 or raw.smooth[0] or raw.patches[0]!=('cap',None):
        raise ValueError('Expected a single C09 cap')
    # Retain the original profile and all pixels around the rim. Only the
    # flat end behind the neck is replaced, with matching smooth normals.
    outer = list(raw.faces[0])
    uv = list(raw.uvs[0])
    n = len(outer)
    points = list(raw.vertices)
    def average(rows):
        return tuple(sum(axis)/len(rows) for axis in zip(*rows))
    origin = average([points[i] for i in outer])
    centre = average(uv)
    normal = (.973,0,-.232)
    facets,coords = list(raw.faces[1:]),list(raw.uvs[1:])
    prev,old = outer,uv
    for radius in (.82,.54,.26):
        new,tx = [],[]
        for i in range(n):
            v = points[outer[i]]
            new.append(len(points))
            points.append(tuple(c+radius*(a-c)+d*depth*(1-radius*radius)
                                for a,c,d in zip(v,origin,normal)))
            tx.append(tuple(c+radius*(a-c) for a,c in zip(uv[i],centre)))
        for i in range(n):
            j=(i+1)%n
            facets.append((prev[i],prev[j],new[j],new[i]))
            coords.append((old[i],old[j],tx[j],tx[i]))
        prev,old=new,tx
    mid=len(points)
    points.append(tuple(c+d*depth for c,d in zip(origin,normal)))
    for i in range(n):
        j=(i+1)%n
        facets.append((prev[i],prev[j],mid))
        coords.append((old[i],old[j],centre))
    result=Shape(NAME)
    result.append(points,facets,list(raw.patches[1:])+[raw.patches[0]]*(4*n),coords,
                  list(raw.smooth[1:])+[True]*(4*n))
    return result
