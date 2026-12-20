# Mac visual 27 · Right surround

[Open the aircraft](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r27/Tejas-Mk1-visual-r27.blend) · [See the sunlit square](review.html#sun/pair/marks) · [Inspect both versions](review.html#rim/change) · [From the seat](review.html#forward/27) · [Previous display artwork](../mac-visual-r26/cards.html#373)

**Keep the narrow striped surround as a visual choice.** The small square beside the upper-right instrument now reads as a dark divided face surrounded by oblique yellow and dark paint. It recedes into shadow at low light. Two pairs of pale shapes suggest indistinct marks in the small lower square and on the strip under the instrument. They are not readable lettering. The left side is unchanged.

## Evidence

| Local comparison | Visible cue |
| --- | --- |
| [Sunlight](review.html#sun/pair/marks) · [IAF at LIMA, 03:05.5](https://www.youtube.com/watch?v=osG6GuHuBPg&t=185s) | The bright centre is divided and a diagonal border appears around it. The four areas reflect direct light. Their colour is uncertain. |
| [Shadow](review.html#shade/pair/marks) · [03:08.5](https://www.youtube.com/watch?v=osG6GuHuBPg&t=188s) | The face darkens. Some striping is visible on the side and at the bottom. |
| [Offset](review.html#turn/pair/marks) · [03:18](https://www.youtube.com/watch?v=osG6GuHuBPg&t=198s) | The small lower square and area below the upper display show subdued pale patches. The real strip appears deeper in this view. |
| [LIMA A2](review.html#A2/pair/marks) and [A3](review.html#A3/pair/marks) | [03:07.5](https://www.youtube.com/watch?v=osG6GuHuBPg&t=187s) and [03:36](https://www.youtube.com/watch?v=osG6GuHuBPg&t=216s) show the surround in the wider panel. All five LIMA images are from one recording. |
| [Earlier installation](review.html#rim/pair/marks) · [Frontlines, 03:26](https://www.youtube.com/watch?v=aneh4XkzOgY&t=206s) | The clearest independent view of the lower diagonal band. [Wider crop](review.html#front/pair/marks) shows stronger overlap between the keypad and the upper-right face. There is a strong blue cast. |
| [Published photograph](review.html#photo/pair) · [Delhi Defence Review](https://x.com/delhidefence/status/1088737396886302725) | A reddish divided centre, a darker lower face and detail below the upper display. Aircraft identity and configuration are uncertain. |
| [Exhibition](review.html#show/pair) · [NationalDefence at 00:15](https://www.youtube.com/watch?v=vUg3YhoVOjs&t=15s) | The demonstration panel has a plainer red square, dark lower square and much less detail along the shelf. |

For the border I gave more weight to the installed views. The subdued reddish centre, spacing, count of diagonal repeats and precise pale shapes are estimates. These images cannot establish the exact equipment revision of a later FOC aircraft. The left-hand detail appears in different positions in the available examples. It stays open.

## How the change was made

I drew an [original colour sheet](../../flight/visual/r27/marks.js) in code. The [Blender edit](../../flight/visual/r27/pass_art.py) began with [26](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r26/Tejas-Mk1-visual-r26.blend). It assigns that colour sheet to four octagonal front faces of the existing right surround, using one new UV layer and a dedicated material. It adds no geometry or emission. No hand edits were made to the scene. The [study](study.json) classifies this mesh as changed because the mesh record includes face material indices. The vertex coordinates, face connectivity and corner normals match their earlier values.

The [selected copy](reopen.json) has 627 objects, 46 packed images and 32 actions. [Paint checks](paint-check.json) verify which faces use the sheet, the four UV rectangles, original geometry and retention of all 45 prior images. [Seven display selections](display-check.json) and [leg indications](link-check.json) were repeated across the full 673-frame timeline. The [26 card player](../mac-visual-r26/cards.html) still applies to the unaltered display artwork. This surface has no click behaviour or connection to DCS.

The repeat also covers [248 canopy samples](canopy-check.json), [218 brake poses and four temporary combinations](motion-check.json), [620 rear poses](wing-check.json), and the [clean](surface-check.json) and [two-tank](tank-check.json) gear checks at 491 poses each. Hidden areas, subframes and realistic timing remain separate review questions.

## Camera and player

The [comparison record](captures.json) contains 15 unique render pairs and 17 comparisons. Two contextual views reuse the oblique render. The close crops are enlarged for appearance only. The three wider reference matches carry over the 26 perspective estimates. The photo picks and common model picks were selected by eye. Camera direction, exposure and framing differ. The [offline player check](viewer-check.json) exercised both display widths, nine reference crops, separate pin positions, full-frame controls, steps and wipes. Original source frames remain local.

## Independent review

Euclid checked all 15 pairs, nine source crops, the model, parent, reopened artwork and 30 packaged images. The border was legible in daylight and shadow and stayed small from the seat and both offsets. The reviewer found no obvious opposite-side change. The two pale pairs can look like crisp equals signs up close. Their exact treatment remains provisional. The visual review passed by 02:29 IST on 20 December.
