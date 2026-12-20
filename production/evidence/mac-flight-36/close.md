# Visual 36 · Ground roll and forward doors

[Roll together](close.html#roll/204/marks) · [Bright edge](close.html#door/319/plain) · [Identify a surface](close.html#door/319/marks) · [Closed](close.html#door/337/plain) · [Opening study](opening.md)

**Keep the existing roll and closure for this visual study.** The front wheels turn more quickly than the mains. A band and part of the front leg are visible briefly through the narrowing gap above the long right door. The sliver disappears as the door closes. This page reads the [saved 36](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r36/Tejas-Mk1-visual-r36.blend). It makes no change to the model.

## Wheel paint

Play the 96 consecutive frames from 145 to 240, then use quarter speed and step back. Two muted ochre dots are already in the [wheel texture artwork](../../assembly/paint.py). They are illustrative paint. Their number, colour and location are not established markings on a specific aircraft. The optional rings make them easier to follow without modifying the images.

The main wheel at left is the port wheel in the paired-tank pass. The wheel at right is the port member of the nose pair in the clean pass. These are different cameras, with different image scales. The [saved motion](../mac-visual-r36/scrub-clean.json) gives two turns at the main and 3¾ at the nose during this interval. Steering also changes the projection. [Earlier timing study](../mac-visual-r28/review.md) · [Reverse and extension views](../mac-nose-28/review.html#517/nose/reverse). These are keyed visual choices. Nothing here establishes actual taxi speed or tyre slip.

The [paint trace](../../flight/motion/final36/turn36.py) reads the packed pixels, locates the outboard triangle under each UV centre and projects the evaluated position using each original camera. A ring is suppressed when another surface intercepts the ray. At the main, A and B are clear in 86 and 90 of 96 poses. At the nose they are clear in 80 and 76. At [frame 204](close.html#roll/204/marks) the nose hub obscures A. A clear ray does not guarantee visible colour at pixel scale, particularly around the curve of a dark sidewall.

## Starboard forward doors

1. Select [frame 310](close.html#door/310/marks). The short edge at original pixel (451, 260) picks out `NoseBand4`. The long edge at (603, 224) picks out `FrontLeg`.
2. Watch [315](close.html#door/315/plain) through [319](close.html#door/319/marks). At (646, 217) the closest surface is `NoseBand1`. By [324](close.html#door/324/marks) the same point is on `FrontLeaf_R`.
3. Compare [337](close.html#door/337/marks) with the underside and port views below it. A fine boundary remains. No leg or band shows in the sampled strip here.

The [trace](../../flight/motion/final36/edge36.py) samples the centres of 475 × 46 pixels along a sloping strip in each of eight 1280 × 720 detail frames. All sampled rays meet local geometry within the tested window. The colour view groups several parts together. Tap the image for the object name. A point identifies the closest model surface along one ray. Antialiasing, reflection, light and nearby edges can also influence the displayed pixel. The second viewpoints at 310, 319, 324 and 337 use the [low camera study](../../flight/visual/r28/review/near.py).

The [gear surface check](../mac-visual-r36/surface-check.json) includes these poses and reports no triangle overlap between the tested independent gear groups, including the long door and front support, on the clean aircraft. It omits contact inside each group. Neither the stills nor that sampled check prove continuous clearance. Real gaps and closure timing remain visual estimates.

## Files and verification

[Capture inventory](close-captures.json) · [Browser checks](close-check.json) · [Packaging](../../flight/motion/final36/close.py) · [Source revision](../mac-visual-r36/reopen.json)

Each wheel crop retains its original 400 × 400 pixels. The six sheets hold 32 frames each. All 192 tiles, eight door crops and eight alternate views were decoded and compared in RGB to their source renders. The offline browser check stepped both wheel tracks, tested playback in both directions and compared all eight decoded surface maps and the three selected points per frame. Laptop performance and display scaling can change perceived motion and contrast.
