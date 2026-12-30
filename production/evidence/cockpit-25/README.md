# V90 · Inside the canopy

[Complete aircraft](../../art/Tejas-Mk1/Tejas-Mk1-V90.blend) · [V89](../cockpit-23/README.md) · [Sources and reproduction](../../flight/visual/cockpit-25/README.md) · [Shape studies](../../flight/visual/cockpit-26/README.md) · [Windows](../../flight/visual/cockpit-25/WINDOWS.md)

Look along the canopy above the right display. The first new detail sits below the right mirror. The second follows the frame between the right and centre mirrors. Both belong to one existing arch mesh. The visor faces, glazing, exterior, front panel and control artwork retain their V89 appearance.

## Why the profile changed

Use the Indian Air Force [LIMA recording at 03:07](https://www.youtube.com/watch?v=osG6GuHuBPg&t=187s) for the curved fitting and the [view at 03:18](https://www.youtube.com/watch?v=osG6GuHuBPg&t=198s) for the channel. These nearby frames are one source. The high camera, reflections and occupant change how much of the right arch is visible. The R32 views revisit [two camera estimates](../mac-visual-r32/captures.json) for comparison. They do not identify an exact camera, aircraft or configuration.

| Area | What was selected | What remains uncertain |
| --- | --- | --- |
| Upper channel | Two shallow fields, a single rib and a narrow edge running across both. The first trial omitted that continuous edge. | Depth, highlights and the precise break around the original heads. |
| Curved fitting | A plate with a bent support and a short shelf. The revised shelf reaches inward past the edge of the frame. The nearest head was moved clear. | Exact cross section and fastener pattern. The lower, obscured area was left alone. |
| Attachment | The fitting and channel follow the mirrors on this model. | The recording shows the closed canopy. The real moving boundary and any opposite-side fitting remain unresolved. |

An independent reviewer inspected seven low-sample views of the selected trial against the earlier shapes. The last revision makes the shelf easier to find and keeps the head clear in both close views. The two fields separate without adding a second cross rib. The [R3 cockpit captures](../dcs-v80-phase7-r3/README.md#from-the-pilot-seat) remain an earlier game baseline.

## Saved-file evidence

The [reopened V90 report](manifest.json) records 39 original shells and 18 additions. Each old shell retained its evaluated vertex positions and triangles. The arch goes from 1,092 to 2,986 base triangles and from 3,588 to 7,670 with modifiers. It has three object-linked materials. Keep it with the canopy during transfer. It sits outside the 50-row mapped control inventory. All ten extracted PNGs and the 118 packed images match V89.

The new trim showed no intersections with sampled fixed neighbours across 241 half-frame positions from frame 25 to 145. The relative transforms of 23 canopy descendants were checked throughout. These samples cannot establish continuous clearance or the actual attachment on a service aircraft. The [motion comparison](motion.json) covers all 673 authored frames against V80. The Mac input replay retained its 33 control cases, display buffers and lamp results. The DCS viewer, in-game behaviour and reload still need Windows evidence.

**Carry-over.** V90 still has the [V87 fitting over the left keys](../cockpit-19/README.md#review-decision). Keep this version as an intermediate art study.

## Studio inspection

In [Tejas Cockpit](../../flight/studio/Open%20Tejas%20Cockpit.command) choose **Blender camera**. The Workbench images check the view and pose. Use the Cycles pairs for the final lighting and materials.

| Blender view | Browser | What to look for |
| --- | --- | --- |
| [Right fitting](studio/right-fitting.webp) | [Selection](studio/selected-right-fitting.webp) | Check the short elbow below the right mirror |
| [Upper return](studio/upper-return.webp) | [Selection](studio/selected-upper-return.webp) | Compare the raised rib with the two sections beside it |
| [Below mirror](studio/below-mirror.webp) | [Selection](studio/selected-below-mirror.webp) | Look across the shoulder of the lower fitting |
| [Across frame](studio/across-frame.webp) | [Selection](studio/selected-across-frame.webp) | Check the three mirrors and the complete arch against the right fitting |

The [Workbench record](studio/workbench.json) covers 43 inspection positions plus a second pose at full throttle. The [browser record](studio/browser.json) covers 36 choices with matching Blender replies. The isolated V90 test checked 66 cameras, controls, startup and shutdown. [Repeat the checks](../../flight/visual/cockpit-25/README.md#studio-and-browser).

The first **Across frame** camera reused the eye position of **Look down**. Both the [browser check](../../flight/studio/test-browser.mjs) and the [Workbench check](../../flight/visual/cockpit-25/arch_studio.py) caught the duplicate. The upper mirror was cropped. After inspecting twenty trial views we centred the overview slightly farther forward and lower. The whole arch, three mirrors, channel and right fitting are now together. The remaining 43 images retained identical pixels. The V89 and V90 six-stop walkthroughs both passed.

## Review decision

Keep the right fitting and divided channel in the next aircraft. V90 is an intermediate file. The [V87 upright](../cockpit-19/README.md#review-decision) still obscures some display keys in views from above.

- In the [forward view](review.html#pilot/day/split), both fields and the divider sit between the mirrors. The fitting shows at the extreme right when [looking left](review.html#left/day/two). The instrument and five lower seated views exclude the new geometry. All six key faces are visible at [full travel from this camera](review.html#portFull/day/after).
- At the [elbow](review.html#angleR/day/split) the shelf clears the nearest head. The second head is visible [from below](review.html#lowR/day/two). The bend remains a little angular and the finish looks more matte than in the recording. In the [upper channel](review.html#linerR/day/split) one short divider separates the fields. The borders look more uniform than the ones in the video. The [opposite side](review.html#belowL/day/two) retains the original fixing pattern.
- The [raised shelf](review.html#raisedShelf/day/split) and [raised channel](review.html#raisedLiner/day/split) need different close-ups. At a distance the [open frame](review.html#lidL/day/two) shows the fitting in silhouette. [From the right with glass closed](review.html#glassR/day/two), reflections make the fitting harder to distinguish than the divider. [At night](review.html#lap/night/split) only the lower silhouette is evident in the upper right.
- [At lift](review.html#crack/day/after) the right shelf extends past the arch. [When raised](review.html#up/day/after), the underside partly hides the stem and the upper edge turns nearly edge-on. The recording only shows the closed canopy. These four poses establish how our artwork moves.
- In the two high views [A2](review.html#A2/day/split) and [A3](review.html#A3/day/split), the fitting reads smaller than in the LIMA footage. The right mirror has strong glare. The [higher crop](review.html#crown/day/split) separates the two channel fields. In [low light](review.html#leftAlt/night/split) the divider is difficult to distinguish.

Independent reviewers inspected the original Cycles images for all **37 pairs**. The [viewer](review.html#pilot/day/split) uses 17 V89 images directly and 20 new V89 captures. Five [R3 comparisons](review.html#pilot/day/game) use the earlier game package. Differences in lens, reflections, light, pose and build limit comparisons to the video and the game.

A reviewer found that the initial high-camera check compared local positions with world positions. We reopened both files, checked the parked root transform and [corrected the frame of reference](../../flight/visual/cockpit-25/README.md#matched-cycles-comparison). The original cameras and rendered pixels are unchanged. Tests reject an untransformed pose, a translated or rotated pose, a changed frame or lens, and invalid matrix entries. Independent rechecking found identical poses for the two aircraft, no displacement at the unchanged landmarks and no remaining camera discrepancy.
