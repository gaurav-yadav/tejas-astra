# H01-V1c · Visual source and reproduction

[V1c snapshot](https://github.com/gaurav-yadav/tejas-astra/blob/24dc24aaeca729922eccb7c67348fcf2b84ce00f/Tejas-Mk1.blend) · [Source digests](../../../evidence/mk1-exterior/BASE.md) · [Study brief](../../H01_VISUAL_UPDATE_PLAN.md) · [Reference notes](../../../../References/Mk1-fZs1dI_lHNo/README.md)

24 December 2026 · Blender 5.1.1 · Source archive. H01, V1, V1b and V1c are earlier steps toward the [current V80 aircraft](../../../evidence/mk1-exterior/log/V80.md). The original Mac has the three study saves, `QA.md`, `markings.html` and `review.html` under `production/evidence/h01-v1/`. Only the historical V1c snapshot and [original H01](https://github.com/gaurav-yadav/tejas-astra/blob/b2aadf53ec62604c36fd749a8816184ac1500183/Tejas-Mk1.blend) are needed to identify this step in Git.

## What moved

| Subject | Source | Review cue |
|---|---|---|
| Main covers, adjacent leaves, wells and lower web | `covers.py`, `links.py`, `belly.py`, `underside.py`, `cavities.py`, `settle.py` | Shorter front steps, numbers following curvature, four slots and divided inset. The narrower covers also changed how much well is visible. |
| Forward body and lighting | `fork.py`, `brace.py`, `lamps.py`, `forward.py`, `chin.py`, `trim.py`, `nose_paint.py`, `cheek_ink.py` | Separated lamp stacks and small cheek features. The upper brace uses paint to avoid introducing another raised piece. |
| Shoulder, canopy edge and skin | `sill.py`, `shoulder.py`, `marks.py`, `conform.py`, `wing.py`, `printing.py`, `tanks.py` | Fixed marks and moving rim occupy different parent spaces. Two added wing UV maps reuse the existing packed matte. |
| Brakes, cap and optional spread | `brakes.py`, `tail.py`, `fabric.py`, `slot_art.py`, `drape_art.py` | Paired returns and walls follow inherited motion. The open cap and spread are static alternatives. |

Parallel artists supplied isolated modules and research checks. The coordinator owned the adjoining cuts, visual decisions, all background Blender runs and final integration. Geometry, shader, UV and visibility edits were scripted in Python. Comparing photographs, choosing contours, framing the camera and judging shading were visual decisions. The reviewers inspected the saved-file captures independently. No live Blender session, exporter or game installation participates.

## View the alternatives

The file opens on frame 1 with the closed cap, no cloth and the optional tank collection excluded. Frame 73 shows the open canopy. Try frames 241, 277, 319, 337, 500 and 565 for gear, then 577, 589, 601, 641 and 657 for the rear plates.

In a disposable copy use the `10  |  Tank pair` layer collection for the paired look. At frame 601, the open end is a visibility swap between `SM_TJ_V1_ChuteClosed_L/R` and `SM_TJ_V1_ChuteOpen_L/R`. The three optional `SM_TJ_V1_Fabric` meshes show the single spread pose. The proof scripts change both viewport and render visibility together with `tail.set_open(True)` and `fabric.set_visible(True)`. Either omit the second call for the empty cup or reverse both with `False` to restore the closed state. No timeline switch or trajectory is authored. The saved proof shows the optional state (`../../../evidence/h01-v1/review.html#rollout/v1`) without changing the file.

## Check the existing saves

These checks and build commands require a disposable historical project copy with the original H01 at its root, the source scripts and the local research inputs. The tools check that root digest. They will reject V80. Do not replace the current root file to reproduce the archive.

```sh
.venv/bin/python -B production/check.py --gate 5
C="$PWD/production/flight/visual/h01-v1"
.venv/bin/python -B "$C/verify.py"
.venv/bin/python -B "$C/verify.py" --revised
.venv/bin/python -B "$C/verify.py" --finish
```

`verify.py` checks the source scripts, image bytes, packed dependencies, actions, visibility, parentage, expected object and material differences and selected motion checks. The decision about the art comes from the comparisons. The final comparison with V1b allows only the two fixed margin meshes, their UV changes and one targeted material change.

## Reproduction record

These commands describe a **fresh, empty evidence destination in an isolated project copy**. Keep the delivered evidence intact. The build and survey commands refuse to overwrite an existing result. They expect the selected H01 file, the H01 reopen record, this source folder and the original local reference folder in their normal relative locations. Use separate background processes for each operation. The hashes identify the reviewed files. A new save or render can differ at byte level.

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
E="$PWD/production/evidence/h01-v1"
C="$PWD/production/flight/visual/h01-v1"
mkdir -p "$E/source" "$E/tests" "$E/tmp"
export TMPDIR="$E/tmp" PYTHONDONTWRITEBYTECODE=1
test "$(shasum -a 256 Tejas-Mk1.blend | cut -d " " -f 1)" = "7b16ab70783ee5f54790ff20eb01d1c75f73c2b6cc6a066f69d8203a557de39d" || exit 1
cp -n Tejas-Mk1.blend "$E/source/Tejas-Mk1.blend"
S="$E/source/Tejas-Mk1.blend"
A="$E/Tejas-Mk1-H01-V1.blend"
D="$E/Tejas-Mk1-H01-V1b.blend"
F="$E/Tejas-Mk1-H01-V1c.blend"
tejas_background() {
    local model="$1" script="$2"
    shift 2
    "$B" -b --disable-autoexec "$model" --python-exit-code 1 -P "$C/$script.py" -- "$@"
}
tejas_survey() {
    tejas_background "$1" audit "$2" &&
    tejas_background "$1" motion_test clean full "$2" &&
    tejas_background "$1" motion_test pair full "$2" &&
    tejas_background "$1" interfaces "$2"
}
tejas_background "$S" audit h01
tejas_background "$S" motion_test clean full base
tejas_background "$S" motion_test pair full base
tejas_background "$S" build candidate covers links belly lamps chin forward brakes tail wing sill tanks trim fork brace shoulder marks printing fabric
tejas_survey "$A" v1
.venv/bin/python -B "$C/verify.py"
tejas_background "$A" revise v1b cavities slot_art drape_art nose_paint cheek_ink conform
tejas_survey "$D" v1b
.venv/bin/python -B "$C/verify.py" --revised
tejas_background "$D" settle v1c
tejas_survey "$F" v1c
.venv/bin/python -B "$C/verify.py" --finish
tejas_background "$S" option_check h01
tejas_background "$F" option_check v1c
tejas_background "$F" rim_check
```

## Re-create the comparison set

The camera scripts use disposable lighting and do not save the aircraft. The same job on H01 and V1c must have the same camera, light, pose, dimensions and samples. `@` selects a frame, `+` enables tanks, `~` gives shade, `^` gives grazing light and `!` opens the empty cup in V1c. Four empty-cup comparisons reuse the corresponding closed H01 view. The cloth shots switch the option only on V1c. Camera framings are visual matches. No lens parameters were recovered from the footage.

The following recipe is for a fresh project copy using the helper above. It uses the existing Python environment and preserves shot tokens literally.

```sh
tejas_capture() {
    local script="$1" size="$2" samples="$3" jobs="$4"
    local job
    local -a original final
    original=()
    final=()
    while IFS= read -r job
    do
        final+=("$job")
        case "$job" in
            *'!') ;;
            *) original+=("$job") ;;
        esac
    done < <(printf '%s\n' "$jobs" | tr ' ' '\n')
    tejas_background "$S" "$script" h01 "$size" "$samples" "${original[@]}" &&
    tejas_background "$F" "$script" v1c "$size" "$samples" "${final[@]}"
}
tejas_capture photos 1440 16 'well floor grille front returnR returnL belly+ running+ chin belly headL headR lamps lamphead sillR sillL brakeR brakeL rear cup cap skinR skinL tankR+ tankL+ runR runL face top sideR sideL bank spread under seven taxi tarmac cup! cap! rear!'
tejas_capture photos 1230 10 'spread+ lowL lowR grilleL row vents holeR flush tail tail! shoulder canopy leg noseL noseR profileL profileR'
tejas_capture more 1450 12 'cross crossL closeL closeR paintL paintR edgeR edgeL cheek tailR tailL rollout rollL line fan folds cloth set turn fold port land'
tejas_capture photos 1350 12 'lamphead@145 lampface@145 front@145 runR+ runL+ taxi+ seven+ leg@217'
tejas_capture inside 1038 8 'joins centres bayR bayL cornerL cornerR'
tejas_capture photos 838 6 'sweep@241 sweep@265 sweep@277 sweep@289 sweep@297 sweep@306 sweep@319 sweep@324 sweep@337 sweep@469 sweep@481 sweep@500 sweep@517 sweep@529 sweep@541 sweep@565 lowL@290 lowR@290 lowL@319 lowR@319 brakeR@577 brakeR@589 brakeR@601 brakeR@641 brakeR@657 sillR@25 sillR@49 sillR@73 sillR@121 sillR@145 brakeL@577 brakeL@589 brakeL@601 brakeL@641 brakeL@657 brakeL^ brakeR^'
tejas_capture angles 954 7 'lineL lineBack hinge-73 hinge-49 hinge-25 bedR bedL glassL-73 glassR-73 glassL-49 glassR-49 glassL-25 glassR-25'
tejas_capture photos 1140 9 'front~ returnR~ returnL~ floor~ floor^ well~ belly~ brakeR~ brakeL~ cup~ headR~ headL~ lamps~ sillR~ skinR^ skinL^ tankR+^ runR~ runL~'
tejas_background "$S" measure h01
tejas_background "$F" measure v1c
tejas_background "$S" sightlines h01
tejas_background "$F" sightlines v1c
.venv/bin/python -B "$C/gallery.py"
.venv/bin/python -B "$C/studies.py"
```

`gallery.py` checks the exact image files and sidecars before publishing the index. `studies.py` matches each of the 26 source questions (`../../../../References/Mk1-fZs1dI_lHNo/findings.csv`) to that index, then writes the research page, CSV and paint sheet. Retain the viewer shell `review.html`, `review.js` and `review.css` next to the generated data. The comparison works locally with no server. The older `review-b.html` records the penultimate iteration. The reference stills stay in the local research folder.

Review the local `QA.md` before using the candidate for further work. This pass has no runtime, animation authoring, export or acceptance claim.
