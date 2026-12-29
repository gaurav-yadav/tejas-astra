"""C14 port shoulder inserts, in model mm. Indexing and depth are visual estimates."""
from math import radians
import forms
import return_l
from guide_l import _retain


def _ferrule(face,u,tilt,finish):
    # Dark locating skirt, nut with a machined chamfer and recessed core.
    face.disc(u,0.,.08,4.68,.69,'black',n=16,b=.21)
    face.turn(u,0.,[(.24,3.62),(.49,4.11),(1.59,4.11),(1.93,3.54)],
              'darkmetal',n=6,phase=radians(23+tilt*40),smooth=False)
    face.turn(u,0.,[(1.60,2.93),(1.85,3.01),(2.16,2.7),(2.16,2.04),(1.82,1.87)],
              'steel',n=14)
    stem=face.space(lambda x,y,z:(x,y+tilt*(z-1.9),z))
    stem.turn(u,0.,[(1.67,1.93),(2.08,1.86),(3.,1.32),(5.56,1.13)],'black',n=14)
    stem.turn(u,0.,[(4.76,1.48),(5.21,1.84),(6.78,1.9),(7.27,1.61),(7.39,1.18)],
              finish,n=14)


def build(kit):
    """Preserve the front cheek and replace its adjacent blanking plates."""
    source=forms.Kit()
    return_l.build(source)
    stock=source.parts['SidePanel_L']
    covers={12:('panel',None),18:('black','groove')}
    if len(stock.solids)!=52 or any(stock.patches[f+nf-1]!=covers[i]
                                  for i,(_,_,f,nf) in enumerate(stock.solids) if i in covers):
        raise ValueError('Review C13 cover sequence')
    deck=kit.part('SidePanel_L',lambda u,x,d:(x,227-u,return_l._height(x)+d))
    _retain(deck,stock,[i for i in range(52) if i not in covers])

    # Keep the pale surround quieter than the raised keycaps.
    deck.shape.patches[:]=[(kind,'enamel') if (kind,tag)==('paint',None)
                           else (kind,tag) for kind,tag in deck.shape.patches]

    # A paired dark insert occupies the smaller pad inboard of the guide.
    pair=deck.space(lambda u,x,d:(u+18.5,x+3267,d))
    pair.box(0,0,.14,25.6,23.2,.68,'black',1.8,.19,2)
    pair.box(0,0,.58,24.6,22.2,.61,'panel',1.4,.17,2,tile='pair')
    top=pair.space(lambda u,x,d:(u,x,d+.885))
    _ferrule(top,-5.95,.16,'cap')
    _ferrule(top,5.95,-.29,'steel')

    # Narrow cross strip below the light controls. Keep all fittings low
    # enough to preserve the existing moving grip silhouette.
    strip=deck.space(lambda u,v,d:(u,3295+v,d))
    strip.box(0,0,.21,53.4,10.4,.73,'black',1.41,.21,2)
    strip.box(0,0,.64,52.4,9.48,.52,'panel',1.1,.21,2,tile='crossPlate')
    for u,accent in ((-19.,'cap'),(0.,'rubber'),(19.,'darkmetal')):
        strip.disc(u,0.,.92,3.19,.68,'black',n=14,b=.11)
        strip.turn(u,0.,[(1.11,2.41),(1.38,2.62),(1.82,2.62),
                         (2.08,2.35),(2.08,1.77),(1.82,1.73)],'darkmetal',n=16)
        strip.disc(u,0.,1.98,1.75,.72,accent,n=14,b=.21)
