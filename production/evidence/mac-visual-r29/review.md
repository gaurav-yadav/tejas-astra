# 29 · Read the left cluster from the seat

[Photo, 28 and 29](review.html#rim/three/marks) · [Wider installation](review.html#front/pair/marks) · [Seated panel](review.html#panel/change) · [Raised perspective](review.html#upper/29) · [Blender copy](Tejas-Mk1-visual-r29.blend) · [Motion record](../../flight/MAC_MOTION.md)

In 28 the sole amber mark sat outside the small left screen on an otherwise pale backing. The earlier installation image shows a **dark plate with a pale ring and a separate square on the outside**, and a **striped cap between the screen and keypad**. The order is clearer in [29](review.html#rim/wipe). The larger attitude indication and five keys stay in place. Turning right hides some of the striped fitting behind the keypad cheek. This is visible in [both eye offsets](review.html#right/29).

## What the photographs establish

| Evidence | Visible cue | Limit on the decision |
| --- | --- | --- |
| [Frontlines at 03:26](https://www.youtube.com/watch?v=aneh4XkzOgY&t=206s) · [Close crop](review.html#rim/pair/marks) | Square above the dark outboard field, pale ring lower down, small striped area next to the keypad. | Strongest installed detail in the local set. The exact aircraft and later production fit are uncertain. The blue cast and low viewing angle distort colour and depth. |
| [DDR photograph](https://x.com/delhidefence/status/1088737396886302725) · [Second crop](review.html#photo/pair/marks) | Similar grouping, more fine marks and a heavier dark field. | Image provenance and serial are unresolved. Used for corroboration only. |
| [HAL exhibition at 00:15](https://www.youtube.com/watch?v=vUg3YhoVOjs&t=15s) · [Stand](review.html#show/pair/marks) | Similar division, small bright inboard feature. | A distant stand. Individual stripes, legends and service configuration cannot be recovered from it. |
| [IAF LIMA at 03:36](https://www.youtube.com/watch?v=osG6GuHuBPg&t=216s) · [Context](review.html#A3/change) | Wider panel relationship to the hood and canopy. | The helmet obscures the area under discussion. A2 and A3 are two moments of the same recording. They cannot settle the left cluster layout. |

[Research decision](../../flight/cockpit/RESEARCH.md#upper-left-surround--20-december-2026) · [Local source ledger](../../../References/Cockpit-19/README.md). Original photos stay in the project reference folders. With only a Git checkout the photo pane links to the public source and both Blender versions remain available.

The close cameras are inspection views. The photo markers and shared render markers identify separate image regions by eye. They stay on the region in 28 even when the new piece is absent. The first three close reference comparisons reuse a single rendered pair. The wider Frontlines and LIMA contexts use the provisional perspective fits from 21. The keypad appears larger in the earlier footage. The eye, lens distortion, panel relief, exact housing width, face finish and clearance around the screw are estimates. No dimensions were inferred from a screen diagonal.

## How it was made

The coordinator used [Blender Python](../../flight/visual/r29/pass_art.py) on a direct copy of [28](../mac-visual-r28/Tejas-Mk1-visual-r28.blend). The old plate, dark button and single accent occupied 56 vertices in the original left trim. Only those vertices moved and the old amber surface became dark. One static mesh adds the two small bands, outboard plate, upper square and nested ring using the existing materials. The initial ring looked too dark in shade. The selected trial uses the existing pale key material and steeper short slants. Placement, crop choices and comparison judgements were by eye. No live Blender edits were made.

The [change record](study.json) has one changed mesh and one added object. No new images, actions, UVs, control assignments, labels or switch behaviour. The [reopened aircraft](reopen.json) contains 634 scene objects, 46 packed images and 32 actions. The front gear and visible diagonal from [28](../mac-visual-r28/review.md) carry forward. The accepted root copy remains unchanged.

## Evidence and checks

- [16 camera pairs](captures.json), [32 lossless images and 18 comparisons](views.js), [browser check](viewer-check.json). Both versions use the same lens, pose, frame and lighting in each pair. The [explicit raised view](review.html#upper/change) was re-rendered after finding that an inherited camera called high returned an exterior orthographic shot. That shot is excluded. All 16 published pairs are perspective views.
- [Sun](review.html#sun/change) · [shade](review.html#shade/change) · [lower block](review.html#outboard/change) · [inboard](review.html#inboard/change) · [open canopy](review.html#openEye/change). The [trim check](fit-check.json) found a lateral separation of about 0.0014 scene units at the adjacent screw. The edge still looks close. This comparison samples the resting artwork, with original mesh groups for the screw and old cap and evaluated shapes for new trim and its neighbours. Mounting contacts are intentional. It does not prove real-world fit.
- [Display selection](display-check.json) covers 673 frames and eight shuffled reads. The five pale keys remain separate. The [right surround](paint-check.json) is unchanged. The three main screens and two smaller animated faces play synthetic cards. The two static sheets remain static. See [value sources](../../flight/cockpit/CONNECTIONS.md) and [26 upper card playback](../mac-visual-r26/cards.html#373).
- [Canopy](canopy-check.json), [brakes](motion-check.json), [wing and rudder](wing-check.json), [leg and turn](link-check.json), [diagonal](brace-check.json), [gear](surface-check.json) and [paired tanks](tank-check.json) were repeated on the saved aircraft. [Cross-group samples](mixed-check.json) and the [clean](scrub-clean.json) and [paired](scrub-pair.json) scrubs are separate from visual inspection. Crossings inside the same assembly, hidden surfaces and between sampled poses can escape these checks.

## Independent review

The reviewer passed the left-side change after comparing the earlier installation, press and exhibit evidence to the rendered pairs. They checked the source and image digests of the first 28 files, including the rejected high camera. They then verified the four replacement and additional images in [upper](review.html#upper/change) and [front](review.html#front/change). The dark plate crowds the outboard screw visually. The stripe is partly occluded from some positions. In shade the housings become very dark while the larger card and five keys remain distinguishable in the inspected views. This decision covers the visible surround only. Simulator eye placement, materials, live displays, interactions and performance require a separate Windows check.
