"""Check visible motion in the four-camera V80 review, using the current Lua sweep."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image

ROOT = next(p for p in Path(__file__).resolve().parents if (p/'production/flight/live3d').is_dir())
ARCHIVE = ROOT/'production/evidence/mac-live-04'
REVIEW = ARCHIVE/'recheck/motion.mp4'
V80 = '09a1efb917f54a9d3ef37ce353ba898576f469ca8cb1d5eb27523da11dc327dd'
WINGS = {'outerL': (65,172), 'innerL': (182,226), 'innerR': (412,456), 'outerR': (466,578)}
CAMERAS = {'canopy': (640,0), 'main': (0,360), 'bay': (640,360)}
QUADRANTS = {**CAMERAS, 'trailing': (0,0)}
# Outbound spans with continuous, visible movement. Leave actual holds alone.
ACTIVE = {'canopy': [(24,72)], 'main': [(12,68)], 'bay': [(12,64),(76,92)]}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def trace():
    raw = subprocess.check_output(['node', ROOT/'production/flight/live3d/scrub.mjs'], timeout=20)
    rows = json.loads(raw)['poses']
    require([r['name'] for r in rows] == [f'frame{i:03}' for i in range(193)], 'Lua sequence')
    return {k: np.array([r['state'][k] for r in rows], dtype=float) for k in
            ('pitch','roll','yaw','gearTravel','canopyTravel','airbrakeTravel')}


def still(name, size):
    with Image.open(ARCHIVE/'views'/(name+'.jpg')) as im:
        require(im.size == (1440,810) and im.mode == 'RGB', name + ' dimensions/colour')
        return np.asarray(im.resize(size), dtype=np.float32)


def decode(movie):
    info = json.loads(subprocess.check_output(
        ['ffprobe','-v','error','-show_streams','-of','json',movie], timeout=15))['streams']
    require(len(info) == 1 and info[0].get('codec_type') == 'video', 'expected one silent video track')
    stream = info[0]
    require((stream['width'], stream['height'], stream['avg_frame_rate']) == (1280,720,'24/1'),
            'expected the four-view 1280 × 720, 24 fps review')
    command = ['ffmpeg','-nostdin','-v','error','-xerror','-i',movie,'-fps_mode','passthrough',
               '-pix_fmt','rgb24','-f','rawvideo','-']
    with subprocess.Popen(command, stdout=subprocess.PIPE) as decoder:
        for i in range(193):
            raw = decoder.stdout.read(1280*720*3)
            require(len(raw) == 1280*720*3, f'missing video frame {i}')
            yield np.frombuffer(raw, dtype=np.uint8).reshape(720,1280,3)
        require(not decoder.stdout.read(1), 'extra frame after 192')
        require(decoder.wait() == 0, 'video decode failed')


def measure(movie):
    up, down = (still('trailing-pitch'+k, (640,360)) for k in ('Up','Down'))
    out = {k: [] for k in (*WINGS,'fin','brakeL','brakeR',*QUADRANTS)}
    for frame in decode(movie):
        # Project each trailing strip onto the still-to-still image change.
        # This is a texture/silhouette score, not a linear estimate of angle.
        for k,(x1,x2) in WINGS.items():
            box = np.s_[151:200, x1:x2]
            change = up[box] - down[box]
            out[k].append(((frame[box]-down[box])*change).sum() / (change*change).sum())
        # Rear fin's dark vertical line, and the two dark plate interiors.
        dark = np.maximum(120-frame[45:134,300:342].mean(axis=2), 0).sum(axis=0)
        require(dark.sum() > 0, 'fin marker invisible')
        out['fin'].append(dark @ np.arange(42) / dark.sum())
        for k,(x1,x2) in [('brakeL',(247,291)),('brakeR',(343,393))]:
            out[k].append(np.count_nonzero(frame[102:143,x1:x2].mean(axis=2) < 100))
        image = Image.frombuffer('RGB',(1280,720),frame,'raw','RGB',0,1)
        for k,(x,y) in QUADRANTS.items():
            crop = image.crop((x,y,x+640,y+360))
            out[k].append(np.asarray(crop.resize((160,90),Image.Resampling.BOX)))
    return {k: np.array(values, dtype=np.float32) for k,values in out.items()}


def sill_levels(frames):
    # Seven locations along the fixed port sill in this specific 160 x 90
    # canopy crop. The median ignores local texture and isolated codec noise.
    x = [73, 79, 85, 91, 96, 102, 108]
    y = [75, 73, 70, 67, 64, 60, 55]
    return np.median(frames[:, y, x, :].mean(axis=2), axis=1)


def patch_result(frames, pairs):
    """Largest mean absolute RGB change over 16 x 16 source pixels at matched travel."""
    require(len(pairs) > 0, 'no paired frames')
    # The 160 x 90 images average source pixels in 4 x 4 groups. A summed
    # area table tests every adjacent group of four rows and four columns.
    # Add all 48 channel differences before dividing. A float32 RGB
    # mean per pixel can round an exact threshold case down.
    changes = np.subtract(frames[pairs], frames[192-pairs], dtype=np.float32)
    delta = np.abs(changes).sum(axis=3, dtype=np.float64)
    sums = np.pad(delta, ((0,0),(1,0),(1,0))).cumsum(1, dtype=np.float64).cumsum(2)
    total = sums[:,4:,4:] - sums[:,:-4,4:] - sums[:,4:,:-4] + sums[:,:-4,:-4]
    require(np.isfinite(total).all(), 'non-finite patch measurement')
    at,y,x = np.unravel_index(total.argmax(), total.shape)
    frame = int(pairs[at])
    return dict(pairs=len(pairs), peak=round(float(total.max()) / 48,3),
                frames=[frame,192-frame], topLeft=[int(x)*4,int(y)*4],
                flaggedPairs=int((total.max(axis=(1,2)) >= 32*48).sum()))


def compare_patches(data, state):
    full = np.arange(96)
    brake = state['airbrakeTravel']
    # Only the rear view contains the two asymmetric airbrake sweeps.
    # Its other control poses match by construction in scrub.mjs.
    rear = full[np.isclose(brake[full], brake[192-full])]
    return {k: patch_result(data[k], rear if k=='trailing' else full)
            for k in QUADRANTS}


def check_motion(data, state):
    result = {}
    for k in (*WINGS,'fin'):
        values = data[k]
        expected = state['yaw'] if k=='fin' else state['pitch'] + (-1 if k.endswith('L') else 1)*state['roll']
        require(np.ptp(values) > (5 if k=='fin' else .65), k+' insufficient visible movement')
        correlation = float(np.corrcoef(values, expected)[0,1])
        require(correlation > (.97 if k=='fin' else .94), k+' direction or phase')
        tolerance = .8 if k=='fin' else .06
        require(np.max(np.abs(values-values[::-1])) < tolerance, k+' return mismatch')
        if k in WINGS:
            require(values[expected==1].min() > .78 and values[expected==-1].max() < .14,
                    k+' endpoint mismatch')
            require(np.max(np.abs(np.diff(values))) < .18, k+' sudden step')
        result[k] = {'pixelCorrelation': round(correlation,4)}

    # The brake sweep uses 24 ticks out and 32 back. Only match equal travel.
    travel = state['airbrakeTravel']
    for k in ('brakeL','brakeR'):
        values = data[k]
        require(values[travel==0].max() < 20 and values[travel==1].min() > 700, k+' open/closed')
        pairs = []
        for t in np.arange(1,8)/8:
            hits = values[np.isclose(travel,t)]
            require(len(hits)==2 and abs(hits[0]-hits[1]) < 30, k+f' unequal at {t:g}')
            pairs.append(hits[0])
        require(np.min(np.diff(pairs[1:])) > 55, k+' stalled or reversed opening')
        result[k] = {'darkPixelsAtEighths': list(map(int,pairs))}

    for k in CAMERAS:
        pose = 'canopy' if k=='canopy' else 'gear'
        frames = data[k]
        if k == 'canopy':
            # A whole strip can go black on both legs and still match its return.
            # Archived medians were above 138. A faulty batch fell below 17.
            bad = np.flatnonzero(sill_levels(frames) < 64)
            if bad.size:
                raise ValueError(f'canopy sill dark at {bad[0]} ({bad.size} frames)')
        reverse = np.abs(frames[:96]-frames[:96:-1]).mean(axis=(1,2,3))
        require(reverse.max() < 1, k+' unmatched return at '+str(reverse.argmax()))
        for start,end in ACTIVE[k]:
            steps = np.abs(np.diff(frames[start:end+1:4],axis=0)).mean(axis=(1,2,3))
            require(steps.min() > .55, k+' stalled at '+str(start+4*steps.argmin()))
        errors = []
        for pct in (0,25,50,75,100):
            match = np.isclose(state[pose+'Travel'], pct/100)
            require(match.any(), k+f' missing {pct}%')
            ref = still(f'{k}-{pose}{pct}',(160,90))
            error = float(np.abs(frames[match]-ref).mean(axis=(1,2,3)).max())
            require(error < 3, k+f' wrong image at {pct}% (mean RGB error {error:.2f})')
            errors.append(round(error,3))
        result[k] = {'quarterRGBErrors': errors, 'maxReturnError': round(float(reverse.max()),3)}
    return result


def check(data, state):
    # Include all local findings even if a separate movement or sill test fails.
    patches = compare_patches(data, state)
    issues = [f"{name} patch changed in {report['flaggedPairs']} pairs, "
              f"peak {report['peak']} at {report['frames']} and {report['topLeft']}"
              for name,report in patches.items() if report['flaggedPairs']]
    try:
        result = check_motion(data, state)
    except ValueError as error:
        raise ValueError('\n'.join([str(error), *issues])) from error
    require(not issues, '\n'.join(issues))
    return {**result, 'patches': patches}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('movie', nargs='?', type=Path, default=REVIEW)
    args = parser.parse_args()
    require(json.loads((ARCHIVE/'verification.json').read_text())['source']==V80 and
            json.loads((ARCHIVE.parent/'mk1-exterior/log/V80.json').read_text())['saved']==V80,
            'V80 archive identity')
    state = trace()
    results = check(measure(args.movie),state)
    print(json.dumps(dict(source=V80, movieSHA256=sha256(args.movie.read_bytes()).hexdigest(),
                          frames=193, results=results),indent=2))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError, KeyError) as exc:
        sys.exit(f'FAIL motion review — {exc}')
