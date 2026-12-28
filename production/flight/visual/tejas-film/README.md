# First Light · camera and animation notes

[Extended](../../../evidence/tejas-film/Tejas-Mk1-First-Light-Extended.mp4) · [Original](../../../evidence/tejas-film/Tejas-Mk1-First-Light.mp4) · [Playback notes](../../../evidence/tejas-film/README.md) · [Shot and file record](../../../evidence/tejas-film/print.json)

The original 70-second film follows the fictional **LA-5097** from the illuminated keypad to the runway, into a bank over the hills and home again. The first 360 of 1,680 frames stay inside the cockpit. The [cut list](cut.py) is in zero-based film frames at 24 fps. The two pose columns there refer to the original 1–673 timeline of the [packed H01 aircraft](https://github.com/gaurav-yadav/tejas-astra/blob/b2aadf53ec62604c36fd749a8816184ac1500183/Tejas-Mk1.blend).

| Movie time | Camera and movement |
| --- | --- |
| 0–6.25 s | A focus pull across the keys, then an amber lamp check |
| 6.25–15 s | Display study, pull back past the controls and look up at the runway |
| 15–25 s | Watch the canopy close, the lights change, the paired nose wheels steer and the exhaust brighten |
| 25–35 s | Rotate in profile, then follow the nose gear forward and the mains aft as they stow |
| 35–47.5 s | Tracking pass, trailing edges and rudder, then the delta in a bank |
| 47.5–58.75 s | Reverse angle on gear extension, approach, tyre contact and strut compression |
| 58.75–70 s | Dorsal airbrakes open, then close on rollout. The parked canopy opens again |

## What is in the film

- [render.py](render.py) checks the packed file and retimes its existing animation curves in a background Blender process. The changing attitude display is a **test pattern**. The display, brake and last canopy shots use independent time ranges so the movements read at screen speed. See [the original motion guide](../../MAC_MOTION.md) for the source animation.
- [lenses.py](lenses.py) and [flight.py](flight.py) control the camera, focus, shutter travel and an extra parent for the whole aircraft. The taxi insert keeps the original wheel animation. The travel shots add spin to match the moving ground. Copies of wheel parts have their local origins at the axles so the blur follows the rim. Original material coordinates stay fixed to the surface.
- [light.py](light.py) directs the six editable H01 lighting groups. [airfield.py](airfield.py) builds the apron and a warm light cue on the existing exhaust face. A tapered refracting surface behind the nozzle gives the background a slight shimmer in the run-up and takeoff shots. [heights.py](heights.py) builds a fictional valley, water and layered cloud cover. Sun direction and distances are composed for each shot. The clean aircraft carries no tanks or pilot.
- These are illustrative poses and time cuts. Neither the imagined route nor the test graphics, exhaust cue or animation timing describe aircraft operation. This is a Blender presentation, with DCS integration still open. No generated scene is saved to the aircraft.

A [rear-quarter takeoff photograph](https://static.wixstatic.com/media/25716f_d01130a6d5db44b6baff3d7dea9e54e5~mv2.jpg/v1/fill/w_980%2Ch_615%2Cal_c%2Cq_85%2Cusm_0.66_1.00_0.01%2Cenc_auto/25716f_d01130a6d5db44b6baff3d7dea9e54e5~mv2.jpg) from the [Aeronautical Society of India, Bengaluru](https://www.aesibangalore.com/) helped set the contrast between the warmer centre, dark rim and rippled background. The exposure, airframe identification and lighting differ from our invented dawn scene. No pixels from that photograph enter the film.

## Rebuild the picture

Run from the project root with Blender 5.1.1, Python with NumPy and Pillow, and FFmpeg available. Output goes under the ignored `.research/tejas-film/` directory. The optional `--fetch` flag requests public media from the [map manifest](maps.json). Omit it to check local files offline. Only a matching hash is accepted.

```sh
K=production/flight/visual/tejas-film
P=.venv/bin/python
B=/Applications/Blender.app/Contents/MacOS/Blender
mkdir -p .research/tejas-film/tmp
export TMPDIR="$PWD/.research/tejas-film/tmp"
"$P" -B "$K/inputs.py" maps --fetch

"$B" -b --factory-startup --disable-autoexec --offline-mode "$PWD/Tejas-Mk1.blend" \
  --threads 9 --python-exit-code 2 -P "$K/render.py" -- negative 1920 40 all --cycles-device METAL
```

For a CPU draft, replace the arguments after `--` with `test-print 640 4 all@3 --draft --cycles-device CPU`. This samples each shot three times without shutter blur. Select a name like `fold`, inclusive range like `720-839` or single frame in place of `all`. The renderer skips completed PNG and JSON pairs. Use `--again` for changed shots or a fresh destination for changed settings.

The four maps come from Poly Haven under [CC0](https://polyhaven.com/en/license). [Grasslands Sunset](https://polyhaven.com/a/grasslands_sunset) by Dimitrios Savva and Jarod Guest lights the runway. [Wasteland Clouds](https://polyhaven.com/a/wasteland_clouds) by Sergej Majboroda lights the airborne shots. The apron uses the colour and roughness of [Asphalt 02](https://polyhaven.com/a/asphalt_02) by Rob Tuytel.

## Colour and titles

[finish.py](finish.py) checks the frame index, source, PNG depth and hash against the per-frame receipt. It reads the display-referred 16-bit RGB values, grades the cockpit and outside separately, diffuses the highlights, draws the end lettering from outlines and dithers the result to 8-bit RGB. The opening fades up over 13 frame intervals. The last 25 intervals fade to black. Add `--out clean --untitled` for a separate print without lettering. A new destination or `--again` prevents reuse after a grade change.

```sh
"$P" -B "$K/finish.py" all
```

## Sound

[The score](score.py) runs for 28 bars in 4/4 at 96 bpm. A piano and harp phrase gives way to bowed strings, short bow strokes and horn. The music falls back as the jet passes the listener. The first phrase returns in D major over the title. The original arrangement uses individual CC0 instrument notes from [Versilian Studios Chamber Orchestra 2 Community Edition](https://versilian-studios.com/vsco-community/), pinned to [the source library revision](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e).

[The effects track](foley.py) combines original synthetic clicks, lamp cues, air, wheel and mechanical sounds with excerpts of three CC0 sounds from Freesound. The jet sound is a composite. None of the recordings is identified as this aircraft.

| Source | Use |
| --- | --- |
| [Air show flyby, xyzr_kx](https://freesound.org/people/xyzr_kx/sounds/40625/) | Pan across the frame in the closest pass |
| [Two Royal Dutch Air Force F-16s, Rudmer_Rotteveel](https://freesound.org/people/Rudmer_Rotteveel/sounds/343746/) | Run-up, distant roar and approach under the score |
| [Jet engine startup, SamsterBirdies](https://freesound.org/people/SamsterBirdies/sounds/491407/) | Synthesised whine in the cockpit and on the apron |

[The audio manifest](audio.json) identifies the 46 individual orchestral recordings and three effect files used for this mix. It includes the exact Freesound preview encodings. The public inputs are stored locally outside version control. The mix targets −16.2 LUFS integrated with headroom for AAC. The two individual stems and the master are 48 kHz stereo float WAV files under `.research/tejas-film/`.

```sh
"$P" -B "$K/inputs.py" audio --fetch
"$P" -B "$K/mix.py"
```

## Encode and inspect

[encode.py](encode.py) creates `.research/tejas-film/Tejas-Mk1-First-Light.mp4`. The movie has nine named chapters, BT.709 video and stereo AAC. It checks the duration, frame count, metadata, chapter starts and decoded audio levels. It also runs a complete FFmpeg decode with errors treated as failures. Add `--frames 360` for just the opening with a short audio fade. Use `--verify path/to/movie.mp4` to check a finished file without encoding it.

```sh
"$P" -B "$K/encode.py"
```

Watch the full movie at normal speed, then step through the key lighting cues, the end of the cockpit shot, the gear doors, both mains at touchdown, both airbrakes and the fade. Technical checks alone cannot judge continuity.

## Extended cut

[Watch the extended edit](../../../evidence/tejas-film/Tejas-Mk1-First-Light-Extended.mp4) · [Production settings and timings](../../../evidence/tejas-film/extended.json)

The extended timeline contains the 18 original shots in the same order. Three new air-to-air shots add eight musical bars before the gear comes down. [The edit](cut.py) maps every frame of the longer version to the corresponding full-size print. [The encoder](encode.py) reads those PNGs directly and makes a separate MP4.

| Time in the 90-second edit | Shot | What changes |
| --- | --- | --- |
| 00:47.50–00:52.50 | Glint | The camera tracks the shoulder of LA-5097 as sunlight moves across the canopy. |
| 00:52.50–01:00 | In company | Pull back to see a second aircraft. The view rises to reveal the river below the cloud layer. |
| 01:00–01:07.50 | Break | Look forward from behind the two aircraft as the farther one banks away. |
| 01:07.50–01:30 | Return | The original extension, landing, rollout and title move 20 seconds later. |

[Formation photography](formation.py) runs on CPU in an offline Blender process. The second aircraft shares H01 geometry and uses the [project's LA-5086 fin and cover numerals](../../../art/Tejas-Mk1/Liveries/Slate-5086/) over the [common markings](../../../art/Tejas-Mk1/Textures/IAF/). It keeps the original grey paint. Both registrations are fictional. The render copy preserves the parent transforms and redirects the second set of brake constraints and the cockpit cut to its own objects. No second aircraft is stored in the master.

The two paths, camera and sky are composed for individual shots. The extended shots use the same sunset HDRI seen on the apron, with a graduated horizon above the 3D valley. The shot changes compress time and adjust the light. These images do not establish exact formation distances, flight behaviour or a real route.

[The added music](interlude.py) uses the same instruments as the short film. A quieter piano phrase passes to the two sides of the orchestra, with a second jet layer moving across the stereo field as the camera moves behind the aircraft. The new mix blends into the original PCM track just before both musical downbeats. The touchdown, brake sounds and last chord stay locked to their original pictures.

After producing the original frames and mix, run these additional commands from the project root. The optional shot selectors are `glint`, `company` and `break`. A draft like `formationdraft 768 4 all@3 --proof --cycles-device CPU` samples three frames per shot. Keep drafts separate from the full-resolution negative.

```sh
"$B" -b --factory-startup --disable-autoexec --offline-mode "$PWD/Tejas-Mk1.blend" \
  --threads 9 --python-exit-code 2 -P "$K/formation.py" -- formationhd 1920 16 glint --cycles-device CPU
"$B" -b --factory-startup --disable-autoexec --offline-mode "$PWD/Tejas-Mk1.blend" \
  --threads 9 --python-exit-code 2 -P "$K/formation.py" -- formationhd 1920 16 company --cycles-device CPU
"$B" -b --factory-startup --disable-autoexec --offline-mode "$PWD/Tejas-Mk1.blend" \
  --threads 9 --python-exit-code 2 -P "$K/formation.py" -- formationhd 1920 18 break --cycles-device CPU
"$P" -B "$K/finish.py" --formation all
"$P" -B "$K/interlude.py"
"$P" -B "$K/encode.py" --extended
```

The long edit writes `Tejas-Mk1-First-Light-Extended.mp4` alongside the original inside `.research/tejas-film/`. It uses temporary hard links to sequence the prints on the same filesystem. Use `--extended --verify path/to/movie.mp4` to verify a long print.

## Local editing master

For a Mac editing copy of the long cut, run `"$P" -B "$K/master.py"` after making the extended mix. [The master encoder](master.py) checks the 16-bit Blender renders, applies the same colour grade and titles in floating point and sends 16-bit RGB to the software ProRes encoder. It takes the sound from the 48 kHz stereo mix. This step skips the web print’s 8-bit conversion and AAC compression.

The output is `.research/tejas-film/Tejas-Mk1-First-Light-Extended-ProRes.mov`, with 10-bit ProRes 422 HQ picture, 24-bit PCM and ten chapters. The encoder decodes the result and checks the picture count, chapter times and PCM samples before replacing the local file. The large MOV and the source frames remain local. Both MP4 editions travel with the project.
