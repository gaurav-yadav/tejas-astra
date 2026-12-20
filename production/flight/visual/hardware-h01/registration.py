"""Nonfunctional screen test marks, not flight symbology. Pillow only."""
from pathlib import Path
import sys
from PIL import Image,ImageFont,ImageDraw,ImageFilter
from key_art import font_shape

def guide(name,pitch):
    n=2304
    rgb=[Image.new('L',(n,n)) for _ in range(3)]
    p=lambda x,y:(round(n*x),round(n*y))
    def line(c,points,w=.00157,tone=255):
        ImageDraw.Draw(rgb[c]).line([p(x,y) for x,y in points],fill=tone,width=max(1,round(n*w)))
    def frame(c,x,y,w,h,tone=255):
        ImageDraw.Draw(rgb[c]).rectangle([p(x-w*.5,y-h*.5),p(x+w*.5,y+h*.5)],outline=tone,width=4)
    def ink(c,word,x,y,h=.021,tone=255):
        a=font_shape(word,n*h*(.79*len(word)-.216),n*h,False)
        u,v=p(x,y)
        rgb[c].paste(tone,(u-a.width//2,v-a.height//2,u-a.width//2+a.width,v-a.height//2+a.height),a)
    # Small identifiers for a purely illustrative alignment / luminance pattern.
    # Letters and positions are deliberate test artwork, not the real page.
    for i,word in enumerate(('TEST','VIEW','REF','PAGE','OPT')):
        x=.5+(i-2)*pitch
        ink(0,word,x,.053,.023)
        if i==1:frame(0,x,.053,.096,.046)
        if i!=1:line(0,[(x,.017),(x,.029)],.00182)
    for i,word in enumerate(('LOW','MID','HIGH','GREY','RGB')):
        x=.5+(i-2)*pitch
        ink(1,word,x,.95,.021)
        line(0,[(x,.977),(x,.992)],.00196)
    for s in (-1,1):
        for j in range(4):
            y=.5+(j-1.5)*24.65/114.5
            x=.5+.446*s
            line(1,[(x+s*.022,y),(x+s*.044,y)],.00229)
            ink(1,('L' if s<0 else 'R')+str(j+1),x,y,.022,197)
            if j==1 or (j==2 and s<0):
                line(0,[(x-s*.024,y-.013),(x-s*.039,y),(x-s*.024,y+.013)],.0019,192)
        for t in (-1,1):
            x,y=.5+.38*s,.5+.386*t
            line(2,[(x-s*.059,y),(x,y),(x,y-t*.058)],.00214,207)
            line(1,[(x+s*.012,y),(x+s*.024,y)],.00219,242)
    # On the centre screen the outer keys are nearer the corners. Keep
    # TEST and LOW centred on the keys, moving only the chart and its ID.
    centre=name=='02'
    ramp_y=.9055 if centre else .917
    for j in range(5):
        x=.045+j*.0218
        ImageDraw.Draw(rgb[1]).rectangle([p(x,ramp_y),p(x+.0161,ramp_y+.022)],fill=(26,61,105,169,244)[j])
    ink(0,'T-'+name,.916,ramp_y+.010,.0204)
    tag_x=.058 if centre else .081
    frame(2,tag_x,.063,.068 if centre else .077,.046)
    ink(1,{'01':'LH','02':'CTR','03':'RH'}[name],tag_x,.063,.0192,231)
    return Image.merge('RGB',rgb).filter(ImageFilter.GaussianBlur(1.04)).resize((1024,1024),Image.Resampling.LANCZOS)

if __name__=='__main__':
    for i,key in enumerate(('left','centre','right')):
        guide('0'+str(i+1),19.47/110 if i==1 else 16.8/114.5).save(Path(sys.argv[1])/('test-'+key+'.png'))
