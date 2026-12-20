"""PCM helpers for the original stereo soundtrack. All times in seconds."""
import os
from pathlib import Path
import subprocess
import numpy as np
from cut import N,FPS

BASE=Path(os.environ.get('TEJAS_FILM_ROOT',Path.cwd())).resolve()/'.research/tejas-film'
HZ=48000
TOTAL=N*HZ//FPS
TAU=2.*np.pi

def db(level):
    return 10**(level/20.)

def clock(sec):
    return np.arange(round(sec*HZ),dtype='f')/HZ

def automation(t,points):
    times,vals=zip(*points)
    return np.interp(t,times,vals).astype('f')

def envelope(t,attack,release):
    def curve(v):
        v=np.clip(v,0.,1.)
        return v*v*(3.-2.*v)
    return curve(t/max(.0001,attack))*curve((t[-1]-t)/max(.0001,release))

def decode(path,start=0.,duration=None):
    command=['ffmpeg','-v','error','-nostdin','-ss',str(start),'-i',str(BASE/path)]
    if duration:
        command+=['-t',str(duration)]
    command+=['-ar',str(HZ),'-ac','2','-f','f32le','-']
    return np.frombuffer(subprocess.check_output(command),'<f4').reshape(-1,2).copy()

def save(path,audio):
    assert np.isfinite(audio).all()
    subprocess.run(['ffmpeg','-v','error','-nostdin','-y','-ar',str(HZ),'-ac','2','-f','f32le',
                    '-i','-','-c:a','pcm_f32le',str(BASE/path)],check=True,input=audio.astype('<f4').tobytes())

def band(f,lo,hi):
    # Two soft roll-offs, with the lowest frequencies kept away from DC.
    hi_cut=1./np.sqrt(1.+(f/hi)**6)
    return hi_cut/np.sqrt(1.+(lo/np.maximum(.1,f))**6)

def colour(a,lo=30.,hi=16000.,tilt=0.):
    n=2**(len(a)+1535).bit_length()
    f=np.fft.rfftfreq(n,1./HZ).astype('f')
    v=band(f,lo,hi)*(np.maximum(36.,f)/400.)**tilt
    if a.ndim==2:
        v=v[:,None]
    b=np.fft.rfft(a,n,axis=0)
    return np.fft.irfft(b*v,n,axis=0)[:len(a)].astype('f')

def noise(rng,length,lo,hi,tilt=-.33):
    a=colour(rng.standard_normal(length,dtype='f'),lo,hi,tilt)
    return a/max(1.e-8,np.std(a))

def gain_ref(a):
    n=min(len(a),1920)
    s=a[:len(a)//n*n].reshape(len(a)//n,-1)
    # Highest 40 ms level is stable across short plucks and long soft attacks.
    return max(1e-7,float(np.sqrt((s*s).mean(1).max())))

def put(bus,at,signal,level=0.,pan=0.):
    if signal.ndim==1:
        signal=signal[:,None]
    p=round(at*HZ)
    i,j=max(0,p),min(len(bus),p+len(signal))
    if i>=j:
        return
    angle=(pan+1.)*np.pi*.25
    mult=db(level)*np.sqrt(2.)*np.array([np.cos(angle),np.sin(angle)],'f')
    bus[i:j]+=signal[i-p:j-p]*mult

def room(audio,rng,seconds=2.92,delay=.026,low=113,top=7100):
    """Short early reflections plus different diffuse tails in L and R."""
    t=clock(seconds)
    n=2**(len(audio)+len(t)).bit_length()
    out=np.zeros_like(audio)
    for channel in [0,1]:
        start=t-delay
        impulse=(.68*noise(rng,len(t),low,top,-.06)*np.exp(-np.maximum(start,0)*7.53/seconds)
                 +.46*noise(rng,len(t),low,1640.)*np.exp(-np.maximum(start,0)*5.18/seconds))
        impulse*=np.clip(start/.038,0.,1.)
        impulse/=max(.001,np.linalg.norm(impulse))
        for at,k in ((.004,.4),(.013,-.21),(.021,.19),(.065,.1)):
            impulse[round((delay+at+rng.uniform(.001,.006))*HZ)]+=k
        dry=audio[:,channel]*.79+audio[:,1-channel]*.21
        out[:,channel]=np.fft.irfft(np.fft.rfft(dry,n)*np.fft.rfft(impulse,n),n)[:len(audio)]
    return out

def bus():
    return np.zeros((TOTAL,2),'f')
