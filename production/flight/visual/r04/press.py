"""Rasterize original, editable paint plates from the approved artwork definitions.
Use the project Python with Pillow. No changes to assembly/paint.py or old plates.
Use the current Mac system fonts for type outlines only. No photos are inputs.
"""
import hashlib,json,math,sys
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
import forebody

ROOT=Path.cwd()
folder=ROOT/'.research/mac-visual-r04/art'
source=ROOT/'production/assembly/paint.py'
author=Path(__file__).resolve().parent
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def base_plates(out,refresh):
    # Load the earlier drawing library in memory. Keep its input recipe and
    # old directory immutable. No Blender interaction or airframe regeneration.
    assert digest(source)=='593576e9eebce61c6b2864d200b18015dcbaa9f980450c1f078b0b581c1c44e4'
    raw=source.read_text()
    def patch(a,b):
        nonlocal raw
        assert raw.count(a)==1,a
        raw=raw.replace(a,b)
    patch("out=Path.cwd()/'.research/consolidate-17/art'",'out=DEST')
    if refresh:
        # Two better supported pictograms. Leave the mounting and body seams in place.
        raw=raw[:raw.index('        p.poly([(.574,1.758)')]+'        # The lettering now has a separate position layer.\n'+raw[raw.index('        p.micro(-.026,1.601'):]
        # Retain the seed for the other minor ticks when omitting the two
        # placeholder marks that will be replaced with side-specific text.
        patch('p.micro(x-.115,y,4,.263,141)','p.micro(x-.115,y,4,.263,0)')
        # No confirmed red dot on the four moving panels in M or V03.
        patch("(-1.133,.81),(-4.71,1.979)","(-1.133,.81)")
        patch("ink='192734'","ink='131c24'")
        patch("saffron='e74715'","saffron='ec4217'")
        patch("green='00694d'","green='006c4d'")
        patch("for f,c in [(1,saffron),(.70,white),(.376,green)]","for f,c in [(1,saffron),(.685,white),(.345,green)]")
        patch("p.label(3.822,2.112,.372,.159,'Tejas',color('142633',233),'script',1)",
              "p.label(3.822,2.107,.372,.164,'Tejas',color('111c27',249),'script',1)")
        patch("p.wheel(3.115,2.058,.146)","p.wheel(3.115,2.058,.144)")
        patch("p.label(px,py,.276,.049,'RESCUE','714716','body',a)","p.label(px,py,.275,.048,'RESCUE','623a11','body',a)")
        patch("yellow='f7b827'","yellow='f9b629'")
        patch("f=color('ce2b52',206)","f=color('c92347',238)")
        # LA-5018 H and LA-5022 A/D. Aft letter height and contrast, narrower
        # flash, yellow marks each side, a dark bed for the two pale streaks.
        patch("p.label(-4.982,3.488,.697,.123,serial,ink,'cond')",
              """p.label(-5.009,3.492,.686,.128,serial,'101922','cond')
        # Local border to match the inclined strip on the actual mesh.
        p.poly(local(-4.376,3.473,-37.45,[(-.160,-.024),(-.150,-.038),(.150,-.038),(.160,-.024),(.160,.024),(.150,.038),(-.150,.038),(-.160,.024)]),'26303a')
        for dx in [-.149,.149]:
            p.dot(*local(-4.376,3.473,-37.45,[(dx,0)])[0],.0044,'c9cec5')""")
        patch("id_mark(p,-5.469,3.536,.94)","id_mark(p,-5.478,3.601,1.08)")
        patch("id_mark(p,-4.522,3.451,.91)","id_mark(p,-4.595,3.463,1.08)")
        patch("x,y=-4.918,3.101","x,y=-4.968,3.118")
        patch("p.rect(x,y,.491,.343,white)","p.rect(x,y,.462,.319,white)")
        patch("p.rect(x-.164,y,.165,.343,saffron)","p.rect(x-.154,y,.155,.319,saffron)")
        patch("p.rect(x+.164,y,.165,.343,green)","p.rect(x+.154,y,.155,.319,green)")
    scope={'__name__':'plate_drawing','DEST':out}
    exec(compile(raw,str(source),'exec'),scope)
    if refresh:scope.update(triangle=forebody.triangle,intake=forebody.intake)
    for piece in ['sides','covers','vertical','planes']:scope[piece]()
    if refresh:
        p=scope['Plate']('Intake',1536,.45,1.95,1.345,768)
        for side in (-1,1):
            p.set(side);forebody.intake(p)
        p.save()
        del scope['J']['Intake']
    return scope['J']

