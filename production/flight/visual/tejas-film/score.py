"""First Light, an original 28-bar score. 96 bpm, four beats to the bar.
Uses isolated, unsequenced VSCO 2 Community Edition notes and generated sounds.
Pitch names in the score use scientific pitch notation. The source libraries
use several different octave conventions.
"""
from functools import lru_cache
from pathlib import Path
import json
import numpy as np
from audio import (BASE,HZ,TAU,bus,clock,put,db,decode,save,room,noise,colour,
                   envelope,automation,gain_ref)

BEAT=.625
BAR=4*BEAT
PITCH={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}

def midi(name):
    return PITCH[name[0]]+12*(int(name[-1])+1)+{'':0,'s':1,'b':-1}[name[1:-1]]

def frequency(name):
    return 440.*2**((midi(name)-69)/12.)

PARTS={
    # amount to add to the label in semitones, highpass, lowpass, pan
    'db':(12,34,4900,.17), 'cello':(12,48,6600,.32),
    'csp':(12,47,7190,.23),'csp2':(12,47,6200,.21),
    'viola':(12,104,7100,.168),'vln':(12,158,8160,-.35),
    'vst':(12,160,8700,-.39),'flute':(12,207,8190,.065),
    'horn':(12,68,7120,-.144),'harp':(0,77,7340,.274),
    'piano':(0,73,6320,-.17),'bell':(12,418,8500,.26),
    'timp':(0,31,5400,.163)}
STRINGS={'vln','viola','cello','db'}
CLIPS=sorted(Path(file).name for file in json.loads(Path(__file__).with_name('audio.json').read_text())
             if file.startswith('score/'))

# Bass, open fifth, lower line, middle voice, high sustain, answering note.
CHORDS={
 'd':'D2 A2 D3 F3 A3 E4', 'b':'Bb1 F2 D3 F3 A3 D4',
 'c':'C2 G2 C3 E3 G3 D4', 'g':'G1 D2 Bb2 D3 G3 D4',
 'a':'A1 E2 C3 G3 A3 E4', 'f':'F1 C2 C3 F3 A3 C4',
 'p':'D2 A2 D3 G3 C4 E4', 'G':'G1 D2 B2 D3 A3 D4',
 's':'A1 E2 D3 F3 A3 D4', 'D':'D2 A2 D3 Fs3 A3 E4',
 'h':'C2 G2 C3 F3 G3 D4'}
BARS='d d b g d p b c d p f c d b h p d f G b s c b c g h D D'.split()
SWELL=[-13,-11,-9,-8,-6,-7,-5,-4,-4,-2, 0,-.8,-1.3,-3.1,-11,-10,
        -.5,.9,1.,-.4,-2,-2,-5.6,-4,-4,-5,-4,-10]
assert len(BARS)==len(SWELL)==28

@lru_cache(None)
def recordings(part):
    found=[file for file in CLIPS if file.startswith(part+'_')]
    if not found:
        raise RuntimeError('Missing instrument '+part)
    return [(Path(name).stem.split('_')[1],name) for name in found]

@lru_cache(maxsize=21)
def record(part,file):
    _,lo,hi,_=PARTS[part]
    raw=decode('score/'+file)
    return colour(raw,lo,hi)

