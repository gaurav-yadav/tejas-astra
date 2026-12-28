# Who supplies each cockpit value?

[H01 handoff and review](../MAC_MOTION.md) · [Mac checklist](../MAC_TODO.md) · [29 checkpoint](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r29/Tejas-Mk1-visual-r29.blend) · [29 seated view](../../evidence/mac-visual-r29/review.html#forward/29) · [26 card player](../../evidence/mac-visual-r26/cards.html#373) · [Installed layout evidence](RESEARCH.md#layout-choice-for-views-09-and-10) · [Windows checks](../FIRST_FLIGHT.md)

[Study 02 lab](instruments/index.html#close/climb) · [First demo](displays/index.html) · [r04 seated review](../../evidence/mac-cockpit-r04/review.md)

**First Mac study · 18–19 December 2026.** The [six-preset browser](displays/displays.js) draws a number on the left and a needle with a signed number on the right. The early Blender studies use static images from those presets, with the centre unavailable. The demo and original cards remain available as historical evidence.

**Study 02 · 19 December 2026.** The [parallel flight display lab](instruments/README.md) adds heading, attitude, barometric altitude, RPM, fuel and per-leg indications, with eight synthetic fixtures and offline playback over two frozen projections of 11. Its keyboard, page, brightness, manual input and loss/recovery exercises operate independently of Blender. The [local Node and Lua fixture checks](instruments/README.md#local-fixtures-and-verification) passed. These establish synthetic sample and conversion behaviour. See the [source evidence](FLIGHT_INSTRUMENT_SOURCES.md) for the candidate live mappings.

## Current local outputs · 20 December 2026 IST

The [H01 snapshot](https://github.com/gaurav-yadav/tejas-astra/blob/b2aadf53ec62604c36fd749a8816184ac1500183/Tejas-Mk1.blend) carries five animated test displays. [V80](../../../Tejas-Mk1.blend) preserves the presentation. The [Studio preview](../studio/TOUR.md) can replace screen artwork in memory. Its [seated test](../../evidence/cockpit-07/SPLIT.md) checked six display buffers and a HUD with synthetic data. The [six lighting channels](../visual/hardware-h01/README.md#study-controls) and [switchable test border](../../evidence/hardware-h01/review.html#pilot/used/wide) are visual controls. No DCS device feeds them. The [r45 display check](../../evidence/mac-visual-r45/display-check.json) reports 235 sampled layouts across the inherited 673-frame playback. See [H01 from the seat](../../evidence/hardware-h01/review.html#pilot/used/original) for the new framing. The notes below trace how the displays were developed.

The [13 display study](../../evidence/mac-visual-r13/review.md) brings the lab's three main faces into Blender through packed image sheets and constant keyed material offsets. The [manifest](../../evidence/mac-visual-r13/manifest.json) and [inputs](../../evidence/mac-visual-r13/inputs.json) record 235 synthetic artwork samples over 673 frames. Visual studies 13–29 inherit the main display playback. The original static cards remain packed as provenance. The [29 reopen record](../../evidence/mac-visual-r29/reopen.json) confirms frame 1, 46 packed images and 32 actions. The [29 cockpit](../../evidence/mac-visual-r29/review.html#forward/29) carries the 26 synthetic cards and [static paint beside the right instrument](../../evidence/mac-visual-r27/paint-check.json). The [left surround](../../evidence/mac-visual-r29/review.html#rim/pair/marks) is static trim. See the [installation evidence](RESEARCH.md#brow-and-upper-right-face--20-december-2026).

| Face | Visual output established in these studies |
| --- | --- |
| Left · Flight | Attitude, IAS (KT) and barometric altitude (FT). |
| Centre · Heading / Gear | Magnetic heading in degrees and three separate leg-pose indications (UP, DOWN, TRANSIT). This is the new assignment from Study 02 and 13. |
| Right · Vertical / Engine | Signed vertical speed (FT/MIN), RPM (%) and fuel (KG). |
| Upper and keypad | [15](../../evidence/mac-visual-r15/review.md) adds synthetic attitude and engine/fuel indications on two upper faces, plus static outboard marks and a static keypad card. [21](../../evidence/mac-visual-r21/study.json) refines the three main finishes and replaces the keypad card with larger TEST DATA artwork. The four ON labels are static drawing elements. The [26 upper-right card](../../evidence/mac-visual-r26/review.md) displays the same synthetic RPM (%) and fuel (KG) values with slim pointers and fewer repeated marks on darker glass. The [independent offline card player](../../evidence/mac-visual-r26/cards.html#373) compares the previous and selected drawings alongside the retained main right display, before scene lighting. Exact installed page, brightness and fine-scale legibility remain provisional. |

The [29 display repeat](../../evidence/mac-visual-r29/display-check.json) reports no tile-selection mismatches at all 673 frames and eight shuffled reads. The [29 leg-link repeat](../../evidence/mac-visual-r29/link-check.json) agrees with the synthetic support endpoint states across the gear sequence. Lock, door completion and weight-on-wheels need separate verified inputs. The five animated faces and two static sheets remain precomputed artwork. Live browser and simulator connections remain unimplemented.

The [grip face in 22](../../evidence/mac-visual-r22/review.html#F/three/marks), throttle and console details are visual artwork. The [24 brow refinement](../../evidence/mac-visual-r24/review.md) smooths the glare-shield shoulders while preserving the instrument positions and eye. Canopy opening follows the [separate visual keys](../../evidence/mac-visual-r12/review.md). The [HUD combiner in 19](../../evidence/mac-visual-r19/review.md) is a clear visual pane, with projected symbology and actual controls unimplemented. Page, brightness, switch and grip or canopy control bindings await game-side work. Sensor pages remain unavailable pending the later [synthetic sensor-page study](../SOURCES.md#sensor-and-targeting-displays) and a permitted data provider.

## Framing and legibility

The [36 eye comparison](../../evidence/mac-eye-36/review.md) uses frame 373, one provisional eye and the same synthetic cards throughout. At 92° horizontal field of view, the level view cuts off most of the three main faces. Looking 17° down brings all three into frame, with the grip obscuring a small part of the lower centre face below the leg cues. Looking 30° down retains them. At 61° and 17° down the centre falls below the frame and the outer faces are cropped. At 61° and 30° down all three return to the frame. The 31 × 31 surface samples per main face give the same 33 grip-blocked centre samples in the geometry-only check for all five views. These are Blender comparison angles. DCS camera settings and acceptable reading limits remain unverified. [Forward comparison](../../evidence/mac-eye-36/review.html#forward/day/1280/centre/marks) · [Panel comparison](../../evidence/mac-eye-36/review.html#panel/day/1920/menu).

Large values and leg cues are distinguishable in the wide 720p forward view. Small scale numbers and upper text are harder to read. For the later Windows test, compare the full 1280 × 720 and 1920 × 1080 views at equivalent framing. Record separately which readings are outside the picture, obscured by geometry or difficult to read at the actual display size. Check digits, units, signs, leg states, upper faces and menu text in daylight and shade. The geometric measurement uses only projected outlines for the upper faces and menu. See the [Windows comparison checklist](../WINDOWS.md#2-establish-the-windows-control-case).

**Inspect study 38.** The [implementation record](../../evidence/mac-visual-r38/review.md#implementation) records the inherited synthetic image sheets and keyed selections, grip and provisional eye. The new outer edges cover only blank source samples in the [aperture test](../../evidence/mac-visual-r38/aperture-check.json), within its sampling threshold. Filtering, subpixel coverage and framing are outside that test. Compare the [normal forward glance](../../evidence/mac-visual-r38/review.html#forward/38), [transit panel](../../evidence/mac-visual-r38/review.html#retract/38) and [lower eye](../../evidence/mac-visual-r38/review.html#low/38). The sampled leg words clear the grip at the default eye. Lower or offset eyes can obscure individual words even when the display is in frame. [Visibility findings](../../evidence/mac-visual-r38/review.md#two-different-visibility-questions) distinguish this physical overlap from camera clipping.

**Inspect study 40.** The [centre-face comparison](../../evidence/mac-visual-r40/review.html#transit/three) keeps the same grip and eye. The synthetic heading now sits to the left of three vertically grouped leg readings. The [saved-pair and visibility tests](../../evidence/mac-visual-r40/review.md#where-the-grip-actually-blocks-the-artwork) cover 41 drawing changes and five holds from eight origins. Check [wide](../../evidence/mac-visual-r40/review.html#seat/40/native) and [level](../../evidence/mac-visual-r40/review.html#level/40/native) separately. The stand-alone instrument lab and the 36 film keep their earlier layout.

Actual DCS eye and view controls, head tracking, display sampling, filtering, glass order, illumination and readability across resolutions remain untested. The [Windows questions below](#windows-questions) and [instrument verification](FLIGHT_INSTRUMENT_SOURCES.md#verification-checklist) also leave the live provider and source availability, units, signs, datum, engine channel and fuel scope, freshness and loss handling open. Individual leg, door, lock and weight-on-wheels signals, control arguments, page and brightness bindings, export and restart behaviour require runtime evidence.

## Proposed game software responsibilities

The visual mesh defines the shape the player sees. The game needs a separate provider for simulated flight behaviour. Controls request changes. Instruments and exterior animation should show the state the provider reports, even if it differs from the input. The table leaves unverified DCS bindings blank.

| Event or value | Intended path | Display unit | DCS binding |
| --- | --- | --- | --- |
| Stick movement | Stick or keyboard → input mapping → flight provider → aircraft motion. Reported surface positions drive visible wing edges. | | |
| Throttle movement | Input mapping → flight provider → simulated engine response. Reported power → cockpit data device → future power indication. | | |
| Indicated airspeed | Simulator airspeed source → cockpit data device checks validity and converts units → left digital display. | KT | |
| Vertical speed | Simulator vertical velocity → cockpit data device checks validity and converts units → right needle and signed readout. | FT/MIN | |
| Page selection | Bezel and key issue one command. A display controller owns the page. Unassigned pages stay unavailable. | | |
| Brightness | Display controller owns presentation. Changing brightness leaves data, units and simulated motion alone. | | |

## Try the state changes

These instructions apply to the historical [six-preset demo](displays/index.html). For the eight fixtures and individual field loss or recovery, open the [Study 02 lab](instruments/README.md#open-the-lab).

1. Press **1 → 2 → 3 → 1**. The needle centres, rises, falls and recentres.
2. Press **4 → 5 → 6**. Zero retains its units and needle. Loss clears both readings and the needle. Recovery shows 268 KT and +500 FT/MIN once. The centre face always has no assigned page.
3. Press **P** or either **PAGE** bezel twice. The unavailable page gives way to the current preset. Use **− / +** to dim or brighten while keeping the same values. These are local controls. A missing sample is simulated with an explicit empty value. Real timeouts and source validation remain open.

The proposed split follows [the A-4E-C walkthrough](../SOURCES.md#a-4e-c--where-the-boundaries-go), [vertical-speed experiment](../SOURCES.md#experiment-1--one-moving-needle) and [digital readout experiment](../SOURCES.md#experiment-2--one-digital-airspeed-readout).

## Windows questions

- [Control case](../FIRST_FLIGHT.md#1-establish-a-control-case) — Can a player enter and control the test aircraft from a fresh session?
- [Reuse decision](../FIRST_FLIGHT.md#2-decide-what-to-reuse) — Which [flight provider](../SOURCES.md#flight-behaviour-and-cockpit-fidelity-are-independent-choices) works with player control? Standard Flight Model and External Flight Model are untested candidates. Evaluate any [installed avionics dependency](../SOURCES.md#the-closest-precedent-for-borrowing-avionics) separately.
- [Combined restart test](../FIRST_FLIGHT.md#integration-check-before-the-tejas-export) — Which sources, units and bindings are valid? Do visuals and indications agree with reported state after loss, reload and restart?
- [Instrument verification](FLIGHT_INSTRUMENT_SOURCES.md#verification-checklist) and [Study 02 Windows probe](instruments/README.md#windows-probe--later-authorised-work) — Verify raw values, units, signs, validity and freshness on the chosen provider. Confirm each leg, door and lock independently, then page and brightness behaviour where supported. Resolve control and animation arguments for grip, throttle and the internal/external canopy together.
- [Windows export and viewer checks](../FIRST_FLIGHT.md#4-bring-in-the-reviewed-exterior) — Test the actual display rendering path, glass order and reflections, material response, reload, LOD and performance on the target build. The Mac atlases and local fixture results leave these and [P6 runtime acceptance](../../QUALITY_GATES.md) open.
