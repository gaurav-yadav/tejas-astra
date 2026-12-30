# V92 · Left key clearance and right switch finish

[Complete aircraft](../../art/Tejas-Mk1/Tejas-Mk1-V92.blend) · [Previous study](../cockpit-27/README.md) · [Left fitting](../../flight/visual/cockpit-29/README.md) · [Right inserts](../../flight/visual/cockpit-30/README.md) · [Windows handoff](../../flight/visual/cockpit-29/WINDOWS.md)

## The left keys

The [V87 review](../cockpit-19/README.md#review-decision) caught a fitting that cleared the grip but blocked the key faces behind it. V88 through V91 kept that shape. V92 retains the lower socket and curves the upper end forward and outboard. This keeps a visible rolled end beside the display. Its length, angle and role on a production aircraft are uncertain. Compare the high [2019 cockpit](https://x.com/delhidefence/status/1088737396886302725) with the [Udayblr photograph](https://commons.wikimedia.org/wiki/File:Tejas_Cockpit_image_1.jpg). Their perspective and trim differ. The photographed relationship informed the change. The model edits are not physical measurements.

The [saved scene check](manifest.json) used thirteen views from nine distinct eye positions to test 9,213 in-frame points on the six keys and the DISPLAY title area. We sampled 15 × 7 points on each face. The track view cuts through the group and includes only 393 points. The table shows every view where the upright had been the first surface hit. The other nine views had no change in this test.

| View | Points visible on V91 | Points visible on V92 | Newly visible |
| --- | ---: | ---: | ---: |
| Above the grip | 502 | 735 | 233 |
| Half throttle | 274 | 508 | 234 |
| High seat view | 701 | 729 | 28 |
| Left seat track | 247 | 393 | 146 |

**What remains hidden depends on the angle.** Across thirteen views the revised fitting blocks none of the sampled points. The grip still masks 305. At half travel in the high slot view, the grip hides all 105 samples on DAY. Of 105 points per lower key, 22 remain visible on DIM and 66 on TEST. All three upper faces are clear in this view. The camera and grip positions match the earlier comparisons. [A second check](../../flight/visual/cockpit-29/test_port_fit.py) projects the geometry independently. Neither method tests individual letter strokes. Judge the actual labels, the yellow ring and the edge near the grip on the rendered aircraft.

## The right switch bank

The nine light stripes now fade into a darker end at slightly different lengths. The narrower highlights are an art choice. The white top indices, rings, button wells, dials and all panel illumination remain as in V91. Two faces per toggle sample the new strip. Compare both rows in daylight and at night.

## Checks and limits

Independent inspection of the two Blender files found 880 changed vertices on the left upright, with 40 sharp-edge flags recalculated on that fitting under the existing rule. Polygon smoothing, topology and UVs on the left are unchanged. The right mesh retains its shape and changes UVs on 18 faces. Three of the ten extracted images differ in one 144 × 144 area each. The light map is unchanged. The inventory still has the same 50 rows. The CSV alone cannot identify this revision.

Both files have 118 packed images and an evaluated scene mesh sum of 1,174,915 triangles. The [timeline check](motion.json) compares each revision against V80 across 673 frames. Both versions retain the same 32 actions, 35 bindings and 6,601 keys. Both comparisons record the same 193 signed-zero differences. The six screen buffers and HUD retain their Mac preview behaviour. The [simulator captures](../dcs-v80-phase7-r3/README.md) are V80 Phase 7 R3. The fitted viewpoints and lighting differ from the simulator. V92 has no Windows rendering, control or performance result.

## Studio inspection

In [Open Tejas V92](../../flight/studio/Open%20Tejas%20V92.command) choose **Blender camera**. The menu groups 74 cameras into nine areas. Look under **Throttle and left console** for the first two angles and **Right console** for the last two. Both pedal folds are under **Centre stick and pedals**. The Workbench images check the view and pose. Use the Cycles pairs for the final lighting and materials.

| Blender view | Browser | What to look for |
| --- | --- | --- |
| [Key clearance](studio/key-clearance.webp) | [Selection](studio/selected-key-clearance.webp) | Move the grip all the way forward to see it enter the left edge of the frame beside the keys |
| [Left end](studio/left-end.webp) | [Selection](studio/selected-left-end.webp) | Follow the forward bend to the slotted end screw. Use Left shelf to see the grip. |
| [Front inserts](studio/front-inserts.webp) | [Selection](studio/selected-front-inserts.webp) | Inspect both rows above the coloured collars |
| [Rear inserts](studio/rear-inserts.webp) | [Selection](studio/selected-rear-inserts.webp) | Count five caps in the far row and four in the near row. Check the spacing within each row. |

The [Workbench record](studio/workbench.json) covers 51 inspection positions plus a second pose at full throttle. The [browser record](studio/browser.json) covers 44 choices with matching Blender replies. The isolated V92 test checked 74 cameras, controls, startup and shutdown. [Repeat the checks](../../flight/visual/cockpit-29/README.md#studio-and-browser).

**Choosing a sightline.** At nine grip positions from idle to full, the Studio **Key clearance** camera kept all 735 sample points on the six caps and title in view. The grip stays out of frame at idle and halfway. At full travel it enters on the left. **Left end** looks along the fitting instead. Thirteen points were obscured by other surfaces of the left deck in each pose. These cameras are for close inspection and differ from the seated pilot view.

## Review decision

[Compare V91 and V92](review.html#mid/day/split) · [All 43 pairs](captures.json) · [Reproduce this comparison](../../flight/visual/cockpit-29/README.md#matched-cycles-comparison)

**Accepted for the cockpit controls.** Independent inspection covered 43 matched pairs from the full aircraft. The two versions share the same camera, input state and lighting within each pair. Twenty-five earlier frames come from V91. The other eighteen pairs use fresh captures of each version. The five game comparisons use the Windows R3 pictures as a separate reference.

- **Left deck** · In the [high view](review.html#mouldHi/day/split), L and DAY are clear of the fixed pale end. At [half travel](review.html#mid/day/split) the end clears L and C. The moving grip still hides DAY and DIM lettering and clips TEST from above. [Over the track](review.html#trackL/day/two) some caps fall outside the crop. The change recovered 641 sampled points with no new losses in the thirteen tested projections.
- **Right deck** · [Day](review.html#tips/day/split) and [night](review.html#tips/night/split) show nine shorter markings with the crowns, collars and lighting retained. At the [low angle](review.html#glints/day/two) five marks read fully, the top of a sixth shows and three disappear behind neighbouring paddles. The [overhead angle](review.html#shadowR/day/two) shows all nine changes.
- **Viewing distance** · The broad face beneath each mark spans about 1.7–2.0 pixels in the fitted right view and 3.2–3.4 pixels looking down at 3440 × 1440. This estimate uses two cross-sections on each face. The lit portion can be smaller. Inspect the palette and silhouette at seat distance and use a close view for paint wear.
- **Surroundings** · The raised right frame masks the near bank. The dark handle and rim mask some left keys through the closed canopy. A separate bright opening remained under the [left sill](review.html#elbowL/day/two). It is easiest to see above the rolled end. [V93 closes it on both sides](../cockpit-31/README.md#six-matched-pairs). The seat, moving controls, opposite deck and raised arch show no unintended change in the reviewed pairs.

## The saved pilot view

[![V92 at frame 1 using its saved seated camera and lights](open.png)](open.png)

[Open at 1920 × 1080](open.png) · [Camera and image record](open.json) · [Repeat this view](../../flight/visual/cockpit-29/README.md#the-saved-pilot-view)

This is frame 1 in the complete V92 file with its saved `Review • Eye` camera, lights and Cycles settings. All six displays show synthetic data. There is no visible HUD symbology in this saved frame. The grip and side consoles extend past the lower edge. For a wider view, use the fitted R3 comparison. The game shots are from the Windows R3 build.

### How the game camera was fitted

Choose **R3 ↔ V92** on any of the [five daylight pilot views](review.html#lap/day/game), then **Display corners**. The amber rings show points picked by hand on the original game frame. The mint crosses show the corresponding vertices from this V92 aircraft. Both sets remain visible while the divider moves. The measurements below use the original 3440 × 1440 pixels, independent of the size of the browser window.

| View | Root mean square separation | Largest separation |
| --- | ---: | ---: |
| [Forward](review.html#pilot/day/game) | 6.3 px | 9.3 px |
| [Left](review.html#left/day/game) | 10.7 px | 16.1 px |
| [Right](review.html#right/day/game) | 8.8 px | 17.3 px |
| [Instruments](review.html#instruments/day/game) | 4.6 px | 8.3 px |
| [Look down](review.html#lap/day/game) | 5.8 px | 9.3 px |

The [fit](../../flight/visual/cockpit-08/cameras.py) used the four corners of each outer display and the top two corners of the lower centre display. These same points guided the camera fit. Some oblique picks land on the bezel around the opening, particularly the lower left corner of the left display when looking left and the upper right corner of the lower display when looking right. The gaps include that uncertainty. The [projection check](../../flight/visual/cockpit-29/check_fit.py) establishes how closely the panel lines up in the two images. The seat, sills and pedals sit at different depths. Positions there can diverge even with a close panel match. The comparison cannot establish real cockpit dimensions or the exact viewpoint used by DCS.

## Cockpit inspection

[Inspect 39 views](inspection.html#lap/day/after) · [Throttle travel](travel.html#4/keys) · [Image list](inspection.json) · [Grip poses](travel.json) · [Capture instructions](../../flight/visual/cockpit-29/INSPECTION.md)

**Start at the seat.** Look down at [both footwells](inspection.html#feet/day/two), follow the [lap strap](inspection.html#strap/day/split), then compare the [left upright](inspection.html#mid/day/split), [right switches](inspection.html#tips/day/split) and [open arch](inspection.html#raisedShelf/day/two). Each title identifies the earlier aircraft. The newer image in every pair is the same V92. The set reuses 25 views from the main comparison and adds fourteen captures matched to earlier studies.

**Throttle travel.** Move the slider or use the arrow keys to step between nine visual positions. Three of the eighteen images come from the main comparison. Fifteen were captured for this check. The [seated angle](travel.html#4) keeps all six key legends readable in the original images at every stop. The grip increasingly hides the pale end and is partly cropped toward full travel. From above, the grip hides the lower row at intermediate positions and all six legends by [three quarters](travel.html#6/keys). The cameras and original scale matter. The sweep illustrates visibility along the model track. It does not calibrate an input axis or establish an aircraft dimension.

The controls, both footwells, belt, sidewalls and arch were independently reviewed in the extra views. Daylight and raking light help distinguish folds from painted wear. The fit to the real aircraft remains approximate.

## Cockpit portraits

[Six stills in warm sun](portraits/README.md) · [Open the interactive viewer](portraits/index.html#quarter)

All six images use this V92 aircraft with the canopy up. The overview shows the seat and both decks at once. Choose **Show pins** to step into the panel, throttle, switches, footwells or harness. These views use different light and lenses from the matched comparisons.
