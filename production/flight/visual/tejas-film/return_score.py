"""One extra bar over the tail number, between the break and the approach."""
import numpy as np

from audio import (HZ, automation, clock, colour, db, decode, noise, room, save)
from inputs import check
from interlude import PAD
from mix import glue, loudness, protect
from score import BAR, BEAT, voices

IN = 67.5
OUT = IN + BAR


def samples(seconds):
    return round(HZ * seconds)


def score():
    # Leave the horn line behind. The fifth rings through the cut, and
    # the piano returns with the start of the gear movement.
    rng = np.random.default_rng(5097)
    length = samples(BAR + 2*PAD)
    bow, low, hits = (np.zeros((length, 2), 'f') for _ in range(3))
    play, bass, strike, sweep = voices(rng, bow, low, hits)
    bass(PAD - .115, 'D2', 3.04, -23.4)
    strike(PAD, 'D2', -17.5)
    for part, key, level, side in [
            ('db', 'D2', -30.1, .08), ('cello', 'A2', -29.3, .14),
            ('viola', 'D3', -31.2, -.11), ('viola', 'F3', -33.4, .27),
            ('vln', 'A3', -32., -.35), ('vln', 'E4', -34.8, .22)]:
        play(part, PAD - .165, key, 2.85, level, .32, .72, side, .023)
    for beat, key, level in [(0., 'A3', -31.5), (1.5, 'E4', -33.8), (3., 'D4', -35.)]:
        play('harp', PAD+BEAT*beat, key, 2.3, level, .008, .76, .24, .009)
    for beat, note in [(0., 'D2'), (1.5, 'A2'), (3., 'D3')]:
        play('csp2', PAD+BEAT*beat, note, .52, -29.9, .003, .14, -.15, .013)
    sweep(PAD+BAR, 1.38, -35.)
    halo = room(bow+hits*.22, rng, 2.58, .024, 165., 6453.)
    return colour(bow+.29*halo+low+.92*hits, 27., 14774.)


def whoosh():
    # The nearby tail crosses to screen right. Leave acoustic space for
    # the mechanical cue in the original gear shot.
    rng = np.random.default_rng(467)
    duration = BAR + 2*PAD
    t = clock(duration) - PAD
    raw = colour(decode('sound/343746.mp3', 24.71+20., duration), 57., 7850.)
    pan = automation(t, [(-1., .25), (.24, .31), (1.27, .46), (2.5, .32)])
    gain = automation(t, [(-1., .61), (-.1, .83), (.12, 1.17), (.73, 1.06),
                           (1.44, .79), (2.11, .53), (2.5, .44)])
    raw *= np.sqrt(np.stack([1.-pan, 1.+pan], axis=1))
    fx = raw * db(-5.5) * gain[:, None]
    wind = automation(t, [(-1., .35), (-.28, .72), (.09, 1.19), (.78, .81), (1.94, .57), (2.5, .61)])
    for lo, hi, level in [(62., 1054., -31.6), (537., 7169., -37.6)]:
        air = noise(rng, len(t), lo, hi, -.41)
        side = noise(rng, len(t), lo, hi, -.39)
        fx += np.stack([.84*air+.31*side, air-.31*side], axis=1) * (db(level)*wind)[:, None]
    return colour(fx, 33., 15900.)


def build():
    check('audio')
    old = decode('extended.wav')
    original = decode('master.wav')
    music, effects = score(), whoosh()
    t = clock(len(music)/HZ)-PAD
    # Continue the actual recorded decay from the two flying aircraft.
    carry = decode('formation-score.wav', 20.)*db(-.34) + decode('formation-effects.wav', 20.)*db(.72)
    lift = automation(t, [(-.6, 0.), (-.14, .79), (.03, 1.)])
    tail = automation(t, [(-.48, 1.), (-.18, .95), (.16, .31), (.7, 0.)])
    together = (music + effects)*lift[:, None]
    together[:len(carry)] += carry * tail[:len(carry), None]
    bar = protect(glue(together)*db(1.6))
    # Source and rebuilt tails are correlated at the first join.
    # Crossfade before the existing piano attack at the second join.
    left, right = samples(IN), samples(OUT)
    pad = samples(PAD)
    result = np.zeros((len(old)+samples(BAR), 2), 'f')
    mark = left-samples(.78)
    result[:mark] = old[:mark]
    result[mark:right] = bar[pad+mark-left:pad+right-left]
    n = samples(.31)
    curve = np.linspace(0., np.pi/2, n, endpoint=False, dtype='f')[:, None]
    result[mark:mark+n] = old[mark:mark+n]*np.cos(curve)**2 + result[mark:mark+n]*np.sin(curve)**2
    n = samples(.412)
    curve = np.linspace(0., np.pi/2, n, endpoint=False, dtype='f')[:, None]
    pickup = samples(47.5)
    result[right-n:right] = (result[right-n:right]*np.cos(curve)
                             + original[pickup-n:pickup]*np.sin(curve))
    result[right:] = old[left:]
    assert np.array_equal(result[:mark], old[:mark])
    assert np.array_equal(result[right:], original[pickup:])
    assert len(result) == samples(92.5) and np.isfinite(result).all()
    levels = loudness(result)
    print('Loudness of tail shot, preceding and following bars')
    for i in (-1, 0, 1):
        print(i, loudness(result[left+i*samples(BAR):right+i*samples(BAR)]))
    print('Full mix', levels)
    assert -17.1 < levels[0] < -15.1 and levels[2] < -1.
    save('return.wav', result)


if __name__ == '__main__':
    build()
