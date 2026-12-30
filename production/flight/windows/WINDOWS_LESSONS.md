# Windows regression ledger · V80 Phase 7 R3

[Windows session card](../../../WINDOWS_START.md) · [R3 package](phase7/README.md) · [Game settings](FLIGHT_MODEL.md) · [Player tests](VALIDATION.md) · [V93 transfer](../visual/cockpit-31/WINDOWS.md#compare-after-conversion)

**Keep the working R3 installation intact.** Repeat the stock check and R3 on the installed DCS build. Preserve the inputs and flight model for a separate V93 conversion. [Exterior approval](../../PROGRESS.md) stands at P5-r04. V93 game checks and P6 remain open.

## Which R3 did you test?

The [flight software notice](phase7/Mods/aircraft/TejasV80/NOTICE-flight.txt) credits an earlier `flight-probe-r3`. The V80 copy changed the IDs and model references. The [current player registration](phase7/Mods/aircraft/TejasV80/entry.lua) uses `TEJAS_ASTRA_V80`, version `0.1.0-v80-p7r3`, with type and input profile `TejasV80`. Record the actual installation and mission filename. “R3” alone is ambiguous.

| Old evidence you may have | What to repeat on the current package |
| --- | --- |
| Editor placement, an AI departure or a working borrowed cockpit | Enter the Tejas player slot first after launching DCS. Confirm a binding moves the aircraft, then release it. Repeat after reload. Verify the [player and provider checks](../FIRST_FLIGHT.md#1-establish-a-control-case) separately. |
| Motion when dragging a viewer argument | Compare the cockpit control, exterior parts and aircraft response during one player input. A moving mesh in the viewer leaves its in-game data source untested. |
| An airborne start or a screenshot just after loading | Observe the runway start long enough to check tyre contact, motion, braking and damage. Test departure and the return to ground in one session. |
| A log with no `TEJAS_V80_OBS` start | Verify the [mission and launch order](VALIDATION.md#read-the-right-evidence) before using the [saved log reader](LOG_CHECK.md). A missing observer leaves the run unclassified. |

The historical Windows checklist at `985a1b58` predates this package. Start from [current main](../../../WINDOWS_START.md). A successful [source check](start.py) covers the earlier Mac inputs and V80 file. [Verify the actual player files](LOG_CHECK.md#verify-the-two-r3-folders) separately.

## Two readings from the actual Windows cockpit

These separate captures from 29 December show where to look after an artwork transfer. In a full checkout the originals are in `production/evidence/dcs-v80-phase7-r3/cockpit/`. The links open the archived frames online.

| R3 frame | What is visible | Useful comparison |
| --- | --- | --- |
| [04 · Ground instruments](https://github.com/gaurav-yadav/tejas-astra/blob/f18694de2cc94af74414db786e015ab498c4fddf/production/evidence/dcs-v80-phase7-r3/cockpit/04-instruments.jpg) | IAS 0 kt, pitch +2°, bank 0°, all three legs DOWN. Both engine displays show 65% RPM and 2,398 kg fuel. | Check that zero remains readable and that both displays agree during an update. The 2,400 kg mission request and this later reading alone cannot establish a fuel burn rate. |
| [01 · Airborne pilot view](https://github.com/gaurav-yadav/tejas-astra/blob/f18694de2cc94af74414db786e015ab498c4fddf/production/evidence/dcs-v80-phase7-r3/cockpit/01-forward.jpg) | HUD shows 067° magnetic, 247 kt IAS and 4,854 ft. The panels agree. All legs show UP. The right display shows 72% RPM and 2,400 kg fuel. | Compare the HUD and panel in the same frame. The airborne session used scripted power. Its readings do not establish the starting state of a manual run. |

The [HUD](phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/hud_page.lua) and [panel](phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/instruments.lua) share the same heading, airspeed and barometric altitude channels. Agreement checks presentation. To catch frozen data, capture a second frame in the same run after a visible change. The two archived frames cannot establish a time history.

## What changed from R2

The [Windows report](phase7/README.md#r3-handling-checks) covers the 29 December 2026 single-player tests on Caucasus in DCS 2.9.28.26385. The tracked package starts with R3 at `d7c93b67`. Only the reported measurements are available for R2. The player copy omits the automated test device and raw logs.

Eight scripted axis pulses lasted 0.6 s each, starting 2.5 s apart. Indicated airspeed ranged from 237 to 247 kt across the comparison. Angles below are changes from each pulse’s starting attitude, except for the final row.

| Measured change | R2 | R3 |
| --- | ---: | ---: |
| Nose up at release, 25% input | 4.71° | 6.30° |
| Nose up at release, 50% | 4.86° | 8.07° |
| Nose down at release, 50% | 4.55° | 7.61° |
| Right bank at release, 50% | 17.96° | 29.69° |
| Further right bank over the next 1.6 s | 19.25° | 8.15° |

**Calculated from the table.** The gap in nose-up pitch between quarter and half input grew from 0.15° to 1.77°. Right bank changes by 2.2 s were similar at 37.21° in R2 and 37.84° in R3. Most of the change came after release in R2 and during the pulse in R3.

[R3](phase7/README.md#lessons-for-the-next-build) changed `Mzalfa` and `Mzalfadt` together for pitch and `kjx` for roll. Doubling `kjz` had no measurable effect over eight pulses, so the [game model](phase7/Mods/aircraft/TejasV80/TejasV80.lua) kept its earlier value.

## What the tests leave open

| Recorded in the [R3 runs](phase7/README.md#r3-handling-checks) | Implication for the next comparison |
| --- | --- |
| At 50% nose-up input, pitch continued past the release value to 11.62° above the start at 1.2 s, then fell to 8.17° at 2.2 s. | Keep the release reading and both later samples. A single reading can miss the overshoot. |
| In the 315–369 kt run, 25% and 50% nose-up inputs gave 8.25° and 8.41° at release. The speeds differed between pulses. | Match indicated speed and trim before judging the small gap. Linearity remains unverified. |
| With revised pitch settings held fixed, a 40% to 72.5% throttle step gave 94.1% indicated RPM before remapping and 95.9% afterward at 4 s. | The step tested mapping below both upper thresholds. Spool time and the upper transition need separate tests. |
| The scripted landing reached ground contact at 58.05 s and zero ground speed at 78.05 s. DCS life stayed at 16. All three legs remained extended after the 85 s retraction command. | [Gear indications](phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/gear_indication.lua) read the same animation positions the [controller](phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/undercarriage.lua) writes. Compare visible travel and the panel together. A player-flown takeoff, circuit and full stop remain open. |

## Regressions to catch before changing handling

1. **Incomplete copy.** Removing unused DDS files exposed a missing `Textures` directory. Create it explicitly when staging. Check R3’s 84 module files including 40 PNGs, two EDMs and 35 Lua files, plus three separate missions. Exclude `qa_axes.lua` and check the [player device list](phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/device_init.lua) for stray registration. The [starter](start.py) checks the archived Mac Phase 3 inputs. V93’s [ten source images](../visual/cockpit-31/WINDOWS.md#verify-the-copy) have their own check.
2. **Crossed axis names.** On this profile [flight_data.lua](phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/flight_data.lua) reads pitch from `getStickRollPosition` and roll from `getStickPitchPosition`. Preserve [cockpit arguments](phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/mainpanel_init.lua) 601, 602 and 603 for pitch, roll and throttle. After updates, record bindings, curves and trim. Compare F1 stick movement with F2 elevons. All four moved together for pitch and differentially for roll.
3. **Misleading timing.** All 64 checks passed across two speed ranges. Elevon arguments 11, 12, 15 and 16 returned within 0.001 of starting trim by 2.2 s. Trim can be nonzero. Increasing the update rate from 20 to 50 Hz reduced the observed delay to first surface change from 80 to 40 ms. The lower-speed stick argument first changed at 60 ms. Physical input latency and rendered frame timing remain unmeasured.
4. **Scripted evidence.** A temporary device directed the [five cockpit and fifteen exterior views on GitHub](https://github.com/gaurav-yadav/tejas-astra/blob/f18694de2cc94af74414db786e015ab498c4fddf/production/evidence/dcs-v80-phase7-r3/README.md#capture-notes). The airborne run set power and the landing used automated inputs. The final runway launch used the player build. Match the [five cockpit views](../visual/cockpit-29/WINDOWS.md#compare-with-the-game) after conversion, preserve live displays and repeat the [player and reload checks](../FIRST_FLIGHT.md#5-accept-or-hold) with fresh local logs.

**Quick offline check.** From the repository root with Lua 5.1, run `lua production/flight/windows/phase7/test_controls.lua`. The [test](phase7/test_controls.lua) assumes the crossed getters and checks mixed inputs, release and sensor loss. Verify actual signs and centring in DCS. The player script logs only selected samples.
