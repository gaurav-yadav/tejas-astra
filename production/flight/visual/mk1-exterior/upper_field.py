"""V15 • The broken grey and warm areas on the upper wings.

The MoD LA-5018 bank, Sun Media Tejas 09 and the AFP Dubai bank
support interrupted bands and a pale edge. These are original strokes
in game-art coordinates. Nothing here samples a photograph or a light.
"""
from pathlib import Path

FIELD='V15-wing-colour.png'
SIZE=(1664,832)
# The two sides get distinct paint. The detail layer uses this rectangle
# only once. One gutter protects the opposite surface and stacked edges.
ATLAS=(-4.18,.63,6.976,3.52)
EDGE=((.79,2.422),(.946,2.253),(1.102,2.041),(1.18,1.907),
      (1.272,1.716),(1.456,1.243),(1.548,1.001),(1.64,.782),
      (1.852,.336),(2.064,-.086),(2.276,-.492),(2.488,-.888),
      (2.70,-1.28),(2.956,-1.756),(3.212,-2.218),(3.468,-2.661),
      (3.724,-3.039),(3.98,-3.487),(4.028,-3.599),(4.10,-3.869))
RULE=((1.83,1.224),(1.136,1.237),(.922,1.228),(.902,1.211),
      (.05,1.183),(-1.08,1.139),(-2.35,1.099),(-3.72,1.054))

