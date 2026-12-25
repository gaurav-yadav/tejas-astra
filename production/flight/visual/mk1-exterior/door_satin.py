"""V21 • Colour, gloss, shallow relief and condition of the numbered panels.

Original scalar fields only. No photographic colour or decal is baked in.
Leading marks disappear into the shadow in 04:27–30. The lower edge breaks
can also be picked out in 14:16 on 21. Their depth and purpose are unknown.
"""
from pathlib import Path
FILE='V21-main-face.png'
RECT=(-.04,.20,1.14,1.40)
SIZE=(1152,1408)


def application(a,row):
    # Positive first coordinate runs up from the cut. Y increases
    # from the inboard step toward the outermost shoulder.
    def off(y):return row+y
    # Keep the rolled edge continuous even at an extreme raking angle.
    # The inboard dark pads finish just inside it and have a narrow land.
    a.line([(.002,off(.25)),(.002,off(.849))],.004,(192,104,143))
    for y,r,extent in ((.308,.022,.012),(.424,.016,.008),(.564,.040,.007)):
        c=off(y)
        a.box(.009+extent*.5,c,extent+.003,r*2+.003,(185,103,141),.0028)
        a.box(.009+extent*.5,c,extent,r*2,(75,124,93),.0021)
        a.line([(.009,c-r+.002),(.009,c+r-.002)],.002,(109,131,112))
        a.streak(.011+extent,c,.043,r*.8,7,dy=.0016)
    for y in (.29,.332,.403,.443,.515,.61,.703,.818):
        p=off(y)+a.r.uniform(-.002,.002)
        a.dot(.024,p,.0031,97,'small')
    for y in (.481,.744):
        # Short dark interruptions, subtle in shadow. The body of
        # the larger return still belongs to the next assembly.
        x=.619 if y<.6 else .689
        a.box(x,off(y),.092,.019,(143,148,117),.009)
        a.box(x-.008,off(y),.071,.012,(111,114,98),.005)
        a.line([(x+.026,off(y)-.009),(x+.014,off(y)-.009)],.003,(181,107,134))
    for x,y,length,radius,weight,slope in (
        (.0,.323,.135,.015,9,.007),(.0,.589,.155,.031,8,.009),
        (.001,.811,.208,.024,10,-.003),(.457,.761,-.354,.018,6,.007),
        (.051,.397,.113,.009,6,-.003),(.706,.64,-.152,.105,6,.015)):
        a.streak(x,off(y),length,radius,weight,slope)
        for _ in range(6):
            a.streak(x+a.r.uniform(-.008,.008),off(y)+a.r.uniform(-radius,radius),
                     length*a.r.uniform(.27,.77),a.r.uniform(.001,.004),
                     a.r.uniform(-7,6),slope*.4)
    for _ in range(17):
        x=a.r.uniform(.026,.051)
        y=off(a.r.uniform(.271,.83))
        a.line([(x,y),(x+.0018,y+a.r.uniform(.002,.012))],
               a.r.uniform(.0007,.0022),(a.r.randrange(158,216),101,139))


def art():
    import numpy as np
    from PIL import Image
    from surface_art import Sheet
    dest=Path(__file__).resolve().parents[4]/'.research/mk1-exterior/art'/FILE
    a=Sheet(RECT,SIZE,2521,2)
    application(a,0.)
    application(a,.7)
    a.save(dest,(1.53,1.93,1.12),.82)
    # Spatially distinct scuffs on each panel, gated by the original
    # identity artwork at shading time. Preserve the two separate UVs.
    w,h=SIZE
    px=RECT[0]+(np.arange(w,dtype=np.float32)[None,:]+.5)*RECT[2]/w
    py=RECT[1]+(np.arange(h,dtype=np.float32)[:,None]+.5)*RECT[3]/h
    rng=np.random.default_rng(5134)
    def grain(size):
        f=rng.standard_normal((h//size,w//size),dtype=np.float32)
        return np.asarray(Image.fromarray(f).resize(SIZE,Image.Resampling.BICUBIC))
    dust=grain(18)*.23+grain(6)*.13+grain(2)*.12+grain(39)*.095
    a=np.zeros_like(dust)
    for u,v,l,r,k,sl in ((.145,.644,.073,.046,.97,-.15),
                           (.276,.546,.069,.012,1.,-.45),
                           (.275,.692,.071,.018,.77,.51),
                           (.208,.514,.043,.023,.55,.3),
                           (.236,1.213,.059,.032,.67,-.61),
                           (.307,1.351,.089,.019,.95,.18),
                           (.297,1.245,.073,.017,.78,.13),
                           (.218,1.371,.051,.021,.67,-.12)):
        du=px-u
        dy=py-v-du*sl
        d=np.exp(-1.13*((du/l)**2+(dy/r)**2))
        a+=k*d*np.clip(.942+dust,.12,1.22)
    with Image.open(dest)as img:
        field=img.convert("RGBA")
    field.putalpha(Image.fromarray(np.uint8(np.clip((a-.117)*283,0,255))))
    field.save(dest,compress_level=7)
    print(FILE,SIZE,dest.stat().st_size,'packed data bytes')


if __name__=='__main__':
    art()
