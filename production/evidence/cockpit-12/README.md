# V84 · Grip, footwells and console returns

[Complete aircraft](../../art/Tejas-Mk1/Tejas-Mk1-V84.blend) · [V83 parent](../cockpit-10/README.md) · [Build and verification](../../flight/visual/cockpit-12/README.md) · [Side console design](../../flight/visual/cockpit-13/README.md) · [Windows handoff](../../flight/visual/cockpit-12/WINDOWS.md)

**Source checkpoint.** The saved V84 is ready for comparison. Final light and angle review is in progress. Keep the [R3 single-player package](../../flight/windows/phase7/README.md) available as the Windows control case.

## Read the shapes

- **Centre stick.** The back of the moulding had one flat closing face on [V82](../cockpit-09/README.md#review-decision) and V83. In a very specific side light it turned nearly white. The crown on V84 carries the highlight around the back. The profile of the thumb controls and the outer rim stay put. The soft cover has a less regular fold below its collar.
- **Side panels.** The smaller left bank rises beside the throttle. There is room below the display fixing. Look for a dark face above the dials on the right, then a step down to three levers. The new windows are passive. Exact labels, switch count, trim depth and colours are provisional.
- **Lower station.** Both pedal tops rise toward the panels. The heel plates are lower, with separate rub marks. The soft seat corners narrow toward the front. The pedals remain fixed. The amount of visible floor and the gap from the grip to the striped seat loop still need a closer check.

## Photo evidence and uncertainty

The [vacant three-display cockpit published in 2019](https://x.com/delhidefence/status/1088737396886302725) is the primary comparison for the lower deck. The [2016 Udayblr photo](https://commons.wikimedia.org/wiki/File:Tejas_Cockpit_image_1.jpg) gives the clearest check of the rounded faces and short side glints. The grey faces have very different apparent brightness in these two views. Both show a relatively smooth surface. An [earlier two-display picture](https://www.strategicfront.org/forums/threads/lca-tejas-mk1-mk1a-news-and-discussions.48/page-170) shows an eight-hole treatment. It is insufficient evidence to add those holes here. The [indexed oblique photo](../../../References/Cockpit-18/README.md) shows the stick cover and the right angled panel from another direction. The [test pilot interview](https://www.sfte-india.in/flying-fighting-in-hal-tejas-interview-with-test-pilot-rajeev-joshi/) provides qualitative context only. None of these sources fixes the dimensions, serial, configuration or camera used for this art.

For the open-canopy portrait study we picked ten points on the three screens. The working camera projects those points to within about 11 pixels RMS, with a worst miss of about 16 pixels, on an 853 × 1280 image. All ten points are on or near the instrument panel. The lens and eye are estimates. The fit leaves much more uncertainty at the seat and floor. The R3 game comparisons have separate [camera records](../../flight/visual/cockpit-08/cameras.py). The real photos and the game images serve different purposes.

## What was checked

The [manifest](manifest.json) identifies the full 103,987,567-byte aircraft by SHA-256 `a0d5949aa5aff7252a52488bd77d334b5650c3111ba70c32f3152f3e6ca0d814`. Its direct parent is the saved V83 at `8e5bc743`. All geometry and texture work used code on an isolated copy. No direct edit to the root V80 or the approved front-panel appearance was needed.

| Check on the reopened file | Result |
| --- | --- |
| Ten mesh replacements | 264 individual closed pieces. Checks covered face orientation, UVs, self-crossings and surface attachments. Separate shells intersect intentionally. The new right base ends 0.5 model mm inside the floor. |
| Visible control motion | 111 throttle poses, 225 sampled stick positions and 33 local input cases. The grip still meets the boot at its original interface. |
| Canopy | 97 poses from frame 25 to 73, including half frames. No crossings between the sampled moving set and the ten revised objects. |
| Timeline | [673 frame comparison](motion.json) against the V80 presentation. Interpolation between samples and a game replay remain separate checks. |
| Texture sheets | 118 packed images remain. Each C08 sheet retains 3,230,560 pixels outside the revised rectangles. The lamp sheet retains every byte. C09 to C11 remain on the V83 artwork. |
| Art cost | The ten meshes total 44,666 triangles, up from 42,916. The evaluated scene sum changes from 1,164,097 to 1,165,847. These sums include hidden authoring content. |
| Transfer | Two local runs agreed on 50 inventoried objects and ten PNG files. There is no new EDM, simulator lighting, runtime cost or pilot circuit result for this checkpoint. |

The checks protect the source and identify changes. Judge the shape and surface response in the pictures.

## Studio inspection

Open [Tejas Cockpit](../../flight/studio/Open%20Tejas%20Cockpit.command) from Finder. The [walkthrough](../../flight/studio/TOUR.md) explains how to switch cameras and operate the local preview. Watch Blender for the selected view. The browser uses a [fixed front plate](studio/pilot.off.webp) with six screen overlays.

| Blender camera | Selection in the browser | Inspect |
| --- | --- | --- |
| [Grip back](studio/grip-back.webp) | [Grip back selected](studio/selected-grip-back.webp) | Crown behind the thumb switches |
| [Left keys](studio/left-keys.webp) | [Left keys selected](studio/selected-left-keys.webp) | Six keys and angled cheek |
| [Right lenses](studio/right-lenses.webp) | [Right lenses selected](studio/selected-right-lenses.webp) | Glazing, dividing lips and apron |
| [Pedal face](studio/pedal-face.webp) | [Pedal face selected](studio/selected-pedal-face.webp) | Rim and position relative to the display |

V84 has 42 selectable cameras. The [Workbench check](studio/workbench.json) includes 19 inspection positions plus [full throttle](studio/throttle-slot-full.webp) at the [same viewing angle as idle](studio/throttle-slot.webp). The [browser record](studio/browser.json) checks 12 selections against eye position, lens and clipping distance in the isolated scene. Workbench shading is useful for placement. Judge the finish under the matched Cycles lighting. [Reproduce the checks](../../flight/visual/cockpit-12/README.md#studio-captures).

**Mac regression, 30 December IST.** Both the camera test and the six-stop walkthrough completed on every release from V80 through V84. That is ten isolated browser and Blender runs. The 17 offline checks passed and the R3 input replay produced the same control samples. These checks leave the simulator test open.
