# Visual 36 · Covers, tips and fin

[Main covers at 306](edges.html#covers/306) · [Right tip in the bank](edges.html#wingPick/410) · [Point under the rudder](edges.html#tailPick/421) · [Earlier wheel and door review](close.md) · [Opening comparisons](opening.md)

The small shapes in the 36 movie have three different causes. These findings refer to [this exact 36 file](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r36/Tejas-Mk1-visual-r36.blend). The saved aircraft and its keys have not changed.

| Observation | Closer check | Decision for 36 |
| --- | --- | --- |
| A thin dark line around the closing main doors | Compare [289](edges.html#covers/289), [304](edges.html#covers/304), [306](edges.html#covers/306), [308](edges.html#covers/308) and [313](edges.html#covers/313) in three views. It narrows as the covers close. One camera looks between the tanks, the second favours the left with tanks and the third shows the clean right side. | Retain the timing. The tiny central gap and overlap of the door graphics in projection remain worth viewing at normal playback scale. |
| A sliver at the outer wing in the bank | At [410](edges.html#wingPick/410), pixel (673,609) reaches the moving edge. (683,617) and (699,612) reach the fixed cap and (710,608) reaches the wing. All 17 cap centreline points on each side coincide with the original outer section. [Above](edges.html#upper/421) and [below](edges.html#lower/373), the fixed strip extends beyond the moving face. | Preserve the evidence. The projection is visible enough to justify a tip revision on a separate copy. |
| The small triangular point and the gap at the base of the rudder | At [421](edges.html#tailPick/421), x412 crosses the moving face at y425, an opening at y431, the fixed inner strip at y436 and 439 and the fin at y442. The strip intersects the fin and the fin intersects the base. Compare [left at 373](edges.html#foot/373), [right at 421](edges.html#foot/421) and the [upper cap](edges.html#crest/421). | The point belongs to the fixed strip. The ends can still look detached from some angles. No evidence here establishes how large those gaps should be. |

## Coverage

An independent reviewer inspected all 57 additional stills, including 27 cover views, 12 wingtip views, six wider fin views and 12 closer views of the two ends. The reviewer saw a steadily narrowing opening at the main covers and identified opposite offsets at the fin ends. The small fixed tip projection was visible. Examine intermediate poses in the moving review. The 57 stills alone cannot establish continuity.

The [capture ledger](edges.json) includes the original bank view and all 57 additional images at eight samples. The [surface script](../../flight/motion/final36/surface36.py) uses the stored orthographic projection to identify the first surface at selected pixel centres within the local window. The labelled crops preserve the rendered pixels. Antialiasing, blur and lighting can show contributions from more than one surface. At 349, 373, 410, 421 and 445, the two moving wing edges and main moving fin face returned no triangle overlaps against the listed fixed neighbours. These samples say nothing about a minimum continuous gap or real mechanical behaviour.

[Wing and tail cameras](../../flight/motion/final36/tips.py) · [Fin close-ups](../../flight/motion/final36/fin.py) · [Cover cameras](../../flight/motion/final36/covers.py) · [Packaging](../../flight/motion/final36/edges.py) · [Viewer checks](edges-check.json)
