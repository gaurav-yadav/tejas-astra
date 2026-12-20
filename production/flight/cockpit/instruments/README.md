# Tejas Mk1 · Flight displays · Study 02

[Panel · climb](index.html#close/climb) · [Seat · frame 289](index.html#forward/289) · [Displays](index.html#faces/level) · [DCS source evidence](../FLIGHT_INSTRUMENT_SOURCES.md) · [First study](../displays/index.html) · [Motion and cockpit handoff](../../MAC_MOTION.md)

**19 December 2026 · Parallel Mac visual study.** The new lab extends the six-preset study to eight test cases and a synthetic sequence. It exercises the indication art and its readability in the chosen cockpit. All faces are labelled **TEST DATA**. The coordinator selected and opened [mac-visual-r11](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r11/Tejas-Mk1-visual-r11.blend), which has new brake keys, a 673-frame timeline and the earlier static display textures. The [study](../../../evidence/mac-visual-r11/study.json) and [reopen record](../../../evidence/mac-visual-r11/reopen.json) identify the branch from 10. [Independent visual review](../../../evidence/mac-visual-r11/review.md#independent-review) found no blocker for the sampled movement and lab. The live DCS connection remains untested.

## Open the lab

Open `index.html` locally with JavaScript enabled. It starts with the unobstructed faces in the Climb preset unless a view and state are supplied in the link. The scripts, style and two WebP plates are in this folder. Playback needs no server or network. The page disables network connections in its content security policy. Choose **Displays** for the unobstructed faces, **Panel** for the closer cockpit or **Seat** for the forward view. On a narrow screen use Flight, Heading or V/S + engine below the cockpit to enlarge a display. The fixed Seat view is too small for comfortable reading on a phone.

| Control | Result |
| --- | --- |
| Play / Pause or **Space** | Play the synthetic 1–673 sequence at 24 fps and the selected rate. Playback stops at the last frame or when the page is hidden. From a preset, manual inputs or the last frame, Play starts at frame 1. |
| Slider, chapter buttons, **← / →** | Select a frame, jump to a chapter or step one frame. The reset button returns to frame 1. |
| Speed | ¼×, ½×, 1× or 2× presentation speed. At 1× the first and last samples are 28 seconds apart in the artwork. |
| Test cases, **1–8** | Select one of the eight static fixtures below. |
| Page or **P**, Light or **+ / −** | Toggle the flight page and an unavailable page on all three faces. Dim or brighten the art, keeping the reading values. |
| Test individual inputs | Edit each numeric slider and the left, nose and right gear selectors. Clear a checkbox to lose that reading. Editing pauses playback. Choose a preset or frame to restore its supplied values. |

Keyboard shortcuts operate outside input controls. The slider bounds are chosen for the prototype. They carry no claim about aircraft limits. The timeline describes the display sample selected for an artwork frame. The cockpit image remains fixed during playback.

## The three faces and the two projections

| Face | Indications |
| --- | --- |
| Left · Flight | Fixed aircraft symbol, moving horizon and pitch/bank labels, IAS in KT and barometric altitude in FT. |
| Centre · Heading / Gear | Rotating compass, three-digit heading and separate LEFT, NOSE and RIGHT leg symbols. |
| Right · Vertical / Engine | Signed vertical speed in FT/MIN, pointer with a ±2,000 FT/MIN sweep, RPM in percent and fuel in KG. The valid number remains visible beyond the pointer scale, with OFF SCALE. |

**Display assignment for Study 02.** The heading and gear page supersedes the instruction to leave the centre face unavailable for this new lab. The [original assignment](../LAYOUT.md#display-assignment), [six-case demo](../displays/index.html) and saved Blender textures document the earlier study. Keep that evidence and the approved three-screen panel layout. The [2016 exhibit with Navy signage](https://commons.wikimedia.org/wiki/File:Tejas_MFD_1.jpg) supplies palette cues only. The [earlier frontal panel photograph and source notes](../../../../References/Cockpit-18/README.md) guide colour and the left-hand horizon. The pages, symbols and scales in this lab are original game-study artwork. Operational Mk1 display content and page assignments are unverified.

**Panel and Seat.** The [registration](register.js) identifies two 2112 × 1188 foreground projections from Blender 11 at frame 1, both from the same source digest. Panel uses 51° horizontal field of view, looking 35° down. Seat uses 92° horizontal, 17° down. [Seat capture](seat.py) rendered the actual cockpit in background Blender with transparent screen apertures and measured screen-plane corners. [Plate packing](pack_plates.py) retained the foreground alpha and restored the forward sky separately. The local browser maps each 768-square canvas to the four corresponding corners behind [close.webp](close.webp) or [forward.webp](forward.webp). The actual Blender grip and frame occlude the artwork. Compare the isolated faces and the two projections before judging legibility. In particular the lower centre face is partly obscured from the forward eye. Both foreground projections stay frozen while the browser draws changing synthetic values independently of Blender's motion.

## Static test cases

The eight fixtures come from [samples.js](samples.js). The first six keep the earlier IAS and vertical-speed values. The other readings are new illustrative choices. A dash denotes an unavailable value. Gear is listed nose / left / right, with U = up, D = down and T = transit.

| Key · Case | IAS (KT) | V/S (FT/MIN) | Pitch / bank (°) | BARO (FT) | HDG (°) | RPM (%) | Fuel (KG) | N / L / R |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- |
| 1 · Level | 245 | 0 | 0 / 0 | 3200 | 348 | 85 | 1636 | U / U / U |
| 2 · Climb | 286 | +1500 | +12 / +15 | 4200 | 355 | 92 | 1633 | U / U / U |
| 3 · Descent | 312 | −1000 | −7 / −18 | 2900 | 010 | 68 | 1627 | U / U / U |
| 4 · Zero | 0 | 0 | 0 / 0 | 0 | 000 | 0 | 0 | D / D / D |
| 5 · Lost | — | — | — / — | — | — | — | — | — / — / — |
| 6 · Restored | 268 | +500 | +4 / +8 | 3000 | 005 | 81 | 1630 | U / U / U |
| 7 · Partial | 168 | — | +2 / −8 | 620 | 000 | 73 | — | D / T / — |
| 8 · Approach | 145 | −700 | +3 / 0 | 650 | 010 | 64 | 1620 | D / D / D |

Try Zero → Lost → Restored → Partial to compare valid zeros, full loss, recovery and individual field or leg loss. Missing values show a dash or explicit no-data mark. Missing attitude inputs suppress the horizon. The centre compass clears when heading goes missing. Check overflow using a manual V/S value greater than 2,000 FT/MIN in magnitude.

## Reading and motion conventions

- **Attitude and altitude.** Positive pitch is nose up, positive bank is right wing down, and positive vertical speed is climb. The horizon moves below the fixed aircraft symbol for nose up and rotates anticlockwise for right bank. BARO FT is referenced to a barometric datum, independent of terrain height. RPM is relative engine speed in percent and fuel is total mass in kilograms. The prototype makes no claim about limits, fuel capacity or physical coupling between these quantities.
- **Heading.** Magnetic nose direction, degrees clockwise from magnetic north. 000 is north, 090 east, 180 south and 270 west. The synthetic sequence crosses north between frames 397 (359°) and 421 (006°), reaching 010° at 445. Interpolation follows the increasing unwrapped angle. Samples wrap to [0, 360), and displayed rounded headings wrap again so 359.6° reads 000°. The provider's north datum and raw sign remain to be verified. Ground track and selected bearing are separate quantities.
- **Gear.** LEFT and RIGHT are aircraft sides viewed facing forward. Green DOWN and blue UP represent leg pose endpoints. An amber diamond indicates TRANSIT, while a cross and dash indicate unknown. Along the montage the two main legs share the down endpoint through 250 and up from 314, remaining up through 492 and down again from 556. The nose is down through 264, up from 316 through 490 and down again from 542. Between those intervals the corresponding leg is in transit. At [289](index.html#forward/289) all three are in transit even though the chapter is called Gear up. The fixture uses the artwork's support keys and mirrored return at `806 − frame`. Door movement has separate keys. Handle command, door closure, lock and weight-on-wheels information would require their own verified inputs.

During the synthetic montage, IAS, engine, fuel, attitudes and altitude follow interpolated review samples. [11 study](../../../evidence/mac-visual-r11/study.json) records the additional brake phase after 577, held raised at 601–625 and closed at 657. The lab's chapters follow that art presentation, including rollout and stop. These readings, frame positions and timings describe a review exercise. They establish neither physical flight behavior nor a real deployment sequence.

## Local fixtures and verification

The coordinator and Banach own the lab code and tests. [The sample provider](samples.js) exposes frozen `frame` and `preset` results, [the renderer](faces.js) draws the original faces, and [the browser controller](deck.js) manages view, playback, manual inputs and presentation. [readings.lua](readings.lua) is a separate standalone Lua 5.1 conversion exercise. Each raw numeric record needs a finite value, explicit unit and declared validity. Signed fields require a direction, altitude and heading a reference, and fuel a scope. The caller owns freshness and provider validity. The exercise converts these records into the common display units with independent validity flags. For gear, it accepts an explicit valid pose or Boolean flags already interpreted by the caller. One asserted endpoint with no asserted motion gives UP or DOWN. Neither endpoint with corroborated motion gives TRANSIT. Both asserted, neither asserted without movement, an asserted endpoint with movement, numeric flags or missing/invalid inputs give unknown for that leg. No DCS methods are called.

**Recorded local test result · 16:42:52 UTC.** The coordinator ran all seven Node tests in [test-samples.cjs](test-samples.cjs). They passed. Coverage includes the frozen schema, 673 frame samples and eight presets, subframes and bounds, explicit loss and zero, montage trends, heading wrap and mirrored leg poses. The coordinator also passed the original [test-readings.lua](test-readings.lua) under available LuaJIT 2.1.1781602682 (Lua 5.1), with JIT disabled in the disposable process. That suite covers metric conversions, signed values, references and scopes, valid zero, invalid and contradictory inputs, independent leg states, loss and recovery. Examples include 100 m/s → 194.38 KT, 5.08 m/s → 1,000 FT/MIN and 1,000 m → 3,280.84 FT. These are local fixture tests. The independent visual inspection and Windows checks remain open.

If those tools are already available, the optional checks can be repeated from the project root.

```sh
node --test production/flight/cockpit/instruments/test-samples.cjs
luajit -joff production/flight/cockpit/instruments/test-readings.lua
```

## Windows probe · Later authorised work

Use the [source evidence and confidence table](../FLIGHT_INSTRUMENT_SOURCES.md#data-source-table) and [first-flight control case](../../FIRST_FLIGHT.md#1-establish-a-control-case). The reviewed examples establish candidate DCS paths, with actual Tejas bindings open.

1. On the separate test aircraft, record the actual DCS build, flight and avionics providers, dependencies and successful fresh player-seat entry. Inventory available cockpit methods and named parameters. `get_base_data()` is one candidate. Record each raw value, type, unit, sign, datum, validity and counterpart observed in game.
2. Establish live vertical speed and IAS first, with `getVerticalVelocity()` and `getIndicatedAirSpeed()` among the reviewed candidates. Compare the signs and indicated values during steady level, climb and descent. Verify pitch and bank against visible attitude, magnetic heading against cardinal headings and the north crossing, and barometric altitude against known elevation and pressure datum.
3. Check actual RPM channel and scale against engine-off, idle and varying engine readings. Check fuel mass and total scope from two known starting loads and subsequent change. Resolve individual leg endpoints and movement against the exterior, separating handle, lock, doors and weight-on-wheels. Leave uncertain inputs unavailable.
4. Demonstrate the indications together on the [integration test aircraft](../../FIRST_FLIGHT.md#integration-check-before-the-tejas-export), including zero, loss, pause and recovery where available, mission reload and fresh process restart. Verify actual cockpit arguments, page readability and exterior state agreement. Record observed results before any Tejas runtime claim.

Keep reference media local. User-approved GitHub checkpoints may be made by the coordinator without media. The Mac lab establishes a local visual and conversion study. Player control, live data, exporter/viewer compatibility and runtime acceptance require the separate Windows evidence.

## Offline browser verification

[Browser test](test-deck.mjs) · [Recorded results](../../../evidence/mac-visual-r11/deck-check.json). From the project root run `node production/flight/cockpit/instruments/test-deck.mjs` with an existing Chrome installation. The optional `TEJAS_CHROME` variable selects a different executable. An isolated project scratch profile opens the local page with the network disabled. The test covered eight cases, 15 layouts, eight individual losses and restorations, 37 timeline points, mobile enlargement, page change, brightness and playback. Face hashes are specific to this render environment.
