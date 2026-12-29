# V88 · Seat, stick boot and footwells

[Complete aircraft](../../art/Tejas-Mk1/Tejas-Mk1-V88.blend) · [V87](../cockpit-19/README.md) · [Build and check this copy](../../flight/visual/cockpit-21/README.md) · [Surface changes](../../flight/visual/cockpit-22/README.md) · [Windows](../../flight/visual/cockpit-21/WINDOWS.md)

V88 retains the complete V87 cockpit and exterior. The visible changes sit below the main panel. The last simulator captures are [V80 Phase 7 R3](../dcs-v80-phase7-r3/README.md). The comparison with that build uses an estimated camera fit.

## What prompted the changes

The [2019 vacant cockpit](https://x.com/delhidefence/status/1088737396886302725) shows a strap folding back beside a round fitting, short stitch runs, a dark floor and a square-based gaiter with uneven gathering. The stick hides part of the opening. Glare on the webbing and the high camera limit what can be inferred about thickness. These are visual estimates. No new controls or behaviours are implied.

| Part | Choice | What still needs care |
| --- | --- | --- |
| Lap strap | Double the pilot-left end over the keeper and add a backing under the fitting. | The turn is a little thick in the lowest view. Check how the shadow closes on the metal. |
| Centre boot | Keep the third of three studies. Two diagonal tucks reduce the regular ripple around the collar. | The rear shoulders remain rounder than the photo suggests. Avoid an evenly pleated ring. |
| Seat | Retain the V86 taper and reduce the remaining crosswise bands. | Check the grain at seated distance as well as close up. |
| Pedals and heel inserts | Darken the inset faces and reduce the broad reflected patch. | The rounded rims and separate wear on each side should survive both soft and low light. |

## What the saved file establishes

The [saved-file audit](manifest.json) records 118 packed images. The mesh sum increases from 1,167,369 to 1,169,017 triangles. All 1,648 added triangles are in the two additional shells of `SM_TJ_In_LapTab_L`. The boot retains 2,172 triangles and the original UVs, footprint and collar. The new upper fold meets the bar, curl and lap edge. The backing meets the disc, neck, bar, shoulder web and cushion. These are intentional overlaps of closed shells.

The [timeline check](motion.json) compares all 673 frames to V80. The Mac replay covers 33 input cases. Separate checks cover the six screen buffers, HUD and lamp materials. Only rendered views show the resulting illumination. The moving band stays in contact with the fixed boot during the sampled poses. The [transfer](../../flight/visual/cockpit-21/transfer_seat.py) writes a 50-row mesh inventory and ten texture files. The two tapered seat curves still belong to the complete aircraft. DCS rendering, input response, reload and performance need separate Windows checks.

## Studio inspection

In [Tejas Cockpit](../../flight/studio/Open%20Tejas%20Cockpit.command) choose **Blender camera**. The Workbench images check the view and pose. Use the Cycles pairs for the final lighting and materials.

| Blender view | Browser | What to look for |
| --- | --- | --- |
| [Low strap](studio/low-strap.webp) | [Selection](studio/selected-low-strap.webp) | Check the backing under the round fitting from below |
| [Over keeper](studio/over-keeper.webp) | [Selection](studio/selected-over-keeper.webp) | Follow the fold around the webbing keeper |
| [Pan cover](studio/pan-cover.webp) | [Selection](studio/selected-pan-cover.webp) | Read the change in shading across the centre of the cushion |
| [Heel plates](studio/heel-plates.webp) | [Selection](studio/selected-heel-plates.webp) | Compare the two tray inserts from over the grip |

The [Workbench record](studio/workbench.json) covers 35 inspection positions plus a second pose at full throttle. The [browser record](studio/browser.json) covers 28 choices with matching Blender replies. The isolated V88 test checked 58 cameras, controls, startup and shutdown. [Repeat the checks](../../flight/visual/cockpit-21/README.md#studio-and-browser).

The first Heel plates camera looked across the seat, which hid most of both inserts. After comparing twelve higher viewpoints, we moved this camera over the grip. Both inserts, their outer edges and all four boot fasteners are now visible. The other 35 captures retained identical pixels. Independent review cleared the framing issue. A separate walkthrough test timed out on the switch to Upper panel. Repeating the same test with its original time limit completed all six stops.