def voices(rng,orchestra,low,shots):
    """Bind the players to either the original cue or the formation interlude."""
    def play(part,at,pitch,seconds,level,attack=.015,release=.39,pan=None,spread=0.,
             dest=orchestra,lean=0.,detune=0.):
        tune,_,_,p=PARTS[part]
        if pan is not None:
            p=pan
        if part=='timp':
            name=part+'_'+pitch+'.wav'
            diff=0
        else:
            note=midi(pitch)
            ref,name=min(recordings(part),key=lambda entry:abs(note-midi(entry[0])-tune))
            diff=note-midi(ref)-tune
        sample=record(part,name)
        ratio=2**((diff+detune)/12.)
        if part in STRINGS:
            offset=rng.uniform(.195,.523)*HZ
        elif part=='horn':
            offset=.073*HZ
        else:
            offset=0.
        length=min(int((len(sample)-offset-2)/ratio),round(HZ*seconds))
        pos=np.arange(length)*ratio+offset
        if lean:
            pos-=HZ*lean*(1.-np.exp(-np.arange(length)/HZ*15.))
        whole=np.clip(pos.astype('i'),0,len(sample)-2)
        fract=(pos-whole).astype('f')[:,None]
        a=sample[whole]*(1.-fract)+sample[whole+1]*fract
        time=clock(length/HZ)
        a/=gain_ref(a)
        amp=envelope(time,attack,min(release,seconds*.64))
        if part in STRINGS or part=='horn':
            amp*=.86+.286*np.sin(3.55*time/seconds-.5)
        put(dest,at+rng.uniform(-spread,spread),a*amp[:,None],level,p)

    def foundation(at,bass,duration,level):
        t=clock(duration)
        f=frequency(bass)
        phi=TAU*f*t.astype('d')
        # Slightly detuned overtones, centred low end.
        sub=.92*np.sin(phi)+.39*np.sin(2.001*phi)+.18*np.cos(3.*phi)+.10*np.sin(5.001*phi)
        sub+=.102*np.sin(3.009*phi)+.07*np.sin(6.013*phi)
        put(low,at,sub*envelope(t,.272,.763),level)

    def strike(at,key,level,duration=1.46):
        t=clock(duration)
        env=envelope(t,.0023,.27)
        f=frequency(key)
        if f>67.:
            f*=.5
        tone=.83*np.sin(TAU*(f*t+2.98*(1.-np.exp(-23.*t))))*np.exp(-3.52*t)
        wood=noise(rng,len(t),82.,784.)*.44*np.exp(-13.61*t)
        hit=wood+tone+.487*np.sin(TAU*(f*1.518*t+.635*(1.-np.exp(-45.*t))))*np.exp(-6.174*t)
        put(shots,at,hit*env,level)
        for delay,pan in [(.014,-.36),(.039,.30)]:
            body=noise(rng,len(t),74.,376.)
            put(shots,at+delay,body*np.exp(-9.155*t)*env,level-7.,pan)

    def sweep(end,seconds,level):
        t=clock(seconds)
        amp=envelope(t,seconds*.97,.062)*(t/seconds)**2
        for pan in [-.51,.51]:
            bright=noise(rng,len(t),970.,10660.,-.42)
            mid=noise(rng,len(t),129.,1018.,-.58)
            put(shots,end-seconds,.83*amp*(bright*.42+mid),level,pan)
    return play,foundation,strike,sweep