def matte(name,width,height,text,bounds,fontname='Arial Bold.ttf'):
    f=ImageFont.truetype('/System/Library/Fonts/Supplemental/'+fontname,440)
    a,b,c,d=f.getbbox(text)
    raw=Image.new('L',(c-a+24,d-b+24))
    ImageDraw.Draw(raw).text((12-a,12-b),text,font=f,fill=255)
    x,y=bounds
    ink=raw.crop(raw.getbbox()).resize((x,y),Image.Resampling.LANCZOS)
    img=Image.new('L',(width,height))
    img.paste(ink,((width-x)//2,(height-y)//2))
    img.save(folder/(name+'.png'))

def make_keys():
    # D3 manufacturer face, checked against H1 and the visible parts of A2.
    # The window stays dark. These are static mask channels, no software.
    width=2048
    scale=width/.160
    def xy(x,y):return (round(width*.5+x*scale),round(width*.5-(y+.010)*scale))
    imgs=[Image.new('L',(width,width))for i in range(3)]
    draws=[ImageDraw.Draw(im)for im in imgs]
    def box(x,y,w,h,r=.0018,th=.00042,c=1,v=226):
        draws[c].rounded_rectangle([xy(x-w*.5,y+h*.5),xy(x+w*.5,y-h*.5)],radius=max(1,round(r*scale)),outline=v,width=max(1,round(scale*th)))
    def line(pts,th=.00057,c=0,v=255):
        draws[c].line([xy(x,y)for x,y in pts],fill=v,width=max(1,round(scale*th)),joint='curve')
    def mark(x,y,t,h=.0040,w=None,c=0,bold=True,limit=.0102):
        f=ImageFont.truetype('/System/Library/Fonts/Supplemental/'+('Arial Narrow Bold.ttf' if bold else 'Arial.ttf'),210)
        a,b,i,j=f.getbbox(t)
        im=Image.new('L',(i-a+20,j-b+20))
        ImageDraw.Draw(im).text((10-a,10-b),t,font=f,fill=255)
        im=im.crop(im.getbbox())
        size=w or min(limit,h*im.width/im.height)
        im=im.resize((max(1,round(size*scale)),max(1,round(h*scale))),Image.Resampling.LANCZOS)
        x,y=xy(x,y)
        imgs[c].paste(im,(x-im.width//2,y-im.height//2))
    # Key centres and angular margins correspond to the saved tapered housing.
    for col,t in enumerate(['SP','','WP','PG','BG','RT1','R','S','']):
        x=-.064+.016*col
        if t:mark(x,.0505,t,.0041,limit=.00945)
    # Only the visible crossed mark and struck letter are reproduced.
    for a in (-1,1):
        line([(-.048-.0018,.0505+a*.0018),(-.048+.0018,.0505-a*.0018)],.0006)
    mark(.0636,.0505,'D',.0038,.0035)
    line([(.0607,.0505),(.0678,.0505)],.00059)
    line([(.0666,.0515),(.0678,.0505),(.0666,.0495)],.00048)
    for j,t in enumerate(['1','2','3','4','5','6','7','8','9']):
        y=.0345-.016*(j//3);x=-.064+.016*(j%3)
        bottom=['+','N','-','W','','E','','S',''][j]
        mark(x,y+(.00229 if bottom else .0007),t,.00405 if bottom else .0048,.00308)
        if bottom:mark(x,y-.00215,bottom,.00348 if bottom!='-' else .00066,.00387)
        mark(x,y+(.00777 if j<3 else .00769),['ABC','DEF','GHI','JKL','MNO','PQR','STU','VWX','YZ'][j],.00133 if j<3 else .00155,.00581,c=1)
    for x,y,t in [(-.064,-.0135,'VAL'),(-.048,-.0135,'0'),(-.032,-.0135,'CAN'),
                  (-.064,-.0295,'MFR'),(-.032,-.0295,'P'),(.064,.0345,'NAF'),
                  (.064,-.0135,'RT2'),(.064,-.0295,'EQ')]:
        mark(x,y,t,.0044 if t=='0' else .00361,limit=.00903)
    for j,t in enumerate(['DEC','MAG','LVV','RAS','B/SH']):mark(.016*j,-.0455,t,.00372,limit=.0102)
    # Small bulb pictogram, not a light source.
    x,y=-.016,-.0455
    draws[0].ellipse([xy(x-.00178,y+.0021),xy(x+.00178,y-.00144)],outline=255,width=8)
    line([(x-.00089,y-.0009),(x-.00084,y-.0032),(x+.00084,y-.0032),(x+.00089,y-.0009)])
    for i in range(7):
        a=math.pi*(i-.7)/4.6
        line([(x+math.cos(a)*r,y+.00036+math.sin(a)*r) for r in (.00235,.00332)],.00039)
    for x,y,w,h in [(-.048,.05097,.048,.01484),(.000,.0505,.047,.0147),(.040,.0505,.031,.0147),
            (-.048,.01885,.047,.0493),(-.048,-.01345,.0151,.016),(-.064,-.0215,.015,.031),
            (-.032,-.0215,.015,.031),(-.048,-.04542,.047,.015),(.032,-.04545,.079,.015)]:
        box(x,y,w,h,.00218,.00047)
    line([(-.072,-.05435),(.072,-.05435)],.00038,1)
    for p,t in zip([-.057,-.041,-.020,.002,.024,.053],['TEST','D/N','HUD','CONT','RST','FAIL']):
        mark(p,-.05761,t,.00322,w=.01294 if len(t)==4 else .01031,c=2)
    Image.merge('RGB',imgs).save(folder/'Key-legends.png')

def main():
    folder.mkdir(parents=True,exist_ok=True)
    if '--controls' not in sys.argv:
        baseline=folder.parent/'baseline'
        table=base_plates(baseline,False)
        old=json.loads((ROOT/'production/evidence/mac-visual-r03/reopen.json').read_text())['packed']
        for key in table:
            assert digest(baseline/(key+'.png'))==old['TJ • '+key+' • LA-5097'],key
        assert base_plates(folder,True)==table
        print('Reproduced original plates before applying design updates')
    matte('No-step',1024,256,'NO STEP',(894,148))
    make_keys()
    files={p.name:digest(p) for p in sorted(folder.glob('*.png'))}
    stamps={p.name:digest(p) for p in (source,author/'press.py',author/'forebody.py')}
    (folder/'proof.json').write_text(json.dumps(dict(inputs=stamps,plates=files),indent=1)+'\n')
    print('Prepared',len(files),'sheets')
if __name__=='__main__':main()
