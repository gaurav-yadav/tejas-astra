"""V34 · Original small edge impressions on the H01 outer sheet atlas.
From the project root, run with the project Python. RGB = darkening / gloss
loss / relief. Positions are visual estimates, repeated on the unseen side.
"""
from pathlib import Path
import ast
import numpy as np
from PIL import Image

WIDTH, STRIP = 1536, 256
ART=Path('.research/mk1-exterior/art')


def mask(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3.-2.*t)


def bell(x):
    return np.exp(-.5*x*x)


def strip(i):
    rng=np.random.default_rng(5797+i)
    u=((np.arange(WIDTH,dtype=np.float32)[None,:]+.5)/WIDTH-.004)/.992
    v=((np.arange(STRIP,dtype=np.float32)[:,None]+.5)/STRIP-.007)/.986
    def noise(cols,rows):
        p=rng.standard_normal((rows,cols),dtype=np.float32)
        return np.asarray(Image.fromarray(p).resize((WIDTH,STRIP),Image.Resampling.BICUBIC))
    # f06769 and f06780. Uneven bands of tarnish under the long edge.
    # One side of the joint has a diffuse grey patch, the other a fine lip.
    a=noise(9,6)
    b=noise(36,51)
    c=noise(137,63)
    reach=mask(.158,.205,u)*mask(.998,.942,u)
    stain=bell((v+.015)/np.clip(.139+.033*a+.013*b,.068,.187))*reach
    level=168.-stain*(74.+6*a+4*b+6*c)
    satin=128.+stain*(20.+8*a+7*b)
    relief=0.*a+128.
    high=bell((v-.956)/.008)*reach
    level-=20.*high
    level+=21.*bell((v-.968)/.009)*reach
    satin-=31.*high
    relief-=21.*high
    # Two unequal rectangles seen under several edges. Offset from the
    # step by about a seventh of the long seam, second a little past half.
    # Stroke and press are art direction, no interpretation of purpose.
    for n,(centre,extent,width)in enumerate(((.284,.221,.024),(.685,.112,.0213))):
        x=u-centre+rng.uniform(-.004,.004)+v*rng.uniform(-.016,.016)
        height=extent*rng.uniform(.96,1.04)
        w=width*rng.uniform(.96,1.04)
        d=np.maximum(np.abs(x)-w,(v-height)*.36)
        d=np.maximum(d,(np.abs(x)-w+(v-height)*.36+.0027)*.707)
        shape=mask(.0029,-.0023,d)
        edge=bell((d-.0005)/.0028)
        skirt=bell(np.maximum(.0,d)/.0062)
        shine=bell((v-height+.018)/.007)*mask(w,w-.003,abs(x))
        worn=bell((x-rng.uniform(-.010,.013))/.0047)*bell((v-height*.56)/.044)
        level+=(-27.+3.*b+4.*c)*skirt+shape*(20.+4.*a+4.*b+rng.uniform(-7.,11.))
        level+=-12.*edge+31.*shine+worn*(42.+4*c)
        satin+=shape*(-32.+5*b+4*c)-17.*worn+10.*edge
        relief+=shape*57.-edge*12.+shape*(shine*19.+2*c+3*b)
    # Thin broken scuff just inside the far side of each end notch.
    press=bell((v-.88-.003*a)/.016)*bell((u-.155)/.049)*mask(.166,.142,u)
    level-=press*20.
    satin+=press*8.
    fade=mask(.002,.011,v)*mask(1.,.989,v)*mask(-.002,.021,u)*mask(1.,.991,u)
    out=np.stack((168.+fade*(level-168.),128.+fade*(satin-128.),128.+fade*(relief-128.)),axis=-1)
    return np.clip(np.rint(out),0,255).astype(np.uint8)


def main():
    tree=ast.parse(Path(__file__).with_name('petals.py').read_text())
    tiles=next(ast.literal_eval(st.value)for st in tree.body if isinstance(st,ast.Assign)
               and getattr(st.targets[0],'id','')=='STRIPS')
    assert len(set(tiles))==12 and min(tiles)==0 and max(tiles)==19
    atlas=np.empty((20*STRIP,WIDTH,3),dtype=np.uint8)
    atlas[:]=(168,128,128)
    for i,tile in enumerate(tiles):
        atlas[tile*STRIP:(tile+1)*STRIP]=strip(i)
    ART.mkdir(parents=True,exist_ok=True)
    Image.fromarray(atlas[::-1]).save(ART/'V34-edge.png')


if __name__=='__main__':main()
