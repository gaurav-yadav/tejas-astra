# Tejas Astra V80 • Phase 7 R3 single-player preview

With DCS closed, copy the Mods and Missions folders here into a fresh Saved Games/DCS profile. In DCS, open Mission and browse to Missions/TejasV80 in Saved Games. This test build uses Caucasus and the installed free Su-25T control and radio references.

| Mission | Starting state |
| --- | --- |
| TejasV80-runway.miz | Engine running on runway 07 at Kutaisi. Check instruments and controls at rest. |
| TejasV80-air.miz | Airborne with gear stowed. Starting power is low. The jet will descend without pilot input. |
| TejasV80-approach.miz | Short straight-in approach to Kutaisi. Lower the gear with G and monitor the three legs. The pilot controls the approach and braking. |

F1 returns to the cockpit. F2 shows the exterior. In F1, Page Up and Page Down change thrust in steps. Numpad + and − adjust continuously. Arrow Down raises the nose, Up lowers it, Left and Right bank. Z and X control rudder. W applies wheel brakes. G toggles the gear, Left Ctrl+G commands up and Left Shift+G commands down. Check the TejasV80 control settings for local overrides.

The three gear positions take approximately four seconds to travel. MOV indicates intermediate travel. The cockpit reads the DCS animation positions. These are not independent mechanical lock indicators. The gear controller inhibits retraction when the simulator reports weight on a wheel.

This is a game prototype using a provisional simple flight model. The live pages adapt the approved cockpit-07 appearance. Many buttons, lighting details and menu labels are visual only. The Phase 7 Blender artwork uses presentation data. DCS supplies the flight readings. The pilot test device, automatic control inputs and raw logs are excluded. The three missions record passive observations in dcs.log.

Avoid overwriting an existing TejasV80 folder. To remove the build, close DCS and remove only Mods/aircraft/TejasV80 and Missions/TejasV80 after preserving any additions. See the module notices and Cockpit/Licenses for credits. Local preview only.

## R3 handling checks

DCS 2.9.28.26385, Caucasus, single player. The test device issued 0.6 second axis pulses at 2.5 second intervals. The sequence was positive and negative pitch at 25%, roll in both directions at 25% and 50%, then positive and negative pitch at 50%. Measurements use attitude changes from the start of each pulse. Indicated speed varied from 237 to 247 kt across the two runs.

| Change in attitude | R2 | R3 |
| --- | ---: | ---: |
| Nose up at release, 25% | 4.71° | 6.30° |
| Nose up at release, 50% | 4.86° | 8.07° |
| Nose down at release, 50% | 4.55° | 7.61° |
| Right bank at release, 50% | 17.96° | 29.69° |
| Additional right bank in the next 1.6 s | 19.25° | 8.15° |

At 50% pitch the nose continued upward to 11.62° above the starting attitude at 1.2 seconds and settled to 8.17° at 2.2 seconds. A second run at 315–369 kt showed compressed pitch response at release. The 25% and 50% upward pulses gave 8.25° and 8.41° at different speeds. These measurements do not establish a linear response or equivalence to a real aircraft.

The 50 Hz trace checked all four inner and outer elevon arguments (11, 12, 15, 16) against the cockpit stick (601, 602). Each surface moved with pitch and differentially with roll, then returned to its starting trim within 0.001 by 2.2 seconds. First visible argument change in the lower-speed run occurred after 40 ms for the surfaces and 60 ms for the stick. Physical joystick latency and rendered frame timing remain unmeasured.

With the same revised pitch settings, a 40% to 72.5% throttle step produced 95.9% indicated RPM after four seconds versus 94.1% before adjusting the throttle schedule. This measures the changed power mapping. Engine spool time and the upper afterburner transition need separate checks.

The scripted approach test reached ground contact at 58.05 s and zero ground speed at 78.05 s with unchanged DCS life (16). The retraction command at 85 s left all three legs extended. Automated controls were confined to a separate test installation.

For an offline regression check, run `lua production/flight/windows/phase7/test_controls.lua` from the repository root with Lua 5.1 or replace `lua` with the DCS Lua interpreter. It exercises the live display controller with synthetic sensor values, including simultaneous pitch and roll.

## Lessons for the next build

- **Measure at release and after settling.** Doubling `kjz` from 0.00125 had no measurable effect in the eight-pulse comparison, so R3 keeps the original value. Changing `Mzalfa` from 4 to 8 and `Mzalfadt` from 0.7 to 1.25 improved separation between quarter and half stick near 240 kt. Retest both inputs at the same higher speed and trim before changing pitch again.
- **Check roll stopping distance in degrees.** Increasing `kjx` from 2.5 to 7.5 put more of the bank change inside the commanded interval. The final bank angle alone would have hidden the improvement.
- **Check the input and the moving parts separately.** On this DCS profile, `getStickRollPosition` supplied pitch and `getStickPitchPosition` supplied roll. Verify both signs after a DCS update. Compare surface travel to the starting trim, which can be nonzero. All 64 surface checks passed across eight pulses, four elevons and two speed ranges. The move from 20 to 50 Hz reduced observed surface delay from 80 to 40 ms.
- **Separate power mapping from engine timing.** R3 moves `MaksRUD` from 0.85 to 0.80 and `ForsRUD` from 0.90 to 0.88. The measured throttle step ended below both thresholds. Test the upper range separately and record lever position, indicated RPM and speed together.
- **Verify a clean package before launch.** Removing unused DDS files exposed a copy step that depended on an existing texture directory. Create `Textures` explicitly and check for 40 PNGs, two EDM models and 35 Lua files. The player build contains 84 module files and three missions. Exclude the temporary `qa_axes.lua` controller and its registration. Launch the runway mission once more after removing automation and compare the log against the stock run.

For the next manual run, record the physical controller, bindings, axis curves and trim. Compare F1 stick movement and F2 elevon direction on each axis, then check release and centring. Record runway takeoff, sustained climb, circuit, touchdown and full stop in one flight. Keep raw logs and screenshots local and close DCS when testing ends.
