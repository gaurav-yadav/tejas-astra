"""Describe a matched exterior render pair against a second full-detail noise sample."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

import numpy as np
from PIL import Image


def _sum3(a):
    """Sum each fully contained 3x3 patch. Signed 16 bits cover ±9*255."""
    rows = a[:-2] + a[1:-1] + a[2:]
    return rows[:, :-2] + rows[:, 1:-1] + rows[:, 2:]


def _differences(full, other):
    delta = np.subtract(other, full, dtype=np.int16)
    peak = np.abs(delta).max(axis=2)
    # Keep a channel's signed average only when at least six neighbours
    # (including the centre) moved in the same direction as that average.
    strength = np.zeros_like(peak[1:-1, 1:-1])
    for channel in np.moveaxis(delta, 2, 0):
        total = _sum3(channel)
        for sign in (-1, 1):
            votes = _sum3((sign*channel > 0).astype(np.int16))
            np.maximum(strength, sign*total, out=strength, where=votes >= 6)
    return peak, strength


def _stats(noise, change, mask, scale=1, offset=0):
    control, test = noise[mask], change[mask]
    if not test.size:
        return None
    # Nearest-rank percentile, with no interpolation between code values.
    rank = (99*control.size-1)//100
    p99 = int(np.partition(control, rank)[rank])
    above = mask & (change > p99) & (change > noise)
    count = int(above.sum())
    box = peak = None
    if count:
        xs = np.flatnonzero(above.any(axis=0)) + offset
        ys = np.flatnonzero(above.any(axis=1)) + offset
        box = [int(xs[0]), int(ys[0]), int(xs[-1])+1, int(ys[-1])+1]
        y,x = np.unravel_index(np.where(above,change,0).argmax(), change.shape)
        peak = [int(x)+offset, int(y)+offset]
    return dict(samples=int(test.size), noiseMean=float(control.mean()/scale), noiseP99=p99/scale,
                noiseMax=int(control.max())/scale, mean=float(test.mean()/scale), maximum=int(test.max())/scale,
                changed=int(np.count_nonzero(test)), changedFraction=float(np.count_nonzero(test)/test.size),
                aboveNoise=count, aboveNoiseFraction=count/test.size, aboveNoiseBox=box,
                aboveNoisePeakXY=peak)


def measure(full, repeat, distant, region):
    """Three uint8 RGB arrays, plus top-left x0,y0,x1,y1 with exclusive ends."""
    for a in (full, repeat, distant):
        if not (isinstance(a,np.ndarray) and a.dtype == np.uint8 and a.ndim == 3
                and a.shape[2] == 3 and a.size):
            raise ValueError('Expected three nonempty uint8 RGB images')
        if a.shape != full.shape:
            raise ValueError('Image sizes differ')
    h,w = full.shape[:2]
    if not (isinstance(region,(tuple,list)) and len(region)==4 and all(type(v) is int for v in region)):
        raise ValueError('Supply an integer canopy rectangle x0 y0 x1 y1')
    x0,y0,x1,y1 = region
    if not (0 <= x0 < x1 <= w and 0 <= y0 < y1 <= h and (x1-x0)*(y1-y0) < w*h):
        raise ValueError('Canopy and rest must both be nonempty and within the frame')
    inside = np.zeros((h,w),dtype=bool)
    inside[y0:y1,x0:x1] = True
    noise, noise3 = _differences(full, repeat)
    change, change3 = _differences(full, distant)
    coverage = _sum3(inside.astype(np.int16))

    def summarize(mask, patches):
        result = _stats(noise, change, mask)
        result['coherent3x3'] = _stats(noise3, change3, patches, scale=9, offset=1)
        return result

    return dict(size=[w,h], region=list(region), identicalControls=not bool(noise.any()),
                canopy=summarize(inside, coverage==9), rest=summarize(~inside, coverage==0))


def _read(path):
    raw = Path(path).read_bytes()
    try:
        with Image.open(BytesIO(raw), formats=['PNG']) as check:
            check.verify()
        with Image.open(BytesIO(raw), formats=['PNG']) as im:
            if raw[24] != 8 or im.mode not in ('RGB','RGBA') or im.n_frames != 1:
                raise ValueError('Expected a single RGB or opaque RGBA 8-bit PNG')
            if 'transparency' in im.info or (im.mode=='RGBA' and im.getextrema()[3][0]!=255):
                raise ValueError('Use an opaque render')
            pixels = np.array(im.convert('RGB'))
    except (OSError, ValueError, SyntaxError, IndexError, Image.DecompressionBombError) as exc:
        raise ValueError(f'{path}: invalid PNG ({exc})') from exc
    if np.all(pixels == pixels[0,0]):
        raise ValueError(f'{path}: uniform frame, check the render')
    return pixels, sha256(raw).hexdigest()


def compare(full, repeat, distant, region):
    """Load PNG paths. Caller verifies camera, lighting, render settings and seed pairing."""
    paths = [Path(p) for p in (full,repeat,distant)]
    if any(p.samefile(q) for i,p in enumerate(paths) for q in paths[:i]):
        raise ValueError('Provide three separate render files')
    frames, hashes = zip(*(_read(path) for path in paths))
    result = measure(*frames, region)
    result['sha256'] = dict(zip(('full','repeat','distant'),hashes))
    return result


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('full',help='Full detail, seed A')
    cli.add_argument('repeat',help='Full detail, independent seed B')
    cli.add_argument('distant',help='Distant detail, seed A')
    cli.add_argument('--region',required=True,type=int,nargs=4,metavar=('X0','Y0','X1','Y1'))
    args = cli.parse_args()
    try:
        print(json.dumps(compare(**vars(args)),indent=2,allow_nan=False))
    except (ValueError,OSError) as exc:
        cli.error(str(exc))
