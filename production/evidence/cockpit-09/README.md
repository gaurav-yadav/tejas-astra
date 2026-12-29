# C09 · Seat, centre grip and clearances

[Full V82 aircraft](../../art/Tejas-Mk1/Tejas-Mk1-V82.blend) · [Rebuild](../../flight/visual/cockpit-09/README.md) · [Windows transfer](../../flight/visual/cockpit-09/WINDOWS.md) · [V81 parent](../cockpit-08/README.md) · [Original DCS views](../dcs-v80-phase7-r3/README.md)

[Open the comparison](review.html#lap/day/game) · [Check grip travel](travel.html) · [Use Studio](../../flight/studio/TOUR.md) · [Capture record](captures.json)

## Review decision

**Follow-up.** Independent review cleared the earlier grip highlight on [V84](../cockpit-12/README.md#review-decision). The notes below describe this historical revision.

**Hold the reverse grip finish.** Independent review of the saved V82 found a conspicuous pale crescent at the cap-to-stem join in the [reverse pair](review.html#reverse/day/two). The [original inspection light](grip-light/lit.webp) reproduces it. [Turning one bounce lamp away](grip-light/noCard.webp) removes it. [C09 colour without shading](grip-light/flat.webp) shows the dark texture underneath. The [three quick tests](grip-light/inspection.json) use the same lens and pose as the reverse view at smaller resolution. The flat closing face catches light differently from the moulded wall. Keep the original comparison intact and check a curved return under the same lamp on the next geometry revision.

The separate control review passed the sampled side and overhead travel, pilot view, side returns and handoff notes. The low views show both lap fittings resting on the cushion. Regular fabric repetition and dark night visibility remain minor concerns. V82 is a reproducible intermediate checkpoint.

## Compare the aircraft

The gallery has 40 pairs from V81 and V82, including the earlier [R3 look-down screenshot](../dcs-v80-phase7-r3/cockpit/05-stick.jpg) as a third source for the seated view. Drag the vertical line in **Split** or **R3 ↔ V82**. **Two-up** shows the whole frame from each Blender aircraft. Press **Z** for a larger view. For offline use keep the adjacent frames and original R3 folders in place.

| Question | Matched views |
| --- | --- |
| What changed at the pilot eye? | [Look down](review.html#lap/day/split) · [Stick](review.html#stick/day/split) · [Down limit](review.html#limitDown/day/two) · [Night](review.html#lap/night/two) |
| Does the grip read in three dimensions? | [Front](review.html#face/day/two) · [Opposite side](review.html#reverse/day/two) · [Underside](review.html#under/day/split) · [Rear collar](review.html#rearBoot/day/two) · [In shade](review.html#softGrip/day/two) |
| Does the stick stay clear? | [Seven poses](review.html#clearance/day/two) · [Opposite angle](review.html#across/day/two) · [Scrub both cameras](travel.html) |
| Do the web ends sit on the seat? | [Seat](review.html#seat/day/split) · [Left fitting](review.html#lowL/day/two) · [Right tab](review.html#lowR/day/two) · [Softer light](review.html#softSeat/day/two) |
| What happens around the edges? | [Left sill](review.html#sillL/day/split) · [Right console](review.html#edgeR/day/two) · [Left skirt](review.html#skirtL/day/two) · [Right skirt](review.html#skirtR/day/two) |
| Is the change visible from outside? | [Canopy](review.html#open/day/split) · [Left side](review.html#parked/day/split) · [Right side](review.html#farSide/day/split) |

Each pair shares the camera, frame, lamps, gesture and grade. The rear and low angles move the eye to see obscured joins. Softer light brings out surface changes without changing the material. At normal night exposure much of the lap and grip disappears into shadow. The day view shows a pronounced regular weave in the cushion. Neither distant exterior shot resolves individual web ends.

## Studio and motion

Open [Centre grip travel](travel.html) in a browser. Pitch has nine stops from full push to full pull. Pull with roll has nine stops on each side, including neutral. The two cameras share the same five moving transforms at each stop. Three paths yield 25 distinct poses because neutral repeats. [Travel record](travel.json).

The Mac launcher offers 34 cameras. The four new ones use art inspection positions. **Vacant seat** uses a wide lens to include the headrest and cushion. For proportions use the seated angle in the Cycles gallery. The browser plate stays still as the browser canvases update. The Blender grip responds to inputs.

| Camera | Browser selection | Cold Blender view |
| --- | --- | --- |
| Centre grip | [Selected](studio/selected-centre-grip.webp) | [Switch face](studio/centre-grip.webp) |
| Stick travel | [Selected](studio/selected-stick-travel.webp) | [Neutral](studio/stick-travel.webp) |
| Lap straps | [Selected](studio/selected-lap-straps.webp) | [Pan and fittings](studio/lap-straps.webp) |
| Vacant seat | [Selected](studio/selected-vacant-seat.webp) | [Full seat](studio/vacant-seat.webp) |

The [browser selections](studio/browser.json) and [Workbench captures](studio/workbench.json) came from separate sessions on the same saved aircraft. The four camera names, lens settings, near clips and eye positions match. Cold Workbench stills show solid shading with textures and unpowered displays. The [browser plate](studio/pilot.off.webp) keeps the established front-panel projection.

## What to look for

- **Grip.** Follow the asymmetric hood from the rounded hat through the narrow shelf over the blue insert, then down the textured palm and thumb rest. A ribbed gaiter meets the lower collar. The plinth and gaiter stay fixed in the preview.
- **Vacant seat.** Compare the scooped pan and side bolsters with the loose web ends, dark round lap fitting and striped loop. Look at where the fittings rest on the fabric. The shoulder anchors continue from V81. The lower drape is a new illustration.
- **Side edges.** Check the returns under both banks and the dark edge where upholstery meets the console. The instrument panel, throttle and footwells are inherited.
- **Travel.** Watch the lower collar against the gaiter, the handgrip against the centre display and the underside against the striped loop. A narrow gap in one picture can disappear in another projection. Inspect more than one pose.

## Reference limits

The [IAF shoulder and grip footage](https://www.youtube.com/watch?v=J8nTa081Ot8&t=32s) at 00:32.8 and [00:54.8](https://www.youtube.com/watch?v=J8nTa081Ot8&t=54s) shows a shoulder fitting and broad upper grip. The glove hides the lower outline. The [Frontlines view at 03:26](https://www.youtube.com/watch?v=aneh4XkzOgY&t=206s) helps separate the raised face, thumb area and adjacent trim. Lens, aircraft fit and control position are uncertain.

The [2019 vacant seat photograph](https://x.com/delhidefence/status/1088737396886302725) is useful for the dark fabric, loose webbing, round fitting, short visible markings and striped loop. The original date, aircraft and exact fit are unknown. The photograph supports the general arrangement. Web paths, folds, fastening details, small face marks and colours remain artistic choices. The [local reference index](../../../References/Cockpit-19/README.md) records provenance and limits. No reference photograph is a model texture.

The [R3 down view](../dcs-v80-phase7-r3/cockpit/05-stick.jpg) is an actual game image of the **earlier** cockpit. Its seated framing was estimated from the instrument display corners. Use the same corners to judge the alignment before comparing controls. Camera field, eye offset, lens, lighting, reflections and pose can differ. Detail cameras deliberately move the eye for inspection.

## What the saved checks cover

The [reopen record](manifest.json) identifies V82 by SHA-256 `b38bb963119a77ff51ad691a08cd0f0469d582611ef7b1998bacd4862a21bfcf`. Its parent is the released V81. The 22 replaced objects contain 70,342 evaluated triangles, up from 22,750. The evaluated mesh sum across the whole authoring scene rose from 1,082,351 to 1,129,943. The figures include objects that can be hidden. Export and runtime costs are unknown.

- 775 scene objects and 32 actions remain. The audit compares the parent hierarchy, protected meshes, material graphs, existing packed image bytes, camera anchors and sampled transforms. The separate [motion record](motion.json) compares the authored timeline with V80 across all 673 frames.
- The replacement meshes have 85 connected solids across six inspected groups. The audit checks mesh and UV triangle area, local surface crossings, swatch positions and smoothing on the reopened copy. Separate shells overlap by design at contacts.
- A 15 × 15 grid sampled centre-control poses against nearby surfaces. At the sampled poses, only the lower stem and collar meet the fixed gaiter. The throttle check samples 111 positions. A separate local run exercises 33 R3 input cases against the Studio preview.
- The two 2048 × 2048 maps use 31 padded swatches. The red surface channel carries scalar height. Read the [material table](../../flight/visual/cockpit-09/WINDOWS.md#keep-the-two-material-layouts-distinct) before transferring them.

Checks identify what moved and which data survived. They cannot establish reference fidelity or continuous clearance. Windows conversion, viewer and DCS captures, independent pedal motion, runtime cost and a player-flown circuit remain open.
