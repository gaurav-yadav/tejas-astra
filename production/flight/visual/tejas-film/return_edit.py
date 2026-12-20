"""Make a 92.5-second option without re-encoding any published picture.

The branch carries the middle 15 seconds, including both joins, and the final
AAC mix. Joining them to the published film needs only Python 3 and FFmpeg.
Use --pack only when rebuilding from the local 16-bit render and sound files.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path.cwd()
BASE = Path(os.environ.get('TEJAS_FILM_ROOT', ROOT)).resolve()/'.research/tejas-film'
FILMS = ROOT/'production/evidence/tejas-film'
PUBLISHED = FILMS/'Tejas-Mk1-First-Light-Extended.mp4'
EXTRA = FILMS/'return'
MIDDLE = 'First-Light-Return-Sequence.mp4'
AUDIO = 'First-Light-Return.m4a'
DEST = BASE/'Tejas-Mk1-First-Light-Return.mp4'
FPS = 24
SPLICE = 1620
INSERT = 60


def ff(*args):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-n', *args], check=True)


def picture(path, start, frames, dest):
    # The input files have closed GOPs at each of these cut points.
    ff('-ss', str(start/FPS), '-i', path, '-map', '0:v:0', '-map_chapters', '-1',
       '-map_metadata', '-1', '-frames:v', str(frames), '-c:v', 'copy', dest)


def write_chapters(path, name, markers, total):
    meta = [';FFMETADATA1', 'title=Tejas Mk1 | First Light | '+name, 'artist=Tejas Astra',
            'comment=Original Blender animation and score. Synthetic displays and composite sound.']
    for (start, title), stop in zip(markers, [s for s, _ in markers[1:]]+[total]):
        meta.extend(['[CHAPTER]', 'TIMEBASE=1/24', f'START={start}', f'END={stop}', 'title='+title])
    path.write_text('\n'.join(meta)+'\n', encoding='utf-8')


def join(parts, audio, dest, name, marks):
    sequence = dest.with_suffix('.ffconcat')
    lines = ['ffconcat version 1.0']
    for p, count in parts:
        assert p.parent == dest.parent
        lines.extend([f"file '{p.name}'", f'duration {count/FPS:.9f}'])
    sequence.write_text('\n'.join(lines)+'\n', encoding='utf-8')
    tags = dest.with_suffix('.ffmeta')
    total = sum(n for _, n in parts)
    write_chapters(tags, name, marks, total)
    ff('-f', 'concat', '-i', sequence, '-i', audio, '-f', 'ffmetadata', '-i', tags,
       '-map', '0:v:0', '-map', '1:a:0', '-map_chapters', '2', '-map_metadata', '2',
       '-c', 'copy', '-movflags', '+faststart+write_colr', dest)
    probe = json.loads(subprocess.check_output(
        ['ffprobe', '-v', 'error', '-show_chapters', '-show_streams', '-of', 'json', dest]))
    v, = [s for s in probe['streams'] if s['codec_type'] == 'video']
    a, = [s for s in probe['streams'] if s['codec_type'] == 'audio']
    assert (v['width'], v['height'], int(v['nb_frames'])) == (1920, 804, total)
    assert v['avg_frame_rate'] == '24/1' and v['color_space'] == 'bt709'
    assert a['channels'] == 2 and a['sample_rate'] == '48000'
    for stream in (v, a):
        assert abs(float(stream['duration'])-total/FPS) < .002
        assert abs(float(stream['start_time'])) < .001
    assert [(round(float(m['start_time'])*FPS), m['tags']['title']) for m in probe['chapters']] == marks
    ff('-i', dest, '-map', '0:v', '-map', '0:a', '-f', 'null', '-')


def insert(dest, source):
    from finish import grade
    from cut import AIRCRAFT
    import numpy as np
    # Use the approach grade and continue its dither sequence across the join.
    color = ('scale=iw:ih:flags=accurate_rnd+full_chroma_int:in_range=pc:out_range=tv:'
             'out_color_matrix=bt709,format=yuv420p,setsar=1,'
             'setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709')
    cmd = ['ffmpeg', '-v', 'error', '-nostdin', '-n', '-f', 'rawvideo', '-pixel_format', 'rgb24',
           '-video_size', '1920x804', '-framerate', str(FPS), '-i', '-', '-vf', color, '-c:v', 'libx264',
           '-threads', '4', '-preset', 'slow', '-profile:v', 'high', '-level:v', '4.1', '-crf', '14.5',
           '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
           '-x264-params', 'aq-mode=3:aq-strength=0.85:deblock=-1,-1:colorprim=bt709:transfer=bt709:colormatrix=bt709',
           '-g', '48', '-keyint_min', '1', '-maxrate', '33000k', '-bufsize', '48000k', dest]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for i in range(INSERT):
            p = source/f'{i:04d}.png'
            meta = json.loads(p.with_suffix('.json').read_text())
            assert meta['shot'] == 'return' and meta['source'] == AIRCRAFT and meta['index'] == i
            assert (meta['device'], meta['blur'], meta['samples']) == ('CPU', True, 16)
            assert abs(meta['frame'] - (449+18*i/59)) < .00001
            data = p.read_bytes()
            assert data[24:26] == b'\x10\x02' and hashlib.sha256(data).hexdigest() == meta['sha256']
            pixels = subprocess.check_output(['ffmpeg', '-v', 'error', '-nostdin', '-threads', '1',
                                              '-i', p, '-threads', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-'])
            rgb = np.frombuffer(pixels, '<u2').reshape(804, 1920, 3).astype('f')/65535.
            proc.stdin.write(grade(rgb, 1080+i).tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError('Tail shot encoding failed')


def pack(folder):
    left, mid, right = [folder/n for n in ('pair.mp4', 'tail.mp4', 'gear.mp4')]
    picture(PUBLISHED, 1440, 180, left)
    insert(mid, BASE/'formation-returnhd')
    picture(PUBLISHED, SPLICE, 120, right)
    ff('-i', BASE/'return.wav', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', folder/AUDIO)
    ff('-ss', '60', '-t', '15', '-i', BASE/'return.wav', '-af', 'afade=t=in:d=0.12,afade=t=out:st=14.65:d=0.35',
       '-c:a', 'aac', '-b:a', '256k', folder/'excerpt.m4a')
    join([(left, 180), (mid, 60), (right, 120)], folder/'excerpt.m4a', folder/MIDDLE,
         'Return sequence', [(0, 'Breakaway'), (180, 'LA-5097'), (240, 'Gear extension')])
    EXTRA.mkdir(exist_ok=True)
    for item in [MIDDLE, AUDIO]:
        (folder/item).replace(EXTRA/item)


def assemble(folder):
    record = json.loads((FILMS/'extended.json').read_text())
    assert hashlib.sha256(PUBLISHED.read_bytes()).hexdigest() == record['sha256']
    marks = [(round(ch['seconds']*FPS), ch['title']) for ch in record['chapters']]
    marks = sorted([(i+INSERT if i >= SPLICE else i, name) for i, name in marks]
                   + [(SPLICE, 'Return to LA-5097')])
    pieces = []
    for name, path, start, length in [
            ('climb.mp4', PUBLISHED, 0, 1440),
            ('return.mp4', EXTRA/MIDDLE, 0, 360),
            ('home.mp4', PUBLISHED, 1740, 420)]:
        picture(path, start, length, folder/name)
        pieces.append((folder/name, length))
    join(pieces, EXTRA/AUDIO, folder/DEST.name, 'Return', marks)
    (folder/DEST.name).replace(DEST)
    print('Checked', DEST, DEST.stat().st_size, 'bytes')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pack', action='store_true', help='Rebuild the 15-second review and AAC from sources')
    args = parser.parse_args()
    BASE.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=BASE, prefix='return-') as temp:
        if args.pack:
            pack(Path(temp))
        assemble(Path(temp))