def paint(seed):
    import numpy as np
    from PIL import Image
    rng=np.random.default_rng(seed)
    w,h=SIZE
    u,v,dx,dy=ATLAS
    x=(np.arange(w,dtype='f')[None,:]+.5)*dx/w+u
    y=(np.arange(h,dtype='f')[:,None]+.5)*dy/h+v
    def noise(nx,ny):
        r=Image.fromarray(rng.standard_normal((ny,nx),dtype='f'))
        return np.asarray(r.resize(SIZE,Image.Resampling.BICUBIC),dtype='f')
    def fade(q):
        t=np.clip(q,0.,1.)
        return t*t*(3.-2.*t)
    def bell(q):
        return np.exp(-q*q)
    edge=np.interp(y,*zip(*EDGE)).astype('f')-x
    root=y-np.interp(x,*zip(*reversed(RULE))).astype('f')
    on=fade((y-v-.015)/.13)*fade((4.139-y)/.082)
    on=on*fade((x-u-.013)/.102)*fade((2.588-x)/.29)
    # Different shapes and scales keep the warm traces from reading as
    # broad straight stripes or uniform speckle on the whole airframe.
    clouds=.68*noise(16,10)+.33*noise(49,27)+.16*noise(117,52)
    fine=.5*noise(122,63)+.32*noise(322,183)+.21*noise(727,385)
    broken=.42*noise(34,9)+.27*noise(114,19)+.19*noise(237,41)+.18*noise(635,115)
    cross=.51*noise(33,72)+.31*noise(84,151)+.13*noise(211,315)
    warmth=np.zeros((h,w),'f')
    polish=warmth.copy()
    # Loosely spanwise sweeps under the oval covers. Start points
    # and the wispy edges differ on the left and right.
    for px,py,length,width,skew,weight in (
        (.73,1.37,.34,.126,.036,.48),
        (.03,1.59,.35,.078,-.143,.52),
        (-.59,1.75,.60,.144,-.17,1.),
        (-1.07,1.94,.53,.164,-.031,.64),
        (-1.47,2.05,.56,.057,-.111,.57),
        (-1.82,2.37,.86,.247,-.132,.76),
        (-2.34,2.49,.78,.078,.014,.63),
        (-2.826,2.254,.83,.219,-.062,.56),
        (-3.27,2.723,.79,.11,-.014,.51),
        (-3.59,3.512,.376,.164,.073,.72)):
        px+=rng.uniform(-.125,.13)
        py+=rng.uniform(-.13,.13)
        t=(y-py)/length
        j=slice(max(0,int((px-u-4*width-abs(skew)*2-.16)*w/dx)),
                min(w,int((px-u+4*width+abs(skew)*2+.16)*w/dx)+2))
        line=x[:,j]-px-skew*t
        drift=line+.046*clouds[:,j]+.023*broken[:,j]
        shape=bell(drift/width)*bell(t+fine[:,j]*.21)
        warmth[:,j]+=weight*shape*rng.uniform(.71,1.13)
        polish[:,j]+=bell((drift+.84*width)/(.48*width))*bell(t)*weight
    # Extend some fine grain along the span but break it up with
    # much shorter strokes downstream of the local features.
    body=fade((edge-.19)/.31)*fade((root+.075)/.247)
    wash=warmth*body*fade(.68+.42*broken+.47*fine+.19*cross)
    wipe=polish*body*fade(.53+.45*clouds+.53*broken)
    for px,py,run,length,strength in [(-.41,1.537,.55,.015,.38),
                          (-1.82,1.73,.66,.026,.42),(-2.35,2.32,.33,.018,.26),
                          (-3.91,3.71,.36,.022,.46),(-2.426,1.21,.49,.021,.54),
                          (-2.95,1.705,.61,.041,.25)]:
        t=(x-px)/run
        wash+=strength*bell((y-py+.014*t+.004*cross)/length)*bell(t+.37)*fade(.46+.43*cross)
    lip=bell((edge-.275-.031*clouds)/.098)*fade(.62+.37*fine+.31*cross)
    lip*=fade((y-1.41)/.37)*fade((3.99-y)/.289)
    buff=bell((root+.108)/.18)*fade(.54+.36*clouds+.42*broken+.14*fine)
    loss=bell((edge-.031)/.054)*fade(.44+.42*fine+.19*clouds)
    speck=.61*broken+.51*fine+.46*cross
    # Short irregular rubs at the root and just inboard of the
    # roundel catch a shallow light better than full-panel grain.
    scuff=np.zeros_like(warmth)
    for x0,y0,extent,wd in ((.12,1.164,.302,.025),(-.647,1.035,.37,.024),
                           (-1.344,1.041,.36,.041),(-2.768,1.134,.209,.022),
                           (-2.93,2.215,.57,.056),(-.689,1.891,.44,.042)):
        h=(x-x0)/extent
        scuff+=bell(h)*bell((y-y0-.018*h-.019*broken)/wd)*fade(.53+.39*fine+.49*cross)
    brush=noise(589,52)*fade(.55+.37*fine+.61*broken)*body
    grain=noise(901,466)*(.18+.87*wash+.62*buff+.34*body)
    speck+=(.62*brush+.56*grain)
    tone=4.1*clouds+5.2*speck-29.5*wash+17.*wipe+27.*lip-10.2*buff+12.*loss+19.*scuff
    rough=4.*clouds+8.3*speck+33.*wash-19.*wipe-27.*lip-25.*buff-.8*tone-30.*scuff
    warm=92.*wash+21.*buff+10.8*broken+5.4*fine+13.*lip+3.*wipe+6.*speck
    return np.stack([168.+tone*on,128.+rough*on,128.+warm*on],axis=2)

def artwork():
    import numpy as np
    from PIL import Image
    data=np.concatenate([paint(15415),paint(15361)])
    path=Path(__file__).resolve().parents[4]/'.research/mk1-exterior/art'/FIELD
    path.parent.mkdir(parents=True,exist_ok=True)
    assert np.isfinite(data).all()
    # Retain continuous tonal steps, quantise only the low-contrast sheen.
    data[:,:,1:3]=2*np.rint(data[:,:,1:3]*.5)
    pixels=np.clip(np.rint(data),0,255).astype('uint8')
    Image.fromarray(pixels).save(path,compress_level=8)
    print(path.name,data.shape,path.stat().st_size)

if __name__=='__main__':
    artwork()
