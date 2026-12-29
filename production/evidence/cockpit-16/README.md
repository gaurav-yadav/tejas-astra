# V85 · Whole aircraft and pilot copy

[Compare 16 paired views](review.html#lap.day) · [V85 aircraft](../../art/Tejas-Mk1/Tejas-Mk1-V85.blend) · [Create the pilot copy](../../flight/visual/cockpit-16/README.md) · [Windows steps](../../flight/visual/cockpit-14/WINDOWS.md)

**Use the pilot copy to inspect artwork in isolation.** The complete aircraft remains the authority for the view through the glass, contact with the airframe and any lighting judgment. Keep the file generated under `build/Tejas-Pilot-V85` local. The comparison page works offline with its `frames` folder.

## Look here first

1. [Wide forward](review.html#snap.day) shows the projecting tube beyond the windscreen in the whole aircraft. Slide the divider past the glass to see what the isolation removes.
2. [Left console](review.html#portIdle.day) and [full travel](review.html#portFull.day) keep the lever and its channel together. [Open left](review.html#openPort.day) returns to the low setting with the canopy raised.
3. [Right deck](review.html#starboardBank.day) and [open right](review.html#openRight.day) show the same hardware from a fixed eye. The V85 right tray has a known shading fault in a closer view. The two surfaces coincide on [the V85 tray](../../flight/visual/cockpit-15/dense_r.py#L53) itself.
4. [Rear left](review.html#lookOverL.day) and [rear right](review.html#lookOverR.day) look over each shoulder. Much of each frame is dark upholstery. Use the rim and strap edges to judge registration.
5. [Night lap](review.html#lap.night) and [night right](review.html#starboardBank.night) check the low-light appearance. Brightness can change with surrounding surfaces.

Select **Whole**, **Split** or **Pilot only**. The slider controls the visible share of the whole aircraft. Left and right arrows step between views, or move the slider while it has focus. The image links below the slider open the individual frames.

## Evidence

| Check | Observed result |
| --- | --- |
| [Isolation record](isolation.json) | A 34,155,489-byte local copy of V85 with 212 objects, 143 materials and 36 packed images. The retained roster includes 50 revised meshes with 162,532 source triangles and ten art sheets. |
| [Scene selection](../../flight/visual/cockpit-16/selection.py) | 780,026 evaluated triangles in the retained artwork. The selection includes the original front panel, glass, canopy trim and grip group. Unused scene items were removed from the copy. |
| [Reopening](../../flight/visual/cockpit-16/isolate.py) | 114 sampled transforms per object. The 43 inherited bevel UV layers stayed within 0.000002 of the original. Authored UVs and the evaluated coordinates of the revised meshes matched. |
| [Replay](replay.json) | 33 input cases, six display buffers plus HUD, five lamp windows and unchanged sampled Studio camera counts. Checks included 111 throttle positions, 225 centre positions and 97 canopy samples. |
| [Render pairs](captures.json) | 32 Cycles images at 1720 × 720. Paired frame, lens, pose, controls, CPU renderer, seed and sampling cap agree. The page displays WebP derivatives. Differences in the record were computed from the original PNGs. |
| [Archived Windows baseline](baseline.json) | Fourteen selected Lua files, two EDM files, 40 textures and five original screenshots. The ten new sheet names are distinct from those archived texture names. |

The complete V85 and isolated copy were rendered independently. Missing exterior objects, bounced light, denoising and sampling all affect pixel differences. Neither the file-size drop nor the triangle count demonstrates a simulator speedup or a usable LOD. For actual game images see the [V80 Phase 7 R3 captures](../dcs-v80-phase7-r3/README.md). The new art has not been flown in DCS.

## Review decision

Two independent reviews covered all 16 raw pairs and their camera records. The copy retained the visible cockpit and the moving trim. Forward and side views lose small exterior edges as expected. The port sill is slightly darker, and the raised and night views show minor differences in light on the sidewalls. The rear views keep the same overlap of head pad, webbing and rim. These findings support a separate pilot work file for inspection. They do not resolve the V85 tray fault.

The local viewer loaded all 32 frames without external requests. Checks exercised six page widths from 320 to 1660 pixels, all three modes, keyboard controls and the split position. [Reproduce the tests](../../flight/visual/cockpit-16/README.md).
