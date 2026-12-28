
# H01 · Visual review

[Start with the keys](review.html#panel/light-test/surface/caps) · [Compare the illuminated legends](review.html#panel/light-test/zones/text) · [Check the seat](review.html#pilot/dark/low) · [Sources and decisions](README.md)

**Recommendation.** Use the low crown, the three distinct key shapes and the dark gaps around them as the working direction. Prefer Night for the seated presentation. Keep Dim for low-light inspection and the amber lamp for a separate check. The user selected [H01](https://github.com/gaurav-yadav/tejas-astra/blob/b2aadf53ec62604c36fd749a8816184ac1500183/Tejas-Mk1.blend) for the 20 December milestone. The [root reopen record](reopen.json) verifies the promoted file. DCS validation remains open.

## Proportions in the front view

The [DELOPT photograph](https://www.delopt.co.in/wp-content/uploads/2022/10/up-front-control-panel.jpg) is close to frontal. The [paired view](review.html#panel/used/source-D3) uses the same photograph. I estimated the spacing between key centres from the span of eight intervals across the top row and six down the left column. I used the horizontal spacing for widths and the vertical spacing for heights. This provides a scale common to the images without inferring the physical size of the hardware.

| Image-space comparison | DELOPT | H01 | Interpretation |
|---|---:|---:|---|
| Top-row span divided by left-column span | ~1.33 | ~1.34 | Very similar grid proportions. The difference is too small to justify a change. |
| Visible LCD width in key spacings | ~4.1 | ~4.3 | The model window appears slightly wider. |
| Visible LCD height in key spacings | ~4.1 | ~4.3 | A little taller too. The dark inner returns make the glass boundary uncertain. |
| Last key row to red dial centre in key spacings | ~1.4 | ~1.8 | More of the lower row is exposed on the model. This is sensitive to the overhang, camera height and dial projection. |

I read the front photograph in the 671 × 610 crop beginning at pixel (160, 76). Approximate centres for SP, the upper-right key and the bottom-left arrow were (78, 86), (585, 85) and (76, 467). The dark window extended roughly from (262, 149) to (524, 407). The red dial centre was around y = 554. On the 776 × 718 half-size H01 front render, the corresponding centres were about (119, 102), (659, 102) and (119, 504), with glass from (306, 161) to (595, 446) and a dial centre near y = 622.

These are rounded readings of visible features. Changing a dark glass boundary by a few pixels changes the estimate. There is no camera calibration, verified lens distortion model or identified part revision. The [flight crop](review.html#stem/used/source-Fk) shows a more exposed lower row than the face-on product photo. The [other oblique view](review.html#panel/used/source-Early) has different right-column markings. I would keep the current layout for review and check the opening and lower ledge against a straight-on installed photo before moving them.

## Lighting and handling

| Check | What I saw | Remaining question |
|---|---|---|
| [Key geometry in clay](review.html#keys/clay/used) and [profile A/B](review.html#studyprofile/Aclay/Bclay) | The lower profile catches a thin line along the rolled edge. The round VAL and square 0 remain distinct at an angle. The triangular key has a separate arrow insert. | The supplier photo does not resolve the exact height, cap composition or internal optical path. |
| [Daylight](review.html#panel/light-test/levels/caps) | A pale legend survives with the lights off. A faint glow follows the stroke under the bright preset. Contact polish and small scratches are most apparent at an angle. | The lit product photograph has brighter rims and more saturated green. Capture exposure and colour grading differ. |
| [Letters and numerals](review.html#panel/light-test/zones/text) | The printed groups and key legends remain visually distinct. The numeral cap body stays dark. | Independent dimming groups are an art choice. The exact light distribution is unknown. |
| [Lens and pointer](review.html#panel/light-test/zones/lamp) | Light appears through the amber window. The dark rim stays visible around it. | The strong amber accent is distracting during normal viewing. The check is a separate state. |
| [Seat at night](review.html#pilot/dark/low) | The main legends remain distinguishable. Small alphabet groups fade in Dim. Night gives the main display and key labels more contrast. | The smallest markings are marginal even at the recorded seat. A different field of view, downsampling or display exposure can change that impression. |
| [Backlight at the seat](review.html#pilot/dark/black) and [on the caps](review.html#keys/dark/black) | The unlit surface retains faint lettering and an edge highlight. Switching on the backlight makes the symbols stand out against the faces. The illumination also picks out the small leaders beside the [right display](review.html#bFace/dark/black). | Ambient illumination is an artist’s choice. The paired views isolate emission, with both frames under the same low light. |
| [Bezel marks](review.html#bezel/print/black) | The CON strip and the thin leaders brighten while the neighbouring square key faces remain dark. The [BRT legend](review.html#bRight/print/black) changes while the fluted wheel above it remains unlit. [With the screen unlit](review.html#glass/off) the glass still catches a broad reflection. | The exact choice of which marks emit is provisional. No real night panel image isolates these sources. |
| [Display cover](review.html#glass/used) | A broad reflection reduces the contrast of the left display near the upper edge. The brighter group outlines can compete with the key edges. | Check glare and lettering again under representative game lighting before keeping these strengths. |

The first independent review favoured A. An intermediate review led to slimmer strokes, revised glass, more ambient fill at night and clearer lower lettering. Another reviewer examined the saved H01 daytime and night images. A separate follow-up examined the complete full-resolution night series, including the isolated lights and the pilot view at both levels. Neither found a blocking visual problem in the sampled cockpit views. The small lettering, reflection and amber accent remain visible limitations.

### What was tested

- In an offline reopen of the saved file, I traced the six output sockets on **H01 • Cockpit illumination** to 24 material graphs assigned to render-enabled objects. The saved values match the day preset. [The control table](../../flight/visual/hardware-h01/README.md#study-controls) gives the relative values.
- I compared the original 1552 × 1436 night PNGs before WebP encoding. All the night shots of the panel share the same camera, exposure, ambient light, seed and sample limit. Comparing **Keys only** with **All dark**, every one of the 38 key regions showed a change. All pixels with a change above 32 levels in any 8-bit channel fell within those regions. This is a threshold for finding stray bright pixels in these images.
- Comparing **Lamp test** with **Night**, all changes above 16 levels fell inside a 112 × 112 crop around the amber lens. The fixed letters, key faces and screen showed no similarly large change outside it in the full-panel view. At higher magnification, the [indicator close-up](review.html#grip/check/dark) picks up a faint warm reflection under the ledge. The [knob view](review.html#dial/check/dark) and [lower bank](review.html#stem/check/dark) also have night pairs taken with unchanged ambient lighting. Small differences can come from indirect light, sampling or denoising.
- These checks apply only to the submitted RGB preview. They establish neither luminance nor spectral compatibility, a view through goggles or how a DCS renderer would reproduce the materials.

## Secondary exterior samples

The [access panel](review.html#plate/used/source-V08) has a broad taper and a lower fastener row closer to the [runway reference](https://www.youtube.com/watch?v=og2wUpurALo&t=34s) than the smaller r45 panel. The [context view](review.html#nose/used/original) keeps it visually subordinate. At [close range](review.html#rivet/used/clean), several pale chipped rings are more visible than the soft dots in the photo. The shoulder hides more of the upper edge on the model.

The [rear metal study](review.html#metal/used/source-V09) shows a cool collar, dark folds and local sheet variation. The [grazing view](review.html#lip/used/clean) brings out a repeated rectangular pattern and dark seams which are less prominent in [the film](https://www.youtube.com/watch?v=og2wUpurALo&t=39s). The highlight crosses the far side of the [rim](review.html#aft/used/original) cleanly. These are appearance choices within the inherited outline.

The exterior reviewer checked seven H01 captures from the same saved file and found no disruptive artifact at normal viewing distance. If selected later, soften the most conspicuous chips and repeated small marks. The original photos are soft and have a strong colour cast. Neither fastener dimensions nor sheet counts can be settled from them.

## Rebuild and reopen

H01 was built from a saved r45 copy by script. The source and study hashes are in the [notes](README.md#provenance). Each was reopened in a new background Blender 5.1.1 process. The comparison retained the 640 original object transforms, original camera and lighting setup, timeline and 32 actions. The three existing display sequences remain assigned to their respective surfaces. Ten superseded objects are hidden in the study. The original material slots, geometry and UVs changed locally where the new artwork and components required it.

I regenerated all 15 authoring masks into a fresh scratch directory. All 15 matched their source files byte for byte on this Mac. Fourteen are packed into the chosen H01 file in addition to the 48 original packed images. The first display-frame mask belongs to the earlier trials.

I replayed the build from the r45 source into two fresh scratch files and compared the result with the saved H01. The two Blender files and raw mesh digests differ. Sorting the vertex pairs of each edge showed identical edge sets for all 32 new meshes. The differences were confined to edge storage order in the compared mesh fields. Coordinates, face vertex order, smooth flags, corner normals, material indices and UV data matched. The frame, action, visibility, screen, lighting and packing checks also agreed. I repeated this comparison on the chart revision using the updated authoring images. The 62 packed images matched and the only geometry difference was again the order of edges.

## Centre display chart

In the [first H01 set](https://github.com/gaurav-yadav/tejas-astra/tree/6931f51e7d244bb06d86af4b10dbdf265c6a5204/production/evidence/hardware-h01), the first T in TEST touched the CTR box and the lower ramp crowded LOW on the optional chart. I moved the boxed identifier to the left and raised the two lower corner marks. This kept the captions over their corresponding keys. No other test chart changed. The [full film option](review.html#pilot/wide/used) still removes the calibration border.

The saved chart revision retained the same object states, mesh digests, UVs, material assignments, original screens, actions, scene lighting and timeline. Only `test-centre.png` changed among the 62 packed images. I kept the unused nine-key trial atlas packed through the extra save. All six controls still reach the same 24 material graphs.

An independent reviewer checked the [centre view](review.html#bLow/used/original) and the [pilot view by day](review.html#pilot/used/original) and [by night](review.html#pilot/dark/black). The gap between CTR and TEST was visible with no new obstruction of the physical keys. The grip limits inspection of the lower corners in these views. The [new close-up](review.html#chart/used/original) places a short lens between the panel and grip. It exaggerates projection and shows both lower corners. Compare the [fixed marks with their backlight off and on](review.html#chart/print/black) before [turning on the screen](review.html#chart/dark/print).

The reviewer then checked both lower corners in the four new H01 frames. The LOW and RGB captions are now clear of the corner marks. A reflection crosses MID in daylight without covering the word. All five square key faces stay dark as the fixed lines and the two corner inserts light up. These pictures establish what the study renders. The actual Mk1 lighting pattern here remains uncertain.

## Review package

The [capture manifest](study.json) identifies the source of each render. The original 158-frame set is preserved at the first checkpoint. The new set contains 33 r45 views paired with H01, 110 H01 images across all lighting and surface choices, and ten images for each of the two earlier profiles in five additional views. For the chart revision I recaptured 22 images across six camera angles and added the lower centre angle. The other 84 H01 renders are from the earlier saved file and retain its hash. Cycles rendered at 1552 pixels wide on frame 1 with a 25-sample limit. The viewer uses full-size WebP copies at quality 96. I checked their decoded dimensions and hashes against the original captures.

I tested the offline viewer in Chrome at widths from 320 to 1490 pixels. All 163 images across 38 viewpoints opened, as did the 22 local reference crops and 16 pairs of annotated views. The automatic comparison choice worked in 26 low-light cases. I checked the left and right source identifiers on nine comparison links. I also checked all 21 combinations of panel crop and four-way comparison. With the photo library absent, the local renders and lighting tests still worked, and the photo card offered the publisher link. There were no automatic web requests during these checks.
