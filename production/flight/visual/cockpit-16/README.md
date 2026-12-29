# V85 · Pilot-only art study

[Source aircraft](../../../art/Tejas-Mk1/Tejas-Mk1-V85.blend) · [Matched captures](../../../evidence/cockpit-16/README.md) · [V85 source checks](../cockpit-14/README.md) · [Windows preparation](../cockpit-14/WINDOWS.md)

This is a disposable inspection copy. Use the complete V85 for Studio, exterior review, context and further aircraft edits. The smaller file lets an artist work on pilot materials without loading the full airframe. The pilot file lives in the ignored build folder and can be recreated from the release. Its hash can change between Blender saves.

## What stays

[Selection](selection.py) starts with the Phase 7 pilot list, drops nine superseded hidden keypad objects and restores the two upper shoulder pads. It checks the full name, type and parent lists, including the second-level canopy rim. The result contains 184 meshes, 25 curves, the aircraft root, canopy controller and review camera. Keep the curved trim and the controller. Selecting only the meshes would lose part of the silhouette and hierarchy.

[Isolation](isolate.py) snapshots the retained items in the complete scene, trims only its disposable in-memory copy, checks again before saving, and reopens the result. It compares surfaces, UV layers, assigned materials and reachable packed images, plus sampled object transforms. The 50 revised meshes use exact evaluated UV checks. Blender recomputes the bevels on older geometry. For 43 evaluated UV layers, the check allows at most `0.000002` per coordinate, about 0.0041 texel on a 2048-wide sheet. Base UVs are checked exactly.

[Replay](replay_pilot.py) uses an existing Mac representation of 33 inputs from the R3 Lua probe. It checks the retained Studio framing, motions and geometry contacts. Expected neighbor lists exclude only discarded aircraft pieces. The canopy contact sweep uses 14 evaluated mesh descendants. All 23 descendants including the nine curves are covered by the transform check. The controls are visual mockups. No simulator logic or aircraft configuration is changed.

## Make a local copy

From a complete checkout on the Mac, use the project environment and an installed Blender. The evidence was recorded with Blender 5.1.1. Stop if a step fails. Use a new directory under `build` or `.research` to make a copy. The examples verify an existing one in place.

```sh
set -eu
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=.venv/bin/python
C=production/flight/visual/cockpit-16
P=production/flight/visual/cockpit-08
D="$PWD/build/Tejas-Pilot-V85"
"$PY" -B production/check.py --gate 5
"$PY" -B -m unittest discover -s "$C"
"$PY" -B "$C/compare.py"
if [ ! -e "$D" ]; then
  "$B" -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$C/isolate.py" -- build "$D"
fi
"$B" -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$C/isolate.py" -- verify "$D"
```

The equivalent Blender calls in PowerShell use the same arguments. Set `$blender` to the existing Blender executable and start at the project root. For a sparse checkout, apply the [base selection](../../WINDOWS.md#fresh-checkout), then the [V85 additions](../cockpit-14/WINDOWS.md), then `git sparse-checkout add production/evidence/cockpit-16`. The base selection supplies the gate checks and lighting study. The calls below are proposed for Windows and have been run only on macOS.

```powershell
$script = "production/flight/visual/cockpit-16/isolate.py"
$copy = "build/Tejas-Pilot-V85"
if (-not (Test-Path -LiteralPath $copy)) {
    & $blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P $script -- build $copy
    if ($LASTEXITCODE -ne 0) { throw "Pilot copy failed" }
}
& $blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P $script -- verify $copy
if ($LASTEXITCODE -ne 0) { throw "Pilot verification failed" }
```

Both checks read the versioned artist file and leave it in place. The pilot file should have 212 scene objects and 36 packed images. Verification checks the Blender version in the local receipt as well as the evaluated mesh. For a different Blender release, make and check a fresh copy in its own folder.

## Replay and matched frames on Mac

Keep the shell variables above. Use a fresh directory so the test inputs and outputs are separate. Both render sets use the same 1720 × 720 camera, CPU device, 20-sample cap and seed 45. Allow time to finish all 32 captures.

```sh
mkdir -p .research
R=$(mktemp -d "$PWD/.research/pilot16-XXXXXX")
cp Tejas-Mk1.blend "$R/V80.blend"
cp production/art/Tejas-Mk1/Tejas-Mk1-V85.blend "$R/V85.blend"
mkdir "$R/pilot"
cp "$D/Tejas-Pilot-V85.blend" "$D/isolation.json" "$R/pilot/"
lua "$P/r3_probe.lua" > "$R/input.csv"
"$B" -b --factory-startup --disable-autoexec "$R/V80.blend" -t 2 --python-exit-code 1 \
  -P "$C/replay_pilot.py" -- "$R/pilot" "$R/input.csv" "$R/replay.json"
"$PY" -B "$C/windows_baseline.py" > "$R/baseline.json"
for side in cabin whole; do
  if [ "$side" = cabin ]; then src="$R/pilot/Tejas-Pilot-V85.blend"; else src="$R/V85.blend"; fi
  "$B" -b --factory-startup --disable-autoexec "$src" -t 3 --python-exit-code 1 \
    -P "$C/pilot_views.py" -- "$R/pairs/$side" 1720 20 \
    pilot.day snap.day lap.day left.day right.day instruments.day limitDown.day \
    portIdle.day portFull.day starboardBank.day lookOverL.day lookOverR.day \
    openPort.day openRight.day lap.night starboardBank.night
done
"$PY" -B "$C/compare.py" --assemble "$R/pairs" "$R/pilot" "$R/result"
cp "$R/replay.json" "$R/baseline.json" production/evidence/cockpit-16/review.html "$R/result/"
"$PY" -B "$C/compare.py" --verify "$R/result"
```

Use the local `result/review.html` to inspect the pairs. [Comparison code](compare.py) checks every camera, source fingerprint, pose, sidecar and frame. Values computed on raw PNGs include missing exterior pixels, different reflected light, sampling and denoising. They cannot grade fidelity.

## Windows baseline

[The read-only check](windows_baseline.py) covers a selected part of the archived R3 package and five supplied cockpit screenshots. It normalizes line endings on 14 of 35 Lua files, including `flight_data.lua` loaded by the replay. The check hashes two opaque EDM files and checks the texture name list for overlap. The resulting [inventory](../../../evidence/cockpit-16/baseline.json) records published visual references and file identities. It cannot inspect EDM internals. File names alone cannot confirm UV mapping, connector positions, argument motion, camera alignment, cockpit lighting or game performance. Keep the [playable R3 package](../../windows/phase7/README.md) available as the known comparison.
