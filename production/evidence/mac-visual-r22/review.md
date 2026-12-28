# Centre grip · Mac visual 22

[Open 22](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r22/Tejas-Mk1-visual-r22.blend) · [Reference and two versions](review.html#F/three/marks) · [Face wipe](review.html#close/wipe) · [From the seat](review.html#seat/change) · [Motion record](../../flight/MAC_MOTION.md)

**Keep the rounded face.** The circular stack on 21 breaks up the broad moulded surface visible in the clearest frame. The lower profile on 22 leaves more of that surface visible. The small dark border still separates the pad from the crown. At normal viewing distance the revision is deliberately quiet.

## What the sources show

The [research entry](../../flight/cockpit/RESEARCH.md#grip-face--20-december-2026) records the source limits. Select a reference image in the local viewer to inspect its full context. The original media stay local. Public links are provided for machines without those files.

| Comparison | Evidence and remaining mismatch |
| --- | --- |
| [Frontlines at 03:26](https://www.youtube.com/watch?v=aneh4XkzOgY&t=206s) · [F](review.html#F/three/marks) | The central face has soft corners, a ribbed inset and a small dot. The model's upper step projects high. The approximate step pick differs from the 21 proxy by about 47 pixels in this 422 × 236 crop. The earlier view and possible stick tilt make it a weak depth reference. |
| [IAF at 00:54.8](https://www.youtube.com/watch?v=J8nTa081Ot8&t=54s) · [B2](review.html#B2/pair/marks) | The overhanging shell and top step are visible. Glare brightens the surface and a glove covers the lower shape. |
| [Exhibition photograph](https://fullafterburner.weebly.com/uploads/8/4/8/6/84869598/airshow-lca-cockpit_orig.jpg) · [H1](review.html#H1/pair/marks) | The small highlight, dark outline and blue accent are visible. The stem angle differs, and the date and installation remain uncertain. |

I picked the photo landmarks by eye. The [camera study](../../flight/visual/r22/review/gripfit.py) fits three local perspectives with approximate starting angles and limited freedom in scale and tilt. It uses the earlier grip as the model reference and holds the solved camera for both files. The first marker in each render uses actual centre-dot vertices. Remaining markers use proxies around the grip. These fits are independent of the [low display fit](../mac-visual-r21/review.html#front/1/three/marks). They cannot settle the pilot eye, overall grip position, materials or dimensions. The later installed cockpit remains the layout reference.

## What changed and what was checked

- I used [Blender Python](../../flight/visual/r22/thumb.py) in a background copy of [21](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r21/Tejas-Mk1-visual-r21.blend). The first edit was at 01:10 IST on 20 December. I selected the file at 01:21 and received the independent still review by 01:26. The full-aircraft playback renders on 21 ran concurrently. I made the visual choices and inspected images manually. All mesh changes were scripted.
- Only `SM_TJ_In_ThumbRest` changes. I joined the existing six rings around the pad and lowered the insert and five ribs. The maximum coordinate of the edited section in the local drawing plane fell from 0.0136 to 0.01064 scene units. These are mesh coordinates. Rib count, relief, shell and control identities are artist estimates. The whole grip envelope stays the same.
- The [local comparison](grip-check.json) found 284 moved vertices of 644 and 422 faces in place of 370. The adjacent controls remain clear in that test. The face still enters its two backing pieces. With the new topology the sampled triangle pair counts against the cap changed from 143 to 81 and against the crown from 10 to 20. Those counts do not measure penetration depth. Inspect [left](review.html#left/change) and [right](review.html#right/change).
- The [study](study.json) and [new-process reopen](reopen.json) identify the saved copy and its direct parent. All 32 animation actions, screen artwork, eye and exterior carry over. The [display repeat](display-check.json) passed all 673 frames and the out-of-order checks. [Paired captures](captures.json) cover the three crops, four close views and four wider checks, including the [front panel](review.html#panel/change). [Viewer tests](viewer-check.json) exercised all comparisons and wipes at 1512 and 390 pixels wide.
- The [combined pose evidence](../mac-combined-21/poses.md) belongs to 21. No new in-game behaviour, hand motion, simulator integration or export is implied. Keep the [accepted root file](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/Tejas-Mk1.blend) intact.

## Independent review

Euclid checked all 11 paired views, the three local source crops, the parent and selected identities and the 22 packed image hashes. The broad face read better in F, B2 and the close-up. The crown and neighbouring forms stayed coherent from both sides. The four wider views showed no new panel obstruction. Euclid noted a dark edge in F and the right view, without a clear hole or new intersection. Stronger lighting could reveal a join there. The still review passed with that caveat. Projection, lighting and incomplete source coverage limit the comparison.
