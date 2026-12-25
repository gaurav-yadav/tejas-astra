"""V59. Finish beside the moving panels in the 14:16 bank.

Leave the original V17 pigment and tint alone. Ease the sheen towards
the fixed skin beside the hinge line and break up the broad reflected
band, with a quieter field further forward. Both sides share the map.
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from under_wash import FILE,SIZE


def generate(folder):
    with Image.open(folder/FILE) as source:
        assert source.size==SIZE and source.mode=='RGB'
        sheet=np.array(source)
    region=sheet[:774,:827,1]
    height,width=region.shape
    step=6.96/SIZE[0]
    x=-4.16+(np.arange(width)[None,:]+.5)*step
    y=4.155-(np.arange(height)[:,None]+.5)*step
    def ease(a):
        a=np.clip(a,0.,1.)
        return a*a*(3.-2.*a)
    def patch(cols,rows):
        seed=rng.standard_normal((rows,cols),dtype=np.float32)
        return np.asarray(Image.fromarray(seed).resize((width,height),Image.Resampling.BICUBIC))
    edge=np.interp(y,[1.45,1.852,2.276,2.70,3.212,3.468,3.724,3.98,4.10],
                      [1.26,.336,-.492,-1.28,-2.218,-2.661,-3.039,-3.487,-3.869])
    mask=ease((x+4.021)/.086)*ease((-1.122-x)/.908)*ease((y-1.286)/.657)
    mask*=ease((edge-x-.328)/.157)*ease((4.031-y)/.26)
    rng=np.random.default_rng(5903)
    broad=patch(17,9)
    drag=patch(59,7)*.78+patch(81,18)*.34
    lift=patch(135,96)*.58+patch(51,36)*.6
    amount=mask*ease(.93+.24*patch(13,10))
    delta=np.clip(-2.+6.*broad+10.*drag-13.*ease((lift-.19)/1.14),-29,18)
    region[:]=np.clip(region+np.rint(delta*amount),0,255).astype(np.uint8)
    assert not mask[:4].any() and not mask[-4:].any() and not mask[:,:4].any() and not mask[:,-4:].any()
    Image.fromarray(sheet).save(folder/'V59-fixed.png',compress_level=7)


if __name__=='__main__':
    generate(Path(sys.argv[1]))
