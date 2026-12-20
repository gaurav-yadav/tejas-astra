"""Local, 10-bit ProRes 422 HQ master of the extended film, with 24-bit PCM."""
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from audio import BASE, HZ, decode
from cut import AIRCRAFT, EXTENDED, EXTRA, FPS, HEIGHT, N, WIDTH, source_frame
from encode import LONG_MOVIE, chapter_times, chapters, inspect
from finish import grade

LENGTH = N + EXTRA
MOV = BASE / (Path(LONG_MOVIE).stem + '-ProRes.mov')
SOUND = BASE / 'extended.wav'


def assemble(folder):
    """Link the checked 16-bit negatives in edit order, without copying the data."""
    for shot in EXTENDED:
        for i in range(shot.start, shot.stop):
            name, j = source_frame(i)
            added = name == 'formationpositive'
            src = BASE / ('formationhd' if added else 'negative') / f'{j:04d}.png'
            info = json.loads(src.with_suffix('.json').read_text())
            assert (info['source'], info['shot'], info['index']) == (AIRCRAFT, shot.name, j)
            assert (info['width'], info['height']) == (WIDTH, HEIGHT)
            assert info['blur' if added else 'motion_blur']
            if added:
                assert info['device'] == 'CPU'
            data = src.read_bytes()
            assert data[24:26] == b'\x10\x02' and sha256(data).hexdigest() == info['sha256']
            os.link(src, folder / f'{i:04d}.png')


def develop(data, index):
    name, j = source_frame(index)
    im = np.frombuffer(data, '<u2').reshape(HEIGHT, WIDTH, 3).astype('f') / 65535.
    return grade(im, j, insert=(name == 'formationpositive'), rgb48=True)


def render(folder, dest):
    # Feed the same grade, lettering and fade directly into a 10-bit conversion.
    raw = ['-f', 'rawvideo', '-pix_fmt', 'rgb48le']
    read = ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-threads', '2',
            '-framerate', str(FPS), '-i', str(folder / '%04d.png'), '-threads', '1', *raw, '-']
    color = ('scale=iw:ih:flags=accurate_rnd+full_chroma_int:in_range=pc:out_range=tv:'
             'out_color_matrix=bt709,format=yuv422p10le,setsar=1,'
             'setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709')
    write = ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-n', *raw,
             '-video_size', f'{WIDTH}x{HEIGHT}', '-framerate', str(FPS), '-i', '-',
             '-i', str(SOUND), '-f', 'ffmetadata', '-i', str(chapters(LENGTH)),
             '-map', '0:v:0', '-map', '1:a:0', '-map_metadata', '2', '-map_chapters', '2',
             '-filter_threads', '2', '-vf', color, '-c:v', 'prores_ks', '-profile:v', '3',
             '-threads:v', '5', '-color_primaries', 'bt709', '-color_trc', 'bt709',
             '-colorspace', 'bt709', '-color_range', 'tv', '-c:a', 'pcm_s24le',
             '-ar', str(HZ), '-ac', '2', '-movflags', '+write_colr', str(dest)]
    size = WIDTH * HEIGHT * 6
    pending = deque()
    with subprocess.Popen(read, stdout=subprocess.PIPE) as src, \
            subprocess.Popen(write, stdin=subprocess.PIPE) as dst, \
            ThreadPoolExecutor(max_workers=3) as pool:
        try:
            for i in range(LENGTH):
                data = src.stdout.read(size)
                if len(data) != size:
                    raise RuntimeError(f'Incomplete negative at frame {i}')
                pending.append(pool.submit(develop, data, i))
                if len(pending) == 4:
                    dst.stdin.write(pending.popleft().result())
                if i % 120 == 0:
                    print('Developing', i, 'of', LENGTH, flush=True)
            for job in pending:
                dst.stdin.write(job.result())
            dst.stdin.close()
            assert src.stdout.read(1) == b''
            if src.wait() or dst.wait():
                raise RuntimeError('Master encoding failed')
        finally:
            src.stdout.close()
            dst.stdin.close()


def verify(path):
    meta = inspect(path)
    v, = (t for t in meta['streams'] if t['codec_type'] == 'video')
    a, = (t for t in meta['streams'] if t['codec_type'] == 'audio')
    assert (v['codec_name'], v['codec_tag_string'], v['pix_fmt']) == ('prores', 'apch', 'yuv422p10le')
    assert (v['width'], v['height'], int(v['nb_read_frames'])) == (WIDTH, HEIGHT, LENGTH)
    assert v['avg_frame_rate'] == f'{FPS}/1'
    assert (v['color_space'], v['color_primaries'], v['color_transfer']) == ('bt709',)*3
    assert (a['codec_name'], int(a['sample_rate']), a['channels']) == ('pcm_s24le', HZ, 2)
    for track in [a, v]:
        assert abs(float(track['start_time'])) < .0001
        assert abs(float(track['duration']) - LENGTH/FPS) < .0001
    marks = chapter_times(LENGTH)
    assert len(meta['chapters']) == len(marks)
    for ch, (i, name) in zip(meta['chapters'], marks):
        assert abs(float(ch['start_time']) - i/FPS) < .001 and ch['tags']['title'] == name
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-i', str(path),
                    '-map', '0:v', '-map', '0:a', '-f', 'null', '-'], check=True)
    audio = decode(path)
    assert audio.shape == (LENGTH*HZ//FPS, 2)
    assert np.max(np.abs(audio - decode(SOUND))) <= 2**-23


if __name__ == '__main__':
    with TemporaryDirectory(prefix='master-', dir=BASE) as tmp:
        folder = Path(tmp)
        assemble(folder)
        partial = folder / MOV.name
        render(folder, partial)
        verify(partial)
        partial.replace(MOV)
    print('Checked', MOV, MOV.stat().st_size, 'bytes')
