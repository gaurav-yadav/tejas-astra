# V87 · The gap below the sills

[Whole aircraft](../../art/Tejas-Mk1/Tejas-Mk1-V87.blend) · [V86 parent](../cockpit-17/README.md) · [Geometry and sources](../../flight/visual/cockpit-19/README.md) · [Paint](../../flight/visual/cockpit-20/README.md) · [Windows handoff](../../flight/visual/cockpit-19/WINDOWS.md)

The outer display ends and upper sills still left a long dark recess in V86. The new copy adds a folded liner and a short overlapping plate on each side, a small step below each outer display corner and a pale upright on the left. The approved front panel, six displays, grip travel, seat, exterior and saved action remain as before.

**Held for correction.** [From above](review.html#mouldHi/day/split) and [at half travel](review.html#mid/day/split), the pale end passes over previously visible display keys. [V86](../cockpit-17/README.md) is the last clear comparison for this group.

## Visual evidence

The [2019 vacant cockpit](https://x.com/delhidefence/status/1088737396886302725) shows a more pronounced fold and a clearer left upright than the first study. The lower part is hard to separate from the neighbouring equipment. The high camera, strong left-side glare and different grip position affect the comparison. The [other photographs](../../flight/visual/cockpit-19/README.md#what-to-compare) offer context from different angles and potentially different aircraft. Infer the visual grouping only. The upright's mounting, surface wear and proportions are estimates.

The first pale liner trial drew a bright line along both walls. The revised satin finish has a darker bend and a shorter highlight. A reviewer compared nine early views of this saved copy with eight earlier images, including seven views with matched poses. The foreground throttle hides part of the stem. The photograph and the early idle and full views use different cameras. Use the matched left-wall pair to judge the change with travel. The [actual simulator evidence](../dcs-v80-phase7-r3/README.md#from-the-pilot-seat) is still V80 Phase 7 R3.

## What changed in the saved file

| Surface | V87 triangles | Visible change |
| --- | ---: | --- |
| Left rail insert | 3,406 | Fold, separate overlap and short line of fasteners |
| Right rail insert | 3,372 | Similar profile with its own scuffs and interruptions |
| Left console | 11,108 | Short display step and pale upright with a rounded end |
| Right console | 8,932 | Short step behind the indicator panel |

The [manifest](manifest.json) records a scene mesh sum of 1,167,369 triangles, an increase of 7,306. All 118 images are packed. Only three pages changed. The extractor listed 50 cockpit meshes in a CSV inventory and wrote ten maps with verified hashes. Two tapered seat curves remain in the complete aircraft outside this inventory. Each of the 160 compressed blocks was decoded and compared against the original save before the file was reopened.

The [motion check](motion.json) compared all 673 frames with V80. The Mac replay checked 33 input cases, all six screen buffers, the HUD and five lamp regions. The same control poses and fixed neighbours passed the repeated geometry checks. The canopy sweep compared 97 poses against all four revised parts and the grip at idle, then checked the grip at full travel. The projected rocker and shelf gaps were unchanged in five views from one fitted eye point. These are camera and mesh checks on the Mac artwork. A new conversion still needs a Windows viewer check, matched game images and a reload.

## Studio inspection

In [Tejas V87](../../flight/studio/Open%20Tejas%20V87.command) choose **Blender camera**. The Workbench images check the view and pose. Use the Cycles pairs for the final lighting and materials.

| Blender view | Browser | What to look for |
| --- | --- | --- |
| [Left liner](studio/left-liner.webp) | [Selection](studio/selected-left-liner.webp) | Follow the wall behind the throttle and the base of the pale upright |
| [Right liner](studio/right-liner.webp) | [Selection](studio/selected-right-liner.webp) | Follow the folded strip and fasteners past the bank of toggles |
| [Left corner](studio/left-corner.webp) | [Selection](studio/selected-left-corner.webp) | Check the upright against the left display edge and the six keys |
| [Right corner](studio/right-corner.webp) | [Selection](studio/selected-right-corner.webp) | Check the ledge between the indicator panel and the lower rocker |

The [Workbench record](studio/workbench.json) covers 31 inspection positions plus a second pose at full throttle. The [browser record](studio/browser.json) covers 24 choices with matching Blender replies. The isolated V87 test checked 54 cameras, controls, startup and shutdown. [Repeat the checks](../../flight/visual/cockpit-19/README.md#studio-and-browser).

## Review decision

**Later check** · [V92](../cockpit-29/README.md#the-left-keys) moves the fixed end out of the sampled key sightlines. Compare [V87 and V92 at half travel](../cockpit-29/inspection.html#mid/day/split) and [from above](../cockpit-29/inspection.html#mouldHi/day/split). The moving grip still hides parts of the lower row. The decision below refers to V87.

Independent visual review examined all [59 matched pairs](captures.json). The two new bends and both corner steps can stay. Shorten or redirect the left projection before selecting a successor for Windows.

- **Daylight.** The [left wall](review.html#wallL/day/two) and [right wall](review.html#wallR/day/two) break up the empty strips along both decks. The right toggle tip approaches the liner seam in [the oblique view](review.html#edgeBank/day/split). From the [high rear view](review.html#seatGuide/day/after), the cap covers part of the top edge of the L key. The letter remains visible. Both photographed shoulders appear broader.
- **Left console.** In [the closer high view](review.html#mouldHi/day/split), the end hides L and most of DAY. At [half travel](review.html#mid/day/two) it hides L and C. It also touches the outline of the yellow ring in [the grip view](review.html#mould/day/two). In the [other direction](review.html#runL/day/after) the reader can see all six keys. At [full travel](review.html#wallFull/day/after) the grip masks most of the cap. The obstruction depends on viewpoint and persists despite a clear mesh sweep.
- **Light and glass.** The rocker edges and both console steps stay separate in [left](review.html#shelfL/night/split) and [right](review.html#shelfR/night/split) views. The right indicators have little contrast at night. From outside, glass reflections hide some detail. The right ledge approaches the lower ring in projection.

[Open the comparison](review.html#lap/day/split) and drag the split or choose two full frames. The viewer uses 49 direct V86 frames and 10 newly captured V86 views, each with its own V87 match. Five additional game comparisons use V80 Phase 7 R3. The fitted eye, lens and light differ from the game. No simulator test was performed on this version. The offline browser test covered all pairs, night and grazing light, zoom, narrow layouts and local links. [Repeat the capture](../../flight/visual/cockpit-19/README.md#matched-cycles-comparison).
