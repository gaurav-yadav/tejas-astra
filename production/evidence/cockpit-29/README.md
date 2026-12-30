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

Both files have 118 packed images and a stored scene mesh sum of 1,174,915 triangles. The [timeline check](motion.json) compares each revision against V80 across 673 frames. Both versions retain the same 32 actions, 35 bindings and 6,601 keys. Both comparisons record the same 193 signed-zero differences. The six screen buffers and HUD retain their Mac preview behaviour. The [simulator captures](../dcs-v80-phase7-r3/README.md) are V80 Phase 7 R3. The fitted viewpoints and lighting differ from the simulator. V92 has no Windows rendering, control or performance result.
