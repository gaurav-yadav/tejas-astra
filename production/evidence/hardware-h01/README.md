# Tejas Mk1 · H01 cockpit hardware

[Open the comparison locally](review.html#panel/used/original) · [Key shapes](review.html#panel/light-test/surface/caps) · [Lighting tests](review.html#panel/light-test/levels/caps) · [Working aircraft](../../../Tejas-Mk1.blend) · [Reopen check](reopen.json) · [Visual checks](QA.md) · [How it was made](../../flight/visual/hardware-h01/README.md)

**Selected for main.** H01 uses shallow crowns, three distinct cap shapes and separate illumination for the key legends. The real panel is recognisable by the way those shapes fit together. The parts most worth judging in the render are the clearance around a cap, the small highlight at its edge and what remains readable when the cockpit lights are dimmed.

The [root aircraft](../../../Tejas-Mk1.blend) matches the [reviewed H01 chart revision](https://github.com/gaurav-yadav/tejas-astra/blob/ab28925ea51f6b15cdb1405a0b88cf677cc99fc9/production/evidence/hardware-h01/Tejas-Mk1-hardware-h01.blend). H01 branched from [r45](https://github.com/gaurav-yadav/tejas-astra/blob/7c5f028fcdb93625bd0c1e638cced18bea993146/Tejas-Mk1.blend). The [T01 finish study](../texture-t01/README.md) remains separate. See [progress](../../PROGRESS.md) for production and simulator status.

| [r45 daylight](frames/panel.original.webp) | [H01 daylight](frames/panel.used.webp) | [H01 night](frames/panel.dark.webp) |
|---|---|---|
| ![Earlier key faces and surrounds](frames/panel.original.webp) | ![Selected H01 face and dials](frames/panel.used.webp) | ![Legends and LCD under low ambient light](frames/panel.dark.webp) |

[![Control head and three main displays seen from the saved pilot position](frames/pilot.used.webp)](frames/pilot.used.webp)

## Start here

| Question | Comparison |
|---|---|
| Do the controls look like the manufacturer's panel? | [DELOPT and H01 with landmarks](review.html#panel/used/source-D3) · [r45 before](frames/panel.original.webp) · [H01 day](frames/panel.used.webp) · [H01 night](frames/panel.dark.webp) |
| How closely do the proportions match? | [Photo estimates and limits](QA.md#proportions-in-the-front-view) · [Alternate face](review.html#panel/used/source-Sheet) · [Illuminated bench photo](review.html#panel/dark/source-Bench) |
| Which key profile reads better? | [A versus B in clay](review.html#studyprofile/Aclay/Bclay) · [Chosen face and letter treatment](review.html#keys/used/original) |
| What glows? | [Day and night](review.html#panel/light-test/levels) · [Digits and fixed letters](review.html#panel/light-test/zones/text) · [LCD edge](review.html#panel/light-test/zones/rim) · [Amber lens](review.html#panel/light-test/zones/lamp) |
| How did the display controls change? | [Early A and B](review.html#studybezel/Aclean/Bclean) · [Revised upper left](review.html#bezel/used/original) · [Projecting BRT knob](review.html#bRight/used/source-C) |
| Does the model still work at seat distance? | [Eye point](review.html#pilot/used/original) · [Dimmed](review.html#pilot/low/dark) · [Original test film framing](review.html#pilot/wide/used) |
| Can I isolate the lighting from the shape? | [Nine keys, backlight off and on](review.html#keys/dark/black) · [From the seat](review.html#pilot/dark/black) · [Right display](review.html#bFace/dark/black) · [Indicator alone changes](review.html#grip/check/dark) |
| What stays dark on a display surround? | [CON and leader marks](review.html#bezel/print/black) · [BRT label](review.html#bRight/print/black) · [Glass and screen](review.html#glass/dark/black) · [Daylight reflection](review.html#glass/off) |
| Do the display keys still stand out at an angle? | [Grazing light](review.html#rake/used/original) · [Cover reflection](review.html#glint/used/original) · [Right](review.html#bFace/used/original) · [Centre](review.html#bLow/used/original) · [Lower edge](review.html#bBottom/used/original) |
| What does the stick hide? | [Centre display and grip](review.html#bLow/used/original) · [Lower centre inspection](review.html#chart/used/original) · [Fixed marks against the dark keys](review.html#chart/print/black) |
| How did the two exterior samples change? | [Starboard access panel](review.html#plate/used/original) · [Rear sheet metal](review.html#metal/used/original) |

Open `review.html` from a local checkout. **Light test** compares four actual renders at the same crop. Use **Inspect** to switch between the full face, three cap shapes, two-line labels, arrows, screen edge, dials and indicator. Switch between **Finish**, **Day to night** and **Light zones** to keep the selected detail in view. Select any image to open the full shot.

For two-way inspection, **Compare** places the current render on the right. Choose the left render below it and drag the divider. Use **C** for comparison, **F** for a larger view, **R** for the reference and the arrow keys for adjacent views. The ↗ beside the image opens the full-size frame. The reference card reads the existing local library when available. A clone without the library keeps the comparison renders and links to the original publishers. The viewer makes no automatic internet requests.

## Why the buttons differ

| [Rolled caps in daylight](review.html#keys/used/original) | [The same caps at night](review.html#keys/dark/used) |
|---|---|
| ![Round VAL, square zero, and the arrow key in their individual wells](frames/keys.used.webp) | ![Key lettering and fixed markings under low ambient light](frames/keys.dark.webp) |

**The evidence for the centre panel is particularly good.** [DELOPT's company history](https://www.delopt.co.in/about-us/) ties its multifunction up-front control panel to the LCA Tejas programme. Its [product description](https://www.delopt.co.in/avionics-solutions-lca-tejas-aircraft-solution-cockpit-display-vme-i-o-card/) identifies illuminated programmable keys and a colour LCD intended for day and night use. The [front photograph](https://www.delopt.co.in/wp-content/uploads/2022/10/up-front-control-panel.jpg) supports a visual count of 38 faces, arranged in groups around a dark window. The [flight frame at 03:26](https://www.youtube.com/watch?v=aneh4XkzOgY&t=206s) supports the family resemblance in an installed cockpit. Indexed copies of CEMILAC’s 2019 type approval compendium list two Deepti Electronics panel entries, [1601 on page 20](https://www.drdo.gov.in/drdo/sites/default/files/inline-files/TA_Compendium_New-23.09.2019.pdf#page=20) and [1880 on page 23](https://www.drdo.gov.in/drdo/sites/default/files/inline-files/TA_Compendium_New-23.09.2019.pdf#page=23). Neither entry establishes which face is visible in the photograph or which revision flew in a particular aircraft. The original PDF addresses have returned errors. The page and approval numbers are included for lookup.

| Part | Observed cue | H01 interpretation and limits |
|---|---|---|
| Key array | Rounded-square numeric and function keys, round selection keys and four triangular arrows in the supplier photograph. | 21 rounded squares, 13 round faces and four arrows. Each has a dark well, a rolled edge, a satin face and a separate legend mask. Height, mould construction and exact pigment are artistic estimates. Small text is a visual reading of the image. |
| Lightplate | Thin pale group outlines, small alphabet groups and a lower caption strip. | The fixed printing stays with the plate. It can light separately from the caps. There is no proof of that exact electrical grouping on a real installation. |
| Central LCD | The product photo shows a dark inset and a luminous text page. | A continuous recessed mask wraps the existing test menu. The text is project demonstration artwork. The photograph cannot establish glass thickness, coating or reflectance values. |
| Lower row | [The moving view at 03:28](https://www.youtube.com/watch?v=aneh4XkzOgY&t=208s) shows two short dark controls, a red-topped item, two larger dark knobs and a separate end element. | A pair of dark stems, three indexed fluted dials, bushings and an amber lens. The stems, tick positions, grip texture, pointer angles and lens grid are proposals. There is no inferred travel or operating state. |
| Display perimeters | [Frontlines left](https://www.youtube.com/watch?v=aneh4XkzOgY&t=206s) and [IAF right at LIMA](https://www.youtube.com/watch?v=osG6GuHuBPg&t=187s) show different round and square control families, a stepped frame and a projecting upper knob. | Five square keys across each horizontal edge and four round keys down each side. The upper corners have a narrow + / CON / − insert and a fluted BRT knob. The shallow optical flange clears the label from the review angle. Lower labels stay open. |
| Surround and auxiliary windows | [Udayblr's cockpit exhibit](https://commons.wikimedia.org/wiki/File:Tejas_Cockpit_image_1.jpg) shows ear fixings and lower corner inserts. The flight view shows the divided windows over the left display. | Separate slotted fittings, split windows and two vertical strips with smaller caps. Their captions, individual illumination and precise hardware remain unverified. The small adjacent windows are deliberately quiet. |

| [Display corner by day](review.html#bezel/used/source-Flx) | [Printed marks at night](review.html#bezel/print/black) |
|---|---|
| ![Display corner with slotted fixing and contrast insert](frames/bezel.used.webp) | ![Contrast insert and line marks light on the frame while the screen is off](frames/bezel.print.webp) |

The small plus and minus signs and BRT marking are clearer in [Arunachaleswaran et al., figure 2, page 3](https://conference.ptu.ac.in/CNRE21/59.pdf#page=3). The paper does not establish an exact Mk1 production installation. [The 2016 exhibit of three display units](https://commons.wikimedia.org/wiki/File:Tejas_MFD_1.jpg) includes naval signage and taller outer units. The square centre unit informed the shapes only where other views corroborate them. H01 keeps the project’s three square screen planes. The centre surround is the least certain of the three.

## Which face did we choose?

The [current manufacturer face](review.html#panel/used/source-D3) governs this test. It shows marked controls to the right of the LCD. The [installed controls](review.html#stem/used/source-Fk) support a red centre control and a distinct circular element at the right. The three observations below help separate what is visible from what changes across examples.

- **Illumination.** The [DELOPT test equipment page](https://www.delopt.co.in/test-automation/) identifies the instrument on the [bench](https://www.delopt.co.in/wp-content/uploads/2022/10/MF-UFCP-Test-Rig.jpg). The [enlarged crop](review.html#panel/dark/source-Bench) shows green legends on dark keys and multiple colours on the LCD. The panel occupies only 130 × 127 source pixels. It illustrates separation of the light sources. It cannot determine night brightness or match an installed aircraft.
- **Key legends.** A [reposted MFUFCP sheet](https://pbs.twimg.com/media/Ev7VXfkWgAAXrdJ.jpg) describes 38 fixed-legend keys with variable day/night illumination, three rotary adjusters and a separate lamp. Fixed lettering can coexist with programmable controls. That supports drawing the key names on the caps and using a separate display texture. It does not establish the mechanical design of each switch. The original publication, part number and date of this sheet were not recovered.
- **Variant difference.** The same sheet describes a monochrome LCD. [DELOPT’s current description](https://www.delopt.co.in/avionics-solutions-lca-tejas-aircraft-solution-cockpit-display-vme-i-o-card/) says colour. The [alternate face](review.html#panel/used/source-Sheet) and [related oblique photo](review.html#panel/used/source-Early) both lack several visible right-column legends. Both are from [one Strategic Frontier post](https://x.com/strategicfront/status/1368765938586296325). Reflections could obscure faint marks. There is no basis to assign either face to a particular airframe. H01’s green test menu is a choice of artwork.

## Daylight, dim light and night vision

[DRDO's LCA overview, page 22](https://drdo.gov.in/drdo/sites/default/files/schemes_services/DRDO-Product-for-Export-2021_web.pdf#page=22) describes cockpit compatibility with generation-three night vision goggles. The statement applies to the cockpit. It does not identify the filter stack, colour, spectrum, dimming curve or behaviour of any individual key. A green RGB render cannot verify compatibility. [Korry’s overview of night-vision filters](https://www.korryelectronics.com/Products/OpticalProducts) explains why. A key legend, indicator or display can emit infrared light that interferes with goggles even when its visible colour looks right. The comparison therefore shows ordinary daylight and low-light views. It makes no prediction about the image through goggles.

H01 uses six visual controls for the legends, lightplate, centre LCD, other screens, bezel marks and indicator. Daylight retains visible paint when emission is zero. Under the same low ambient light, the night, dim and isolated states alter only the selected sources. The indicator preview is a material test. [Korry’s description of lighting zones](https://korryelectronics.com/Products/ControlProducts) and [Aeromaoz's illustrated knob families](https://aeromaoz.com/product/knobs/) are analogies for the artwork. Neither establishes a supplier link to this aircraft.

Look closely at the [daylight comparison](review.html#panel/lit/off). The letters keep a pale body colour when switched off. A tight luminous edge follows the letter strokes when lit. The dark sleeve behind each key stays dark. The separate [lower dials](review.html#stem/used) carry narrow index marks. One [amber window](review.html#panel/check/dark) lights from behind its cover. All of this is a visual interpretation of the available views. The manufacturer photograph is already illuminated, so its unlit pigment and the amount of light spreading through the key edges remain open. Wear is concentrated on contact areas. No rust was added to the moulded caps.

The [Su-30MKI cockpit comparison](https://www.ajaishukla.com/2012/01/samtel-poised-to-take-off-with-air.html), the [community Su-30MK previews](https://forum.dcs.world/topic/247098-dcs-su-30mk-mod/page/54/) and [Charvi94’s Hornet treatment](https://files.digitalcombatsimulator.com/en/files/3307484/) informed visual familiarity, dark surrounds and the balance between wear and readability. The shapes were built for this scene. No other module's meshes, textures, cockpit code or screenshots are included.

At the [pilot’s seat](review.html#pilot/dark/low), **Night** is the preferred presentation. In the full-resolution dim view, the main legends are still recognisable, while the small alphabet groups and fine display marks are difficult to read. The [matched lower-row test](review.html#panel/light-test/zones/lamp) shows how much attention the orange lamp attracts. It stays off in normal presentations.

| [Indicator off](frames/grip.dark.webp) | [Indicator check](review.html#grip/check/dark) |
|---|---|
| ![Two dial pointers and a dark amber window](frames/grip.dark.webp) | ![Light through the amber grid without changing the dial lighting](frames/grip.check.webp) |

## What remains provisional

- In the [installed comparison](review.html#pilot/used/source-F), the stick obscures more of the lower centre area in flight footage than in the r45 camera. The shot has a different angle and crop. The discrepancy cannot establish a mounting error. The [two short controls](review.html#stem/used/source-Fk) are also poorly resolved in flight.
- The new test border and edge identifiers are synthetic alignment artwork. The three existing moving films remain packed. **Full film** restores their original extent. No controls are wired to an aircraft system or to DCS.
- The first independent review favoured the shallower crown. A later check prompted slimmer strokes, less diffuse glass, brighter low-ambient fill and clearer lower labels. The final cockpit reviewer still saw a broad reflection crossing the left display, small marks losing contrast in the dim seat preview and bright outlines competing with some keys. Check [glass](review.html#glass/used), [dim seat](review.html#pilot/low) and [nine keys](review.html#keys/used) before tuning these values further.
- Only the starboard access-panel area below the shoulder and the rear metal were sampled outside. [V08 at 00:34](https://www.youtube.com/watch?v=og2wUpurALo&t=34s) supplied the tapered outline and witness marks. The model shoulder hides more of the upper edge. The 23 painted heads are artist placements. [V09 at 00:39](https://www.youtube.com/watch?v=og2wUpurALo&t=39s) and [V10 at 00:41](https://www.youtube.com/watch?v=og2wUpurALo&t=41s) show a brighter collar, darker returns and varied sheet tones. The 20 model sectors and ten larger returns are inherited approximations. The moving footage has a strong colour cast.
- H01 is a dense source study. Its 32 new visible mesh objects total 539,548 base triangles across all four samples, before any future optimisation. Repeated wells, flutes and tiny fixings account for much of that cost. Preserve the silhouettes and bake small features if this direction is accepted for later production. No game-performance, optical or export validation has occurred.

## Provenance

The source aircraft has SHA-256 `4ecc6ab7d798943d5d62cf6757e0e5c3bbd5b6f4d576543ca705380c385a9d67`. The [working file](../../../Tejas-Mk1.blend) has SHA-256 `7b16ab70783ee5f54790ff20eb01d1c75f73c2b6cc6a066f69d8203a557de39d`. Both were opened in separate background Blender processes. The 32 actions, timeline, all 48 original packed images, existing screen assignments and original object transforms match on reopen. All 14 newly packed images match their authored files. Original visibility, local topology, material and UV changes are listed in the audit. Those checks establish provenance and edit scope. Visual judgement remains separate.

The [capture manifest](study.json) records the Blender source hashes, camera and lighting recipes, raw and compressed image hashes and the reopen audit. Cameras, exposure and sampling match within each comparison. Night views share a different ambient rig. The pilot view uses the recorded r45 eye point. Macro views are deliberately closer. Photographs are cropped independently and have different perspective, reflections and lighting. Their markers identify features and are unsuitable for dimensional measurement.

The [first H01 checkpoint](https://github.com/gaurav-yadav/tejas-astra/tree/6931f51e7d244bb06d86af4b10dbdf265c6a5204/production/evidence/hardware-h01) has Blender SHA-256 `00ea3000b8396e4e5016e9da8f5daa5e4967c1758f0adb0322b18bff374427c1`. One optional centre display graphic changed after that review. The footer identifies the source of each render. The [chart revision](QA.md#centre-display-chart) covers the six affected cockpit angles and a new inspection view. Other images stay attributed to their original sources.

The [source register](../../../References/Cockpit-19/README.md) records the aircraft, exhibits and variant limits. The local viewer crops and labels the available source images without altering them. The [2016 cockpit](https://commons.wikimedia.org/wiki/File:Tejas_Cockpit_image_1.jpg) and [display exhibit](https://commons.wikimedia.org/wiki/File:Tejas_MFD_1.jpg) photographs are by Udayblr under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Their local crop presentations retain that licence.
