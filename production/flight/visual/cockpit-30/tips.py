"""Reassign only two faces of each existing paddle. Keep each top glyph and collar."""
from math import isclose

TILE=('cap','satin:tips',1892,392,126,126)
PAD=9
NAME='AftBank_R'
SOLIDS=tuple(range(61,94,4))


def indices(part):
    if len(part.solids)!=125:
        raise ValueError('Expected V89 tray')
    for i in SOLIDS:
        _,n,face,count=part.solids[i]
        if (n,count)!=(40,32) or part.patches[face+31]!=('cap','index'):
            raise ValueError('Check right paddle layout')
        yield face+11,face+21


def apply(kit):
    shape=kit.parts[NAME]
    faces=list(indices(shape))
    changes={}
    for order,pair in enumerate(faces):
        for f in pair:
            uv=shape.uvs[f]
            start,end=min(u for u,v in uv),max(u for u,v in uv)
            if (shape.patches[f]!=('ivory',None) or len(uv)!=4 or
                    not isclose(start,0.) or not isclose(end,.08941067456504)):
                raise ValueError('Expected stock ivory strip')
            # Sample texel centres 2..11 in each 14-pixel lane. Keep the
            # front and radiused end continuous across the last ring.
            changes[f]=[((14*order+2+9*(u-start)/(end-start))/125,v) for u,v in uv]
    for f,uv in changes.items():
        shape.patches[f]=TILE[:2]
        shape.uvs[f]=uv