def orchestra():
    rng=np.random.default_rng(84822)
    orchestra,ostinato,low,shots=bus(),bus(),bus(),bus()
    play,foundation,strike,sweep=voices(rng,orchestra,low,shots)
    for i,(symbol,lift) in enumerate(zip(BARS,SWELL)):
        bass,fifth,inner,middle,tenor,sop=notes=CHORDS[symbol].split()
        at=i*BAR
        if i==27:
            break
        dur=5.04 if i==26 else 2.984
        if i<14 or i>=16:
            foundation(at,bass,dur,-22.3+lift)
        if i==15:
            continue
        if i>=2 and i!=14:
            play('db',at-.139,bass,dur+.052,-28.+lift,.357,.694,spread=.019)
        play('cello',at-.17,fifth,dur+.079,-29.44+lift,.641,.738,spread=.024)
        if i>=2:
            play('viola',at-.242,inner,dur+.007,-31.2+lift,.701,.46,spread=.016)
            play('viola',at-.234,middle,dur+.15,-32.4+lift,.623,.642,-.164,.022,detune=.019)
        if i>=3:
            play('vln',at-.237,tenor,dur+.094,-33.541+lift,.637,.61,-.39,.021)
            play('vln',at-.202,sop,dur,-31.419+lift,.78,.61,.28,.02,detune=-.023)
        if 6<=i<14 or 16<=i<24:
            play('horn',at-.089,inner,dur-.028,-31.0+lift,.412,.593,.271,.021)
        if 4<=i<14 or 16<=i<=24:
            # An uneven bow pattern underneath the more legato horns.
            marks=[0,3,6] if i in (4,5,22,23,24) else [0,1,2,3,4,5,6,7]
            for j in marks:
                late=.014 if j%2 else 0.
                pos=at+j*BEAT/2-.027+late
                note=[bass,fifth,inner,fifth,bass,fifth,inner,fifth][j]
                if midi(note)<36:
                    note=note[:-1]+'2'
                amp=[.97,-5.2,-3.8,.0,-3.2,-5.1,.83,-3.51][j]
                play('csp2' if (i+j)%2 else 'csp',pos,note,.518,
                     -25.6+lift+amp,.004,.146,spread=.017,dest=ostinato)
                if i>=8 and i not in [13,22,23,24] and j in [1,2,4,5,7]:
                    high=[sop,tenor,sop,tenor,tenor,sop,tenor,sop][j]
                    play('vst',pos+.02,high,.416,-31.51+lift+amp*.46,.003,.117,
                         spread=.01,dest=ostinato,detune=rng.uniform(-.029,.029))
        if i in (4,6,8,9,10,11,12,13,16,17,18,19,20,21,23,24,25,26):
            strike(at,bass,-15.72+lift)
            drum='3' if symbol in 'dpcDh' else '1'
            play('timp',at-.012,drum,2.475,-23.76+lift,.003,.819,
                 pan=-.1 if i%2 else .093,dest=shots)
            if i in (6,8,9,10,11,12,16,17,18,19,21,23):
                strike(at+1.877,bass,-20.57+lift,.943)
            if i in (9,12,16,18):
                play('timp',at+1.532,'5',1.192,-29.3+lift,.003,.425,dest=shots)
    # The first five-note phrase returns at the end, this time in D major.
    figure=[(.674,'D4',-27.),(1.88,'A4',-32.),(3.123,'E4',-28.),(4.996,'F4',-28.2),
            (6.262,'D4',-30.),(7.512,'A3',-27.),(8.412,'C4',-34.),(9.38,'D4',-30.),
            (10.012,'A4',-26.),(11.265,'E4',-29.),(12.487,'G4',-29.3),
            (13.738,'F4',-31.),(14.364,'E4',-32.),(15.009,'D4',-28.),
            (47.511,'D4',-26.),(48.43,'A4',-31.),(50.018,'F4',-29.),
            (51.261,'E4',-31.),(52.513,'D4',-28.),(54.375,'A3',-29.),
            (55.633,'F4',-30.),(56.25,'E4',-30.),(57.496,'G4',-29.),
            (60.024,'D4',-28.),(61.243,'A3',-30.),(62.487,'C4',-29.),
            (63.761,'G4',-30.),(64.39,'E4',-31.),(65.038,'D4',-24.84),
            (65.67,'A4',-27.),(66.878,'Fs4',-27.3),(67.51,'D4',-25.856)]
    for i,(at,pitch,level) in enumerate(figure):
        play('piano',at,pitch,3.47,level,.004,.949)
        if i%3!=1:
            play('harp',at+.027,pitch,3.265,level-5.,.004,.719)
    for at,note in [(1.87,'A5'),(10.,'A5'),(17.49,'E5'),(42.53,'C6'),(65.13,'D6')]:
        play('bell',at,note,2.16,-43.8,.004,.934)
    for bar in [2,4,5,6,7,8,9,11,13,16,17,18,19,20,21,24,25,26]:
        names=CHORDS[BARS[bar]].split()[2:]
        for j,pitch in enumerate(names):
            play('harp',bar*BAR+.047*j-.031,pitch,2.873,-36.71+.52*SWELL[bar],
                 .004,.693,pan=(j-1.5)*.236,spread=.008)
    # A descending answer in the viola register introduces the first high pass.
    arc=[(6.,'D4',1.25),(6.34,'C4',1.04),(6.68,'A3',1.32),
         (7.,'G3',2.42),(7.71,'A3',1.26),(8.,'D4',3.26),
         (9.,'G3',1.58),(9.48,'C4',1.39),(9.83,'D4',.81),
         (10.,'F4',2.65),(10.74,'E4',1.21),(11.,'C4',2.379),
         (11.61,'G3',1.56),(12.,'A3',1.64),(12.47,'D4',1.736),(13.,'F4',3.356),
         (15.51,'A3',1.873),(16.,'D4',2.438),(16.655,'E4',1.436),
         (17.,'F4',2.809),(17.749,'C4',1.189),(18.,'G4',2.87),
         (18.744,'D4',1.092),(19.,'F4',2.66),(19.747,'E4',1.09),(20.,'D4',2.16),
         (20.551,'A3',1.688),(21.,'C4',2.92),(21.756,'G3',1.162),
         (22.,'F3',3.292),(23.,'G3',3.936),(24.,'D4',3.553),(25.,'C4',3.796),
         (26.,'D4',5.483)]
    for bar,note,beats in arc:
        at=bar*BAR
        amp=-23.6+.73*SWELL[int(bar)]
        length=beats*BEAT+.36
        play('horn',at-.118,note,length,amp,.226,.327,pan=-.09,detune=-.023)
        upper=note[:-1]+str(int(note[-1])+1)
        play('vln',at-.143,upper,length+.165,amp-5.69,.34,.469,.31,.026)
        if 9.8<=bar<13.6 or 16.<=bar<=21.:
            play('flute',at-.075,upper,length+.028,amp-9.19,.244,.35,.069,.011,lean=.0017)
    for at,note,sec in [(6.253,'A4',1.391),(7.45,'G4',1.578),(8.826,'D4',1.433),
                        (9.986,'E4',1.66),(11.26,'A4',1.47),(12.488,'G4',2.429),
                        (55.01,'F4',2.74),(57.507,'E4',1.68),(58.972,'G4',1.34),
                        (60.,'A4',2.66),(62.5,'G4',2.67),(65.,'Fs4',1.96),(66.631,'E4',.722),
                        (67.224,'D4',1.83)]:
        play('flute',at-.067,note,sec,-32.12,.237,.48,.112,.032,lean=.0023)
    for end,dur,level in [(6.25,1.6,-43.),(10.,2.34,-37.),(15.,2.91,-34.),
                          (22.5,2.41,-36.),(25.,1.8,-32.),(27.51,1.98,-35.),
                          (40.,2.,-33.),(42.496,1.7,-34.),(45.,2.113,-36.),
                          (52.49,2.481,-34.),(57.156,.78,-37.),(65.,2.68,-35.)]:
        sweep(end,dur,level)
    # A deep pause lets the panned jet cross the speakers without a downbeat.
    t=clock(len(low)/HZ)
    duck=automation(t,[(.0,.0),(.31,.82),(5.4,.92),(12.,.98),(16.,1.),
                       (21.96,1.),(22.53,.68),(24.78,.74),(25.13,1.),
                       (33.869,.97),(35.58,.42),(36.478,.23),(38.479,.31),(39.81,.97),
                       (54.477,.94),(56.834,.611),(57.18,.45),(58.281,.94),
                       (65.05,1.),(67.1,.876),(68.474,.644),(69.79,0.)])
    orchestra+=ostinato
    wet=room(orchestra+shots*.26,rng,3.11,.026,163,6517)
    full=orchestra+.314*wet+low*.948+shots*.906
    return colour(full*duck[:,None],27.,14774.)

if __name__=='__main__':
    save('score.wav',orchestra())
    print(len(CLIPS),'sampled notes')
