# Tejas Mk1 · P5-r02 exterior review

> **Archive note · 17 December 2026.** These views and the film belong to the [earlier r02 checkpoint](../../history/index.html#P5-r02). The [current P5-r04 exterior](../P5-r04/review.html) includes later shape corrections and the optional pair. See the [revision history](../../PROGRESS.md) for the change of scope.

17 December 2026 · **PASS for the visual exterior** · Coordinator authored the model. Pascal (Terra) inspected this revision independently. Kant supplied a separate photographic comparison. User assessment of rear size is still open.

[Working aircraft · P5-r04](../../../Tejas-Mk1.blend) · [Interactive comparisons](review.html) · [Parked](parked_001.png) · [Airborne](clean_337.png) · [Review film](Tejas-Mk1.mp4)

**Reviewed IDs** — body, glass, wings, cheeks, tail, rear, profile, nosegear, maingear, doors, interior, edges, small, panels, motion, state, finish, livery.

## What to judge first

1. Compare [Woolley](../../../References/Gear-17/NW_0384.jpg) with [the runway profile](nw_001.png) and [Franklin](../../../References/Gear-17/PF_0417.jpg) with [the climb](pf_241.png). In the [comparison page](review.html#wheel), try Main wheel and Neutral geometry. The two ends of the airframe determine the fit. The wheel does not. Each tyre is easier to read in the runway view. In the climb, two projected tyres overlap.
2. Check the [front](frontview_001.png), then the [right](coverQ_241.png) and [left](reverseQ_241.png) covers. At [frame 289](transfer_289.png) the plates carry their own digits. At [337](transfer_337.png) the seams meet and the same numbers face down.
3. Compare [near-side daylight](parked_001.png), [opposite side](parkedL_001.png), [shade](shade_337.png), [top](plan_337.png), [underside](under_337.png), [rear quarter](sweep_337.png) and [a small projected view](mip_001.png). The deliberately unoccupied cockpit should still read through the glass.

## Consolidation and finish

The file history is r09 → [P4-r10](../P4-r10/review.md) → [P5-r01](../P5-r01/study.json) → [P5-r02](study.json). At this review the root file matched the [production snapshot](../../history/index.html#P5-r02) byte for byte. The working aircraft has since advanced to [P5-r04](../P5-r04/review.md). There is one scene, one aircraft, one animated cut camera, a separate studio, a hidden cockpit aperture cutter and a 1–601 timeline. Earlier builds were kept separately. No live scene edits or preference changes.

**How it was made** — The coordinator used Blender Python for all changes to the mesh, UVs, material nodes, plate placement, studio and packaging. Graphic shapes, text placement, panel accents and colour choices were authored in [paint.py](../../assembly/paint.py). No mouse edits. The choice of views, landmark comparison, material judgement and acceptance were visual. No project photograph or video is inside the aircraft. The lettering was rasterized locally. LA-5097 and the two 97 marks are fictional art choices.

- **P4-r10** removed 29 redundant review cameras, kept one root and all approved motion studies, and grouped the parts by location and purpose. Relative to r09 the rear tyre diameter is 7.8% smaller, the width 7.9% smaller and the hub scale 3.5% smaller. Wheel centres, contact ends, door outline, inset and neighbouring edge were reconciled. The old front geometry and 20 sampled poses match the r09 fingerprint.
- **P5-r01** added the paint, UVs, glass response, seals, interior trim, recessed and metal finishes, hub and tyre detail, lens reflector, and original graphics. The only new mesh placement during finish was refitting the two existing small pale fin strips along the leading sweep so they clear the serial. The initial lighting test looked chalky on the wing and excessively striped on the aft metal. The final study uses darker satin paint, softer reflected bands, restrained colour variation and more consistent metal segments.
- **P5-r02** clears three inherited Blender append-origin records. They were weak source references on the body and both cheeks. The meshes were already local. [Packaging](../../assembly/package.py) compared positions, edges, loop indices, face assignments, normals and UV values before and after the local copy. The saved file reopened without external paths. Earlier evidence remains in its own folders.

## Findings by view

| Area | Evidence and result | What remains open |
|---|---|---|
| Left wing and cheek | [Port](parkedL_001.png), [flank](opposite_001.png), [grazing light](grazingL_337.png), [detail](cheekL_001.png). Shoulder, opening and outer marking read independently. Lettering reads outward. | The forward root point is sharp. The lip looks heavier in some views. |
| Right wing and cheek | [Starboard](parked_001.png), [profile](broad_001.png), [grazing light](grazingR_337.png), [shoulder](detail_001.png). The grille reads on the raised shoulder above the wing. | The bars look more regular and darker than the soft V08 image. The transition and lip still look sharp in some light. |
| Left main gear and doors | [Lowered](pathL_241.png), [opening](pathL_265.png), [middle](pathL_289.png), [closing](pathL_313.png), [closed](pathL_337.png), [reverse](pathL_517.png). The number stays attached. | [304](mainOpp_304.png) shows a dark opening, narrowing at [312](mainOpp_312.png). The outline and inner surface remain simplified. |
| Right main gear and doors | [Lowered](pathR_241.png), [opening](pathR_265.png), [middle](pathR_289.png), [closing](pathR_313.png), [closed](pathR_337.png), [reverse](pathR_517.png). Same general path. | [304](main_304.png) and [312](main_312.png) show the corresponding seam. The leg obscures part of the contour. |
| Nose pair, lights and contact | [Bright](lightFace_145.png), [off](lightFace_169.png), [turn](steer_157.png), [reverse turn](steer_181.png), [rise](contact_205.png), [settle](contact_589.png). Paired wheels stay together. Front gear travels forward and up in retraction. Main wheels move aft, in and up. | The two nose openings are clearest in the [prior lower projection](../P4-r10/nosePlan_289.png). Internal clearances, actual travel and lens timing are unverified. |
| Glass and visible cockpit | [Bright](skyGlass_001.png), [dark](darkGlass_001.png), [open left](open_073.png), [open right](glassR_073.png). The seat and deck read through reflections. | The lower sill and rear bow look heavier than the photograph at V07. Actual tint, hidden contacts and interior detailing remain uncertain. |
| Fin, aft body and edges | [Port](finL_337.png), [starboard](finR_337.png), [rim](aft_337.png), [left panel](panelL_409.png), [right panel](panelR_409.png), [rear](tail_337.png). Serial and flash direction are readable from each face. | The inner aft recess is dark. Panel width and fine edge behaviour should be revisited at target screen size. |

**Independent verdict** — Pascal found no missing major assembly, conspicuous material or UV failure, visible stand-in at normal distance or detached marking. He checked daylight, shade, bright and dark glass, both wing and cheek sides, the two main groups and their covers, parked contact, both faces of LA-5097 and moving 97s. He considered the rear diameter visually plausible. His minor list is the root and lip weight, simplified door faces and seams, and distant marking readability. He relied on the complete [P4-r10 motion series](../P4-r10/review.md) plus samples on r02. The coordinator then added wider pathL/pathR images at five poses in each direction to keep the nearest tyre in frame and filled in the contact samples. Those additional images use the same file.

## Evidence and uncertainty

- [Source log](../../../References/Gear-17/README.md) and [numbered photo guide](../../../Tejas-Mk1-photo-guide.html). The runway reference is the apparent LA-5009 at 3.84 s. The climb appears to show LA-5019 at about 4.17 s. V01–04 show the two sides and upper/lower marking zones. V06 and 17 support numbers on the tilted covers. V07–10 inform the glass, vent and rear treatment. Photographs of different subjects do not define one measured example.
- With the runway nose and rim aligned, the model hubs sit slightly lower, most visibly at the mains. The climb view is closer in height. Pitch, perspective, compression, load and yaw are confounded. No overall height or wheelbase change was inferred. The apparent rear-body depth remains a question. No real-world measurement was derived from the stills.
- [Reopen check](reopen.json) verified eight packed artwork byte streams, 169 visible meshes with base UVs and 207 evaluated curve details with generated UVs. Five editable sets have nonzero base polygon areas. The projected artwork uses additional UV coordinates. This does not certify non-overlap, texture density, normal-map direction in a target renderer or target mip behaviour. The [small image](mip_001.png) is a reduced-view readability check only.
- [Motion comparison](gear-checks.json) on the packaged file reproduced the P4-r10 pose checks. No selected surface pairs overlapped at the sampled poses, including half frames in the retraction. Same-group surfaces, adjacent support interfaces, occluded contacts, containment and unsampled times remain outside that guarantee. The numeric evidence supplements the visual findings.
- The visual scope ends here. The cockpit is dressed for exterior views. Optional loads, occupants, runtime preparation, export and in-simulator testing are outside this pass. The gate is a review judgement. There is no measured fidelity percentage.

## How to read the wheel overlay

Choose **Main wheel** with **Show landmarks** enabled. The amber cross marks the visible hub by eye. The dashed locator includes margin. The mint circle represents the revised rendered tyre after the nose and exhaust-rim fit. Both images use the same crop scale. The comparison uses display grids, so these values stay the same when browser zoom changes.

| Reference grid | Apparent tyre span from photo | r09 mesh projection | r02 mesh projection | Remaining centre offset |
|---|---|---|---|---|
| [Runway](review.html#wheel) · 930 × 364 | about 36–39 px | 40.6 px | 37.4 px | Roughly 7 px left and 13 px lower in the model |
| [Climb](review.html#climb) · 940 × 398 | about 40–43 px for the more visible wheel | 45.8 px | 42.3 px | Roughly 8 px right and 1–2 px lower in the model |

The reference images were displayed at the crops used for the r09 comparison. The projected span comes from transforming the authored main tyre vertices with the same two-anchor image fit as [the cameras](../../assembly/views.py). The estimated photo hub centres are around (607, 246) in the runway image and (408, 305) for the nearer wheel in the climb image. In the climb photo this differs from the centre of the overlapping pair. Shadow and blur limit the edge estimate to a few pixels. A shared two-dimensional fit cannot separate pitch, lens position, ground compression or wheel separation in depth. The front hubs also read lower in the runway fit. These comparisons favour retaining the current stance for user review.

## Handoff verification

The working file was reopened at its final project-root location and matched the approved snapshot. All 31 earlier Blender builds passed their pre-work SHA-256 comparisons. The 129 PNG stills in this review folder were read back and checked. The [film record](film.json) lists 601 distinct camera frames at 24 fps, 1152 × 648, with no interpolated or held frames. The entire H.264 stream decoded successfully. The coordinator visually checked the parked, canopy-open, retraction, closure, extension and return shots in the encoded film. The numbered comparisons and frame controls in [the review page](review.html) are available offline.

This consolidation and finish session took about 59 minutes on 17 December 2026, starting at 00:46 UTC. It included reference review, rear gear changes, authoring, independent checks, rendering and packaging. Export remains deferred.
