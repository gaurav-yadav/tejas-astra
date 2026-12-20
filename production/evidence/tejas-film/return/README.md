# First Light · Return

[**Watch the 92.5-second cut**](https://raw.githubusercontent.com/gaurav-yadav/tejas-astra/codex/first-light-return/production/evidence/tejas-film/return/Tejas-Mk1-First-Light-Return-Web.mp4) · [15-second transition](https://raw.githubusercontent.com/gaurav-yadav/tejas-astra/codex/first-light-return/production/evidence/tejas-film/return/First-Light-Return-Sequence.mp4) · [Compare with the two published edits](../README.md) · [Original continuity review](../../../QA_REPORT.md#first-light-extended)

The earlier edit cut from two aircraft over the valley to the underside of one. The change in direction made the returning aircraft hard to identify. This version takes a moment to read **LA-5097** on the fin. The camera pulls back as the wing rises into view, arriving at the angle that starts the existing gear shot.

| In the excerpt | In the full film | Picture |
| --- | --- | --- |
| 00:00–00:07.50 | 01:00–01:07.50 | The second aircraft banks away above the valley. |
| 00:07.50–00:10 | 01:07.50–01:10 | LA-5097’s tail fills the view, then the camera drops under the wing. |
| 00:10–00:15 | 01:10–01:15 | The original door and gear movement continues. |

The 2.5-second insert uses 60 new frames at 24 fps, rendered from H01 in an offline Blender process with Cycles on the CPU. The [camera path](../../../flight/visual/tejas-film/return_camera.py) uses the approach lighting, framing and lens at the join. Its movement and distances are artistic. Both aircraft identities are fictional.

An extra bar of strings, harp and jet noise lets the full breakaway play before the return. The [music cue](../../../flight/visual/tejas-film/return_score.py) uses the [original score and sound sources](../../../flight/visual/tejas-film/README.md#sound). The gear, tyre, airbrake and closing cues keep their timing relative to the picture.

## What changed at the cut

[![Twelve film frames showing the break, LA-5097 and the matching gear shot](frames.jpg)](frames.jpg)

A second reviewer preferred the additional shot. The serial is legible at frame 1620. The gear is still stowed across frames 1679–1680, with the aircraft, wing and background closely aligned. The change in scale from the wide shot to the tail remains abrupt. At frame 1619 the two jets are too small to identify by number. The reviewer inspected sampled frames.

The [frame and sound record](return.json) covers the assembly. All 2,160 decoded pictures from the 90-second version matched frame by frame. All 360 pictures in the excerpt match the same passage of the long cut. The 60 intervening pictures were rendered at 16 samples. The source aircraft retains the same LA-5097 serial. Its Blender file is unchanged.

## Make the higher bitrate copy

The [web MP4](Tejas-Mk1-First-Light-Return-Web.mp4) plays on its own. It uses the same 1920 × 804 frame, 24 fps, eleven chapters and full stereo mix with a smaller video stream. It was encoded in two passes from a local 10-bit ProRes 422 HQ master.

This branch also stores the [transition with sound](First-Light-Return-Sequence.mp4) and the [full stereo mix](First-Light-Return.m4a). To make a single MP4, run the [join script](../../../flight/visual/tejas-film/return_edit.py) from the project root with Python 3, FFmpeg and FFprobe available. It copies the H.264 video from the existing 90-second film and the excerpt. It uses the complete mix for the audio, so the excerpt’s short fades stay out of the feature.

```sh
python3 -B production/flight/visual/tejas-film/return_edit.py
```

On Windows use `py -3 -B production/flight/visual/tejas-film/return_edit.py`. The result is `.research/tejas-film/Tejas-Mk1-First-Light-Return.mp4`, with 22 shots and 11 chapters. This step uses the files in the checkout. It needs no Blender session or external media.

## Rebuild the shot from H01

The commands below are for a fresh render only. They assume the [original production setup, HDRIs and audio stems](../../../flight/visual/tejas-film/README.md#extended-cut). The `--pack` step replaces the excerpt and the full soundtrack on this branch before assembling the film.

```sh
K=production/flight/visual/tejas-film
P=.venv/bin/python
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --disable-autoexec --offline-mode "$PWD/Tejas-Mk1.blend" \
  --threads 9 --python-exit-code 2 -P "$K/return_camera.py" -- formation-returnhd 1920 16 return --cycles-device CPU
"$P" -B "$K/return_score.py"
"$P" -B "$K/return_edit.py" --pack
```
