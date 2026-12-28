# Tejas Mk1 · Cockpit materials

[Research and photographs](RESEARCH.md) · [Render instructions](../../flight/visual/cockpit-06/README.md) · [Interactive comparison for a local checkout](compare.html)

## R1 · The keypad and display

Turn the phone sideways and tap a picture for a closer look. These are Cycles renders of the V80 copy at frame 1. The display graphics are synthetic. The [interactive Mac preview](../mac-studio-05/MOBILE.md) uses a different renderer.

### Keypad

![Control head, LCD, dials and button wells](r1/panel.day.jpg)

[Same camera on the original](reference/panel.day.jpg) · [Angled view](r1/edge.day.jpg) · [Night](r1/panel.night.jpg)

![Keycap shoulders, printed groups and gaps](r1/keys.day.jpg)

[Original keys](reference/keys.day.jpg) · [Original at an angle](reference/edge.day.jpg)

### Left multifunction display

![Left display with bezel controls and test graphics](r1/glass.day.jpg)

[Original glass](reference/glass.day.jpg) · [Night](r1/glass.night.jpg) · [Right display](r1/bFace.day.jpg)

![Upper left display corner, paint, switch and slotted fastener](r1/bezel.day.jpg)

[Original corner](reference/bezel.day.jpg) · [Side keys under grazing light](r1/rake.day.jpg)

### From the seat

![The keypad and three displays from the seated view](r1/pilot.day.jpg)

[Original seat view](reference/pilot.day.jpg) · [Original render log](reference/captures.json) · [R1 render log](r1/captures.json)

The first comparison keeps the geometry, artwork and light sources fixed. The 36 material changes address five families. Moulded keys have softer shoulder highlights. The painted instrument frames have fine grain, elastomer parts have a broader reflection, and fasteners have directional marks. The optical surfaces retain their original emission controls with a revised reflection. These are visual choices. The exact aircraft materials remain unknown.

### First review · Hold for refinement

Independent review inspected seven original and seven revised frames at full resolution. The close-ups revealed a coarse pattern across the caps and the contrast insert. The first study made the texture easy to see but gave distinct parts too much of the same finish. The broad reflection still crosses the display header. The seat view stayed coherent, and the sampled night legends remained readable.

The next test will lower colour variation on the key faces, keep the stronger grain on painted castings and attenuate the screen reflection. Material identity will be judged under moving highlights as well as in a front view. The Tejas references cannot resolve individual grain or wear marks.

The [local comparison viewer](compare.html) passed a browser check across all ten pairs at 390 and 1,440 pixels wide. Open it from a local checkout. The images on this page can be read directly on GitHub.

### Close inspection

![Keypad in profile](details/profile.day.jpg)

[Rotaries and dial pointers](details/dial.day.jpg) · [Keypad screw](details/fixing.day.jpg) · [Lower dial row at night](details/grip.night.jpg)

![Brightness knob and fastener](details/bRight.day.jpg)

[Contrast switch](details/mount.day.jpg) · [Lower MFD](details/bLow.day.jpg) · [Reflected light](details/glint.day.jpg) · [Capture records](details/captures.json)
