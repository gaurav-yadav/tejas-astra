# C09 · Seat, centre grip and clearances

[Full V82 aircraft](../../art/Tejas-Mk1/Tejas-Mk1-V82.blend) · [Rebuild](../../flight/visual/cockpit-09/README.md) · [Windows transfer](../../flight/visual/cockpit-09/WINDOWS.md) · [V81 parent](../cockpit-08/README.md) · [Original DCS views](../dcs-v80-phase7-r3/README.md)

**Branch checkpoint** · Saved aircraft, [Studio](../../flight/studio/TOUR.md) and [paired travel viewer](travel.html). The high-resolution Cycles comparison is in progress. The game module remains R3.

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
