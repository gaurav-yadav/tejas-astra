# H01 to V1c · Exterior review brief

24 December 2026 · [H01 source](https://github.com/gaurav-yadav/tejas-astra/blob/b2aadf53ec62604c36fd749a8816184ac1500183/Tejas-Mk1.blend) · [Source review](../../References/Mk1-fZs1dI_lHNo/README.md) · [Current V80 review](../evidence/mk1-exterior/log/V80.md) · [Windows steps](../../WINDOWS_START.md)

## Outcome of the local branch

[V1c snapshot](https://github.com/gaurav-yadav/tejas-astra/blob/24dc24aaeca729922eccb7c67348fcf2b84ce00f/Tejas-Mk1.blend) · [Verified baseline hashes](../evidence/mk1-exterior/BASE.md) · [Build record](visual/h01-v1/README.md)

The original study compared three H01 derivatives. V1b corrected the wells, plate details and paint. V1c resolved the raised fixed strips and stray grille ink. The team also added an optional static fabric spread. The two reference sequences show only parts of a deployment. The V1c snapshot became the base for the [exterior revisions](../evidence/mk1-exterior/README.md).

## Visual targets from the brief

Start at taxi distance. The two numbered plates should leave air around the wheels and a short diagonal under the numbers. Roll underneath and look for the four dark slots in a clear strip, then the offset opening and two quieter shapes behind it. At the nose, distinguish two light housings against a slimmer-looking support. At the rear, the dark brake beds and empty chute cup need separate silhouettes. Check the smaller paint cues last.

Aviation Wall combines several aircraft and lenses. Use the [project specification](../../Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md), [numbered views](../../Tejas-Mk1-photo-guide.html), [motion supplement](../../Tejas-Mk1-accessories-and-animation.md) and frame traces (`../../References/Mk1-fZs1dI_lHNo/traces.csv`). Keep LA-5097. Model details and spacing inferred from the images are provisional. Inspect the aircraft in Blender. Runtime, export and flying remain separate.

## Historical work split

Artists supplied isolated modules in the [source folder](visual/h01-v1/). The coordinator integrated the main plates and belly together and ran the background Blender processes. Reviewers inspected saved views. The original annotated viewer, 26 decisions and paired renders remain local in `production/evidence/h01-v1/` and `References/Mk1-fZs1dI_lHNo/`.

| Area | Independent work | Evidence and decision |
|---|---|---|
| Undercarriage | Main plate and matching leaf, separate nose light artist | [04:27](https://www.youtube.com/watch?v=fZs1dI_lHNo&t=267s), [04:30](https://www.youtube.com/watch?v=fZs1dI_lHNo&t=270s), 03:42 with tanks. Lock wheel centres. Check the diagonal, step, digit position and seam. [01:02](https://www.youtube.com/watch?v=fZs1dI_lHNo&t=62s) checks separation and light. |
| Lower surface | Independent traced layout, coordinator fits it to the moving boundaries | [14:16](https://www.youtube.com/watch?v=fZs1dI_lHNo&t=856s), 12:08, 08:41 and 10:40. Test the four slots, divided field, shallow insets and two aft grilles. Skip any mark whose support is unclear. |
| Forward body | Cheek and canopy surround in different files | [00:46](https://www.youtube.com/watch?v=fZs1dI_lHNo&t=46s), [04:37–40](https://www.youtube.com/watch?v=fZs1dI_lHNo&t=280s). Check vanes against shadows and keep moving trim on the rim. |
| Air brakes | Paired wall and line contrast | [03:43](https://www.youtube.com/watch?v=fZs1dI_lHNo&t=223s), 11:07 and 14:01. Keep the approved sweep, compare both wells raised and flush. |
| Tail and chute | Cap seam and optional open, empty appearance | [04:44](https://www.youtube.com/watch?v=fZs1dI_lHNo&t=284s), [second sequence](https://www.youtube.com/watch?v=fZs1dI_lHNo&t=671s). Check both leaves against the rim. Fabric and timing remain open. |
| Skin and paint | Fixed upper-wing breaks and optional tank sheen | [12:51](https://www.youtube.com/watch?v=fZs1dI_lHNo&t=771s), [01:40](https://www.youtube.com/watch?v=fZs1dI_lHNo&t=100s). Keep the paired silhouette, avoid new baked shadows or duplicated markings. |
| Tests and review | Independent motion script, saved-file audit, local comparison viewer, fresh visual review | [Baseline](../evidence/hardware-h01/reopen.json), [prior motion review](../evidence/mac-flight-36/close.md). A reviewer must see the exact saved revision under consideration. |

## Original checks on the historical H01 copy

1. Verify the historical H01 digest and copy it in isolation. Capture new H01 comparison views. Run clean and paired baseline sweeps while artists prepare initial work.
2. Fit adjoining surfaces together. Check clearance first with a short sweep. Compare a front crop aligned to tyre centre spacing and a second oblique view. A photo ratio alone cannot set a world dimension.
3. Reopen a single integrated file in a fresh Blender process. Verify the original actions, packed imagery, visibility, parenting and camera. Sample both directions, the ground settles and narrow gaps at 306, 319, 324, 337 and 500. Compare with unchanged H01.
4. Render the same cameras on both saves. Include both sides, close and full aircraft, clean and paired, day and shade, lit and dark lamps, canopy poses, raised and flush brakes, plus an empty-cup comparison. Reviewers report observed defects, uncertainties and smallest fixes.
5. Correct major findings and rerun affected tests and actual saved views. Leave minor questions in the review. An unverified state, visible gap or major regression blocks selection. Keep the P6 runtime review separate.
