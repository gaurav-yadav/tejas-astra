"""Balance the two stereo stems, leaving room for the AAC transients."""
import argparse
import re
import subprocess
import numpy as np
from audio import BASE,HZ,TOTAL,clock,automation,decode,save,db,envelope
from inputs import check

def loudness(a):
    p=subprocess.run(['ffmpeg','-hide_banner','-nostdin','-f','f32le','-ar',str(HZ),'-ac','2',
                      '-i','-','-af','ebur128=peak=true','-f','null','-'],
                     input=np.asarray(a,dtype='<f4').tobytes(),stderr=subprocess.PIPE,check=True)
    stats=p.stderr.decode().split('Summary:')[-1]
    return tuple(float(re.search(k+r':\s+([\-0-9.]+)',stats)[1]) for k in ['I','LRA','Peak'])

def follow(values,decay):
    result=values.copy()
    prev=0.
    for i,v in enumerate(values):
        prev=max(prev*decay,v)
        result[i]=prev
    return result

def gain_curve(reduction,block):
    g=db(-reduction)
    return np.interp(np.arange(len(g)*block)/block-.5,np.arange(len(g)),g).astype('f')[:,None]

def glue(a):
    # Broad, slow control. The short mechanical transients still cut through.
    n=HZ//100
    vol=np.sqrt(np.mean(a.reshape(-1,n*2)**2,axis=1))
    rms=np.convolve(vol,np.ones(17)/17,'same')
    over=.277*np.maximum(0.,20.*np.log10(rms+1.e-7)+21.)
    gr=follow(over,.976)
    return a*gain_curve(np.convolve(gr,np.ones(11)/11,'same'),n)

def protect(a,ceiling=-2.14):
    # Link the channels. Hold for 5 ms on either side of each transient, and
    # interpolate the surrounding gain in time to avoid hard clipping.
    n=HZ//1000
    peaks=np.max(abs(a.reshape(-1,n*2)),axis=1)
    needed=np.maximum(0.,20.*np.log10(peaks+1.e-8)-ceiling)
    ahead=np.max(np.lib.stride_tricks.sliding_window_view(np.pad(needed,(5,5)),11),axis=1)
    gr=follow(follow(ahead,.9865)[::-1],.755)[::-1]
    return a*gain_curve(np.convolve(gr,np.ones(9)/9,'same'),n)

def mix(music,fx):
    t=clock(TOTAL/HZ)
    orchestra=automation(t,[(0.,1.7),(5.6,1.94),(14.95,.5),(21.38,0.),(24.98,-.77),
                            (34.88,-.24),(40.,-.69),(49.,-.37),(58.,-.31),(65.,0.),(70.,.36)])
    atmos=automation(t,[(0.,3.2),(7.,2.),(14.,1.36),(19.,1.4),(23.,.65),(28.,1.12),
                        (34.,.05),(36.,.46),(38.,.67),(46.,.64),(54.,.96),(57.22,1.31),
                        (60.,.65),(66.,-.98),(70.,-1.)])
    a=music*db(orchestra)[:,None]+fx*db(atmos)[:,None]
    master=glue(a)*envelope(t,.113,.904)[:,None]
    target=-16.2
    gain=target-loudness(master)[0]
    for _ in range(3):
        final=protect(master*db(gain))
        lufs,span,peak=loudness(final)
        if abs(lufs-target)<.16:
            break
        gain+=target-lufs
    print('Gain %.2f dB, %.1f LUFS, range %.1f LU, peak %.1f dBTP'%(gain,lufs,span,peak))
    assert np.isfinite(final).all() and peak<=-1.2 and abs(lufs-target)<.31
    return final

if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('--mix-only',action='store_true',help='Read both existing 48 kHz stems')
    opts=arg.parse_args()
    if not opts.mix_only:
        from foley import effects
        from score import orchestra
        check('audio')
        save('score.wav',orchestra())
        save('effects.wav',effects())
    save('master.wav',mix(decode('score.wav'),decode('effects.wav')))
