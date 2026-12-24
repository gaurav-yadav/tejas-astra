"""V18 • Interrupted satin on the four tapered undersides.

The two marks have different apparent positions in the AP and 08:41
images. Thin edge, central dark recess, rows of prints and local finish
are original visual suggestions. No source image drives the colour.
"""
from pathlib import Path
FILE='V18-underwing-satin.png'
# Same unit scale as V8. Crop the two lanes used by the four blisters.
RECT=(0.,.0675,2.16,.81)
SIZE=(2048,768)


def art():
    import numpy as np
    from surface_art import Sheet
    from PIL import Image
    a=Sheet(RECT,SIZE,180623,3)
    # A light collar is interrupted by a flush dark patch. Work above
    # the original V8 graphic so the underlying wear need not repeat.
    for x,y in ((1.44,.24),(1.388,.687)):
        for s in (1,-1):
            # Two faint seams only down the rear part of each cheek.
            a.line([(.896,y+.053*s),(1.038,y+.060*s),
                    (1.356,y+.070*s),(1.773,y+.073*s)],.0023,(147,161,116))
            for u in (1.133,1.536,1.651):
                a.dot(u,y+s*(.063+(u-1.1)*.013),.0029,87,'small')
        # The bright facet on f20533 and dark oblong in the climbing
        # view occupy only part of the almost square rubbed surround.
        a.box(x,y,.111,.10,(181,107,140),.011)
        a.box(x,y,.107,.096,(89,163,85),.009)
        a.box(x,y,.102,.091,(167,132,136),.008)
        a.box(x+.002,y,.093,.081,(74,102,78),.005)
        a.box(x+.001,y,.088,.076,(125,92,108),.004)
        a.poly([(x+.018,y-.035),(x+.044,y-.034),(x+.046,y+.035),
                (x+.021,y+.033),(x+.012,y+.018)],(49,151,61))
        a.box(x-.014,y+.006,.061,.041,(103,123,89),.004)
        a.ellipse(x-.028,y+.003,.013,.014,(48,136,59))
        a.ellipse(x-.028,y+.003,.009,.010,(22,109,38))
        a.line([(x-.041,y+.035),(x-.041,y+.026),(x-.021,y+.026),
                (x+.013,y+.03)],.006,(195,91,148))
        a.poly([(x-.017,y-.018),(x+.009,y-.024),(x+.014,y-.007),
                (x-.011,y-.008)],(182,88,123))
        # Narrow metal lands, the rear lip and shoulder catch most light.
        a.poly([(x-.048,y+.031),(x+.034,y+.031),(x+.05,y+.039),
                (x+.042,y+.046),(x-.045,y+.044)],(220,74,151))
        if y<.4:
            a.line([(x-.026,y+.038),(x+.024,y+.038)],.008,(244,54,162))
            a.line([(x+.020,y-.019),(x+.018,y+.012)],.004,(97,144,78))
        else:
            a.line([(x-.010,y+.037),(x+.037,y+.038)],.007,(248,59,160))
            a.line([(x+.034,y+.03),(x+.04,y+.008)],.006,(190,80,147))
            a.line([(x-.036,y+.024),(x-.014,y+.016)],.006,(142,103,116))
        a.line([(x+.047,y+.037),(x+.049,y+.019),(x+.047,y-.031)],
               .005,(207,63,153))
        a.line([(x-.036,y-.04),(x-.005,y-.043),(x+.041,y-.036)],
               .008,(188,83,137))
        a.dot(x-.041,y-.03,.0054,67,'head')
        a.dot(x+.005,y+.004,.0047,46,'cup')
        for _ in range(18):
            q,r=a.r.uniform(-.041,.042),a.r.choice((-1,1))*a.r.uniform(.037,.043)
            a.line([(x+q,y+r),(x+q+.003,y+r+.002)],.0017,(168,135,131))
        # Fade the first third of the sight line. The little edge only
        # catches light as the roll turns the width toward the viewer.
        for u in (x-.081,x+.061):
            a.line([(u,y-.014),(u+.001,y+.014)],.002,(129,161,101))
    rgb=np.array(a.img.resize(SIZE,Image.Resampling.LANCZOS),dtype='f')
    rng=np.random.default_rng(180109)
    def noise(nx,ny):
        g=Image.fromarray(rng.standard_normal((ny,nx),dtype='f'))
        return np.asarray(g.resize(SIZE,Image.Resampling.BICUBIC))
    wide=noise(14,10)
    thin=noise(41,127)
    fine=noise(328,169)
    u,v=RECT[0]+(np.arange(SIZE[0],dtype='f')[None,:]+.5)*RECT[2]/SIZE[0],(
        RECT[1]+(np.arange(SIZE[1],dtype='f')[:,None]+.5)*RECT[3]/SIZE[1])
    cool=np.zeros_like(wide)
    protected=np.ones_like(wide)
    for x,y in ((1.44,.24),(1.388,.687)):
        feather=(v-y-.011*wide)**2/(.025**2)
        cool+=np.exp(-feather-((u-x-.109)/.154)**2)
        protected*=np.clip(np.maximum(abs(u-x)-.056,abs(v-y)-.051)*150,0.,1.)
    rgb[:,:,0]+=(4.2*wide+1.9*thin+1.6*fine-22*cool)*protected
    rgb[:,:,1]+=(25.+9.*wide+7.5*thin+4.*fine-28.*cool)*protected
    # The fourth channel hides the earlier small rectangle on the V8
    # map only under the new patch, leaving the base work intact.
    plate=Image.fromarray(np.clip(rgb.round(),0,255).astype('uint8'))
    plate.putalpha(Image.fromarray(np.round(255.-protected*255.).astype('uint8')))
    return plate


if __name__=='__main__':
    out=Path('.research/mk1-exterior/art')/FILE
    out.parent.mkdir(parents=True,exist_ok=True)
    art().save(out,compress_level=6)
