"""Twenty seconds of new music and jet sound for the formation sequence.
Render a separate 90-second master from the original PCM print.
"""
import numpy as np
from audio import (BASE,HZ,TAU,automation,clock,colour,db,decode,envelope,noise,put,room,save)
from mix import glue,protect,loudness
from score import voices,CHORDS,BAR,BEAT
from inputs import check

PAD=1.50
START=47.50
DURATION=8*BAR
assert DURATION==20.

def track():
    return np.zeros((round((DURATION+2*PAD)*HZ),2),'f')

def cue():
    # Let the answering phrase follow the second aircraft across the cut.
    rng=np.random.default_rng(5086)
    bow,pulse,low,percussion=track(),track(),track(),track()
    play,foundation,strike,sweep=voices(rng,bow,low,percussion)
    harmony=('b','f','c','d','p','f','c','G')
    intensity=(-1.65,-4.15,-1.,-.5,.34,1.,.14,-1.01)
    for i,(symbol,level) in enumerate(zip(harmony,intensity)):
        when=PAD+i*BAR
        bass,fifth,inner,middle,top,tip=CHORDS[symbol].split()
        foundation(when-.04,bass,3.,-22.74+level)
        for name,note,vol,side in [('db',bass,-28.6,.14),('cello',fifth,-30.4,.11),
                                    ('viola',inner,-30.9,-.18),('viola',middle,-32.,.25),
                                    ('vln',top,-33.2,-.37),('vln',tip,-31.94,.11)]:
            play(name,when-.22,note,3.09,vol+level,.61,.721,side,.026,detune=rng.uniform(-.021,.021))
        if i in (0,2,3,4,5,6,7):
            strike(when,bass,-16.83+level)
            play('timp',when-.016,'3' if i in (2,3,4,6) else '1',2.629,-23.97+level,.003,.88,
                 pan=.12 if i%2 else -.13,dest=percussion)
        if i in (2,4,5,6):
            strike(when+1.877,bass,-20.96+level,1.122)
        for j,note in enumerate((inner,middle,top,tip)):
            play('harp',when+.061*j-.043,note,2.561,-36.5+.61*level,.005,.781,(j-1.5)*.19,.013)
        for j in (range(8) if i in (0,2,3,4,5,6) else (0,3,6)):
            note=(bass,fifth,inner,fifth,bass,inner,fifth,inner)[j]
            if note.endswith('1'):note=note[:-1]+'2'
            at=when+j*BEAT*.5+(.013 if j%2 else -.019)
            vol=level+[.48,-4.3,-2.83,.05,-2.6,-4.45,.22,-3.1][j]
            play('csp' if j%2 else 'csp2',at,note,.486,-26.05+vol,.005,.137,.14,.014,dest=pulse)
            if i in (2,3,4,5,6) and j in (1,2,4,5,7):
                play('vst',at+.014,tip if j in (1,4,7) else top,.435,-31.4+.56*vol,.003,.12,
                     -.28,.012,dest=pulse,detune=rng.uniform(-.023,.023))
    # The first two bars stay quiet near the glass. A horn on the left hands a
    # four-note call to the right, then the melody rises above both aircraft.
    lead=[(0.,'D4',2.8),(2.85,'C4',1.12),(4.,'A3',3.46),
          (8.,'G3',1.41),(9.49,'C4',1.36),(11.,'D4',2.19),
          (13.32,'E4',.64),(14.,'F4',1.46),(15.5,'E4',.53),
          (16.,'D4',3.39),(19.42,'A3',.61),(20.,'C4',1.31),
          (21.5,'F4',2.82),(24.28,'E4',2.34),(26.61,'D4',1.33),
          (28.,'G4',2.58),(30.66,'D4',1.39)]
    for beat,note,width in lead:
        high=note[:-1]+str(int(note[-1])+1)
        at=PAD+beat*BEAT
        side=-.19 if beat<12 or beat>=23 else .19
        amp=-23.4+intensity[int(beat//4)]*.77
        dur=BEAT*width+.34
        play('horn',at-.124,note,dur,amp,.244,.321,side,.012,detune=-.017)
        play('vln',at-.156,high,dur+.17,amp-5.41,.38,.49,-side*1.41,.015,detune=.018)
        if beat>=8:
            play('flute',at-.089,high,dur+.13,amp-9.42,.19,.32,.17,.017,lean=.0011)
    for i,(bt,pitch) in enumerate([(0.,'D4'),(1.41,'A4'),(2.92,'F4'),(4.,'C4'),(5.51,'A4'),
                                   (7.02,'C5'),(8.,'G4'),(10.,'E4'),(12.,'F4'),(14.,'A4'),
                                   (16.,'E4'),(18.,'G4'),(20.,'F4'),(23.,'A4'),(24.,'E4'),
                                   (27.,'C4'),(28.,'D4'),(29.5,'G4'),(31.,'A4')]):
        at=PAD+bt*BEAT
        play('piano',at,pitch,2.511,-28.48 if i<6 else -32.07,.003,.8,-.24,.013)
        play('harp',at+.032,pitch,2.344,-32.11,.005,.73,.24,.013)
    for at,note in [(3.14,'A5'),(5.05,'G5'),(12.5,'C6'),(17.53,'D6')]:
        play('bell',PAD+at,note,2.17,-44.,.004,.921,.21)
    for cut,amp in [(0,-36.),(5,-33.),(10,-35.),(12.50,-31.9),(16.81,-36.),(20.,-34.)]:
        sweep(PAD+cut,1.887,amp)
    bow+=pulse
    reflections=room(bow+percussion*.28,rng,3.111,.026,163.,6517.)
    full=bow+.307*reflections+.95*low+.91*percussion
    contour=automation(clock(len(full)/HZ)-PAD,[(-1.,.906),(1.,.90),(3.4,.871),(5.,.96),
                    (10.,.978),(12.42,.858),(14.52,1.),(16.49,.918),(17.5,.95),(20.,.93)])
    return colour(full*contour[:,None],27,14774.)

def air():
    rng=np.random.default_rng(8086)
    fx=track()
    t=clock(len(fx)/HZ)-PAD
    # Two separated passes sit beneath the score. The image changes sides
    # at the tail-camera cut, so the second sound crosses behind the first.
    for offset,lo,hi,level,pan,gains in [
      (24.71,59.,8103.,-6.82,[(-1.,.24),(3.,.04),(5.,-.41),(12.15,-.37),(12.84,.387),(20.,.33)],
       [(-1.,.53),(1.,.84),(4.35,.64),(8.,.77),(12.31,.826),(12.67,1.18),(15.,1.02),(20.,.82)]),
      (7.32,83.,6140.,-8.83,[(0.,.04),(5.,.51),(12.,.39),(12.78,-.33),(17.,-.611),(21.,-.87)],
       [(-1.,0.),(3.43,.04),(4.78,.33),(5.18,.59),(8.,.58),(12.3,.44),(14.43,.89),(17.71,1.09),(20.61,.203)])]:
        recording=decode('sound/343746.mp3',offset,len(fx)/HZ)
        assert len(recording)==len(fx)
        rec=colour(recording,lo,hi)
        side=automation(t,pan)
        rec*=np.sqrt(np.stack((1.-side,1.+side),axis=1))
        fx+=rec*db(level)*automation(t,gains)[:,None]
    for lo,hi,power in [(63,1162,-34.13),(639,6956,-40.85)]:
        bed=noise(rng,len(fx),lo,hi,-.42)
        wide=noise(rng,len(fx),lo,hi,-.47)
        flow=automation(t,[(i*.181,rng.uniform(.68,1.0))for i in range(-10,124)])
        wind=automation(t,[(-1.,1.03),(1.,1.6),(5.,.861),(11.8,.838),(13.,1.38),(18.42,.853),(20.,1.36)])
        fx+=db(power)*np.stack((.93*bed+.331*wide,.93*bed-.331*wide),1)*(wind*flow)[:,None]
    for sec,pan,strength in [(3.431,.26,-35.4),(5.165,.49,-34.31),(12.58,.21,-31.871),(16.69,-.571,-32.096)]:
        x=clock(2.522)
        y=noise(rng,len(x),124,4669,-.643)*envelope(x,.529,1.87)
        put(fx,PAD+sec-.565,y,strength,pan)
    return colour(fx,34.,15600.)

def extend(orig,bridge):
    """Blend the transitions just before the two incoming downbeats."""
    left=round(START*HZ)
    right=left+round(DURATION*HZ)
    pad=round(PAD*HZ)
    out=np.zeros((len(orig)+right-left,2),'f')
    # An equal-power overlap keeps the attack and all of the original gear sounds.
    fade=round(.406*HZ)
    a,b=left-fade,right-fade
    u=np.linspace(0.,np.pi/2,fade,endpoint=False,dtype='f')[:,None]
    out[:a]=orig[:a]
    out[a:left]=orig[a:left]*np.cos(u)+bridge[pad-fade:pad]*np.sin(u)
    out[left:b]=bridge[pad:pad+b-left]
    out[b:right]=bridge[pad+b-left:pad+right-left]*np.cos(u)+orig[a:left]*np.sin(u)
    out[right:]=orig[left:]
    assert np.array_equal(out[:a],orig[:a]) and np.array_equal(out[right:],orig[left:])
    return out

def master():
    check('audio')
    music=cue()
    fx=air()
    save('formation-score.wav',music)
    save('formation-effects.wav',fx)
    pad=round(PAD*HZ)
    print('Bridge instruments, effects',loudness(music[pad:-pad]),loudness(fx[pad:-pad]))
    bridge=glue(music*db(-.34)+fx*db(.72))
    bridge=protect(bridge*db(1.6))
    original=decode('master.wav')
    result=extend(original,bridge)
    levels=loudness(result)
    print('New cue',loudness(bridge[pad:-pad]),'Movie',levels)
    assert len(result)==90*HZ and np.isfinite(result).all() and levels[2]<-1.
    save('extended.wav',result)

if __name__=='__main__':master()
