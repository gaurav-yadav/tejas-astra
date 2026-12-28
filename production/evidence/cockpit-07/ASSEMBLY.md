# Tejas Mk1 · The complete Phase 7 preview

[Selected cockpit](README.md) · [Pilot study](SPLIT.md) · [Build code](../../flight/visual/cockpit-07/assemble.py) · [Verification record](assembly.json) · [Windows start](../../../WINDOWS_START.md)

**One master and one optional preview.** [V80](../../../Tejas-Mk1.blend) is the source for the exterior, animation, Studio and the Windows baseline. The preview puts the [approved cockpit appearance](https://github.com/gaurav-yadav/tejas-astra/commit/6f1636a3dbb1178c903f386054362571816509d8) in the complete aircraft. It keeps the authored display artwork and presentation timeline. All work here used scripts on disposable copies. The master and approved material sources are unchanged.

[![Approved finish in the installed cockpit](installed/pilot.day.jpg)](installed/pilot.day.jpg)

The picture comes from the approved in-memory installation. The comparison below checks a saved and reopened installation against those source renders.

## Make the copy

Skip this step for the stock DCS test. Use it to inspect materials in Blender. From the root of a checkout of main with Python 3 and Blender already present, run on Mac

```sh
.venv/bin/python -B production/flight/visual/cockpit-07/assemble.py
.venv/bin/python -B production/flight/visual/cockpit-07/assemble.py --verify
```

Use `python3` when the original Mac environment is absent. The wrapper uses the standard library. On Windows use the installed Blender executable. The following example assumes it is on PATH.

```powershell
$blender = (Get-Command blender.exe -CommandType Application -ErrorAction Stop).Source
py -3 -B .\production\flight\visual\cockpit-07\assemble.py --blender $blender
if ($LASTEXITCODE -ne 0) { throw "Read the assembly error" }
py -3 -B .\production\flight\visual\cockpit-07\assemble.py --verify --blender $blender
if ($LASTEXITCODE -ne 0) { throw "Check the saved study before use" }
```

If Blender is outside PATH, replace the first line with `$blender = '…'` using its actual absolute executable path. No change to PATH is necessary. This invocation was tested on macOS with Blender 5.1.1. Other hosts and versions can differ in shader evaluation or pose rounding. Keep any failed comparison open and compare versions before drawing conclusions.

Open **`build/Tejas-Mk1-Phase7/Tejas-Mk1-Phase7.blend`** after success. The adjacent `verified.json` describes this local save. The output is ignored by Git to avoid a second 90 MB source file. The default command verifies an existing build. It refuses to replace an edited or incomplete directory. Preserve that directory somewhere else inside the project before rebuilding. Use a fresh copy for edits.

For the material finish, inspect a rendered view. The [Studio walkthrough](../../flight/studio/TOUR.md) uses its own disposable V80 session and synthetic signals. Opening a Blender study alone starts no browser, live instruments or simulator.

## Reopen evidence

The [worker](../../flight/visual/cockpit-07/whole.py) verifies the exact master and selected appearance sources, copies V80 into local scratch, applies the approved materials and saves a separate compressed copy. Automatic file scripts are disabled. The worker reopens that copy and checks it against the original and the in-memory application before the wrapper publishes the two local files.

| Scope | Observation on the Mac |
| --- | --- |
| Complete source | 775 objects, 515 meshes, 32 actions, 108 packed images. No linked library. The recorded geometry and UV data, hierarchy, keys, selected poses, illumination and image payloads match. |
| Pilot set | 219 objects, including camera, root and canopy controller. All 16 pose samples, layout, 182 material entries, graph sizes and 32 image hashes match the [approved pilot record](Pilot07.json). |
| Change boundary | 113 objects gained different slot assignments, 104 material graphs changed or were added, and 146 pilot objects use those graphs. Counts describe different sets. |
| Outside the pilot set | 363 materials and one shared group matched the [shader check](../../flight/visual/cockpit-07/appearance_guard.py). A changed fin input and a changed shared group value both failed in deliberate negative tests. |
| Repeat build | A fresh build from the smaller checkout and a separate verification reproduced all saved fields except byte count and file hash. Use each local file's own record. |

The [record](assembly.json) includes the checksums of the actual Mac saves. The shader check covers linked nodes, selected operations, ramps, unlinked socket values and common material properties. It cannot establish equality of every possible Blender property.

## What survived the save

The [timeline check](../../flight/visual/cockpit-07/motion/README.md#authored-timeline) compared V80 and the reopened copy at **each of the 673 integer frames** at 24 fps. The [record](timeline.json) lists all 32 actions, their 35 owners and the 27 timeline markers. Some actions have more than one owner.

- At every frame the active camera matched. For 775 objects, world matrices packed as 32-bit floats and three visibility flags matched. That covers 521,575 object samples.
- The 143 bound properties across objects, camera data and material node trees matched numerically at every frame, with no tolerance. This includes values evaluated through the active action slots.
- The two frame digests differ. The Z component of `CTRL_TJ_FrontCarrier.delta_location` changed only the sign of zero at frames 1–193. This affected the number representation without changing its value or the sampled world matrices.

A second run reproduced the record. Five in-memory faults were detected in separate trials, covering the clip rate, active camera, world matrices, visibility and one airbrake channel. No fault was written to a Blender file.

These checks cover authored integer poses. Subframes, deformed surface clearances, playback in DCS and the [viewer argument assignments](../../flight/windows/MOTION.md#windows-evidence) remain unverified.

## Six aircraft views

Check the [stance, tyre levels and visible extents](landmarks/README.md) when comparing poses.

[Open the aircraft comparison](aircraft/index.html#sill/source/split/detail) from the local checkout. Use **V80** to see where the selected cockpit changes the aircraft. **Before save** applies that finish in memory on an isolated V80 copy. **Reopened** reads the assembled file from disk in a separate Blender process. The slider compares either control with the reopened file. A detail crop uses the same pixels. All counts cover the full image.

| View | Frame | What to check |
| --- | ---: | --- |
| [Parked](aircraft/frames/parked.saved.webp) | 1 | Closed canopy from port, nose, shoulder and stance |
| [Canopy](aircraft/frames/raised.saved.webp) | 73 | Open canopy, starboard windscreen and seat |
| [Cockpit](aircraft/frames/sill.saved.webp) | 73 | Look across the open port sill at the key faces, surrounds and centre stack |
| [Gear](aircraft/frames/doors.saved.webp) | 289 | Underside during travel. The tank pair is visible only in this comparison. |
| [Flight](aircraft/frames/clean.saved.webp) | 337 | Upper quarter with the gear stowed |
| [Airbrakes](aircraft/frames/brakes.saved.webp) | 601 | Port rear, near panel and recess. The fin obscures the far brake. [Each side has its own close view](landmarks/README.md#matched-camera-views). |

The [18 lossless frames](aircraft/frames/data.js) share the camera, pose and lighting within each row. All used Cycles on CPU, 64 samples, seed 45 and 1920 × 1080. The largest intended difference against V80 appears in the sill view. In the underside view the cockpit is hidden and no channel changed by more than one level.

Between **Before save** and **Reopened**, 716 of 12,441,600 pixels changed by one 8-bit level at most. Independent visual inspection found no unintended change in these six views. These are studio renders with floor and light cards. They do not establish flight behaviour, continuity between frames, or the condition of obscured or opposite surfaces. The [two-sided distance study](../mac-distance-07/README.md) explains why all controls remain visible. That gallery is [optional on Windows](../../flight/WINDOWS.md#fresh-checkout).

## Matched renders

| Reference | Saved copy compared against original PNGs | Result |
| --- | --- | --- |
| [Daytime controls and night panel](controls/captures.json) | 9 CPU views at 1,896 pixels wide and up to 60 samples | All 25,207,320 pixels exact |
| [Daylight close views](firstLight/captures.json) | 3 CPU views at 3,024 pixels wide and up to 80 samples | All 30,814,560 pixels exact |
| [Installed cockpit](installed/captures.json) | 7 Metal views at 1,944 pixels wide and up to 64 samples | 2,088 of 25,203,960 pixels differ. Largest absolute change is one level per 8-bit channel. |

Across these 19 renders the check compared 81,225,840 pixels. Repeating the same saved build also produced changes of at most one level. In the Metal display repeat, 350 pixels changed. In the separate CPU aircraft repeats, 75 pixels changed in the parked view and 36 along the open sill. These repeats give context for the small differences above. They do not identify a cause.

The [comparison](../../flight/visual/cockpit-07/assembly_proof.py) checks the source PNG digest, Blender version, engine, device, size, seed, sample count, camera and lighting recipe against the published records. It returns 1 on any pixel change to prompt inspection. JPEGs in this gallery are for viewing. The original PNGs stay on the authoring Mac. Independent review of the daylight pilot, keypad and night panel found no visible difference. This is a check against the approved artwork. Real aircraft equivalence, live instruments, export, frame rate and simulator behaviour remain unverified.

## Six screens in the complete aircraft

The [installed check](../../flight/visual/cockpit-07/README.md#check-studio-with-the-complete-aircraft) opened a temporary V80 copy twice. It tested the source finish, then applied the approved finish in memory before attaching Studio. Both runs used the exterior and keycap code that the [pilot-only test](SPLIT.md) omits. This leaves the interactive Studio launcher on V80.

Each of three synthetic patterns covered 311,296 pixels across the six screen buffers and HUD. Each channel matched the expected [mapped output](../../flight/visual/cockpit-07/tile_checks.py) within 0.000002 on a 0–1 scale. The six screens use opaque alpha. The HUD retains its transparency. The same six grip parts moved and returned. The five indicator windows responded individually. The active and render UV coordinates on each pane agreed.

With the grip neutral, the [placement record](installed-check.json) gives the centre of each screen as a fraction of a nominal 16:9 frame measured from the top left. For each pane the test sampled nine positions at 15%, 50% and 85% of its width and height. Each in-frame ray hit the expected pane first.

| Studio camera | Sample points inside the frame, per finish | Interpretation |
| --- | ---: | --- |
| Pilot | 54 of 54 | All six grids fit. |
| Panel | 54 of 54 | Use this to review all displays together. |
| Upper panel | 48 of 54 | The centre display retains only its top row of samples. |
| HUD | 0 of 54 | The six instrument grids fall outside the forward crop. |

The two runs agreed on the sampled positions and counts. These geometric checks cannot establish readability, glass blending, the live HUD overlay or a DCS eye position. They sample screen interiors. Edges and moving-grip obstruction need separate inspection.
