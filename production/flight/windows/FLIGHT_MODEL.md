# Where the R3 aircraft gets its behaviour

[Windows start](../../../WINDOWS_START.md) · [Published figures](AIRCRAFT_REFERENCE.md) · [Previous tests](WINDOWS_LESSONS.md) · [Run a comparison](VALIDATION.md)

**First isolate the artwork change.** Use V80 Phase 7 R3 as the playable control. Compare a [separate V93 conversion](../visual/cockpit-31/WINDOWS.md#compare-after-conversion) with the same flight settings, inputs, mission and DCS build. If the stick looks wrong while the aircraft responds as before, investigate the cockpit mapping first.

## Which files matter?

| Question | Start here | What the source establishes |
| --- | --- | --- |
| Which aircraft loaded? | [entry.lua](phase7/Mods/aircraft/TejasV80/entry.lua), lines 3–35 | Plugin `TEJAS_ASTRA_V80`, version `0.1.0-v80-p7r3`, player type `TejasV80`. It loads the aircraft definition and views, selects the local cockpit and references the installed Su-25T radio. |
| Which inputs? | [Keyboard](phase7/Mods/aircraft/TejasV80/Input/TejasV80/keyboard/default.lua) and [joystick](phase7/Mods/aircraft/TejasV80/Input/TejasV80/joystick/default.lua) | Both wrappers reference installed Su-25T defaults. Record actual Tejas bindings and curves on the test machine. |
| Which model data? | [TejasV80.lua](phase7/Mods/aircraft/TejasV80/TejasV80.lua), lines 43–93 and 126–176 | Dimensions, masses, contact inputs, planning fields and two tables under `SFM_Data`. The V93 Blender file contains no replacement for those tables. |
| Which displays and animations? | [Device list](phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/device_init.lua) and [instrument page](phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/instruments.lua) | Cockpit Lua reads simulation data and draws the pilot view. Geometry or animation alone cannot establish handling. |

The package calls this a provisional Standard Flight Model (SFM). [Eagle Dynamics defines SFM](https://www.digitalcombatsimulator.com/en/support/faq/general/) as data-driven. R3 passes `{ old = 54 }` to `make_flyable`. That registration and the imported profiles do not establish which internal calculations DCS runs for a player or that Tejas inherits another jet's performance. The [observed R3 responses](WINDOWS_LESSONS.md) apply to the documented build. No external flight-model binary ships here.

## Mass and fuel

All three [R3 missions](phase7/Missions/TejasV80) specify `fuel = 2400`. R3 uses `M_empty = 6560`, `M_nominal = 9800`, `M_max = 13500` and `M_fuel_max = 2400` in kilograms. The [published Mk1 figures](AIRCRAFT_REFERENCE.md#published-figures-and-decisions) support 13,500 kg as a stated maximum. Two reports give 2,400 and 2,458 kg of internal fuel. The match to one report leaves the original source of the provisional Lua setting unknown.

**6,560 + 2,400 = 8,960 kg**, 840 kg below the nominal entry. This is arithmetic on two inputs. The package does not establish what DCS includes in gross mass or how it uses `M_nominal`. The [two archived cockpit frames](WINDOWS_LESSONS.md#two-readings-from-the-actual-windows-cockpit) show fuel only. Record the mission fuel, first valid `FUEL KG` indication and any separately identified total-mass reading with its source. If total mass is unavailable, mark it unknown. Do not add ballast or change fuel to make the numbers match.

## Reading the Lua definition

Use the [versioned definition](phase7/Mods/aircraft/TejasV80/TejasV80.lua) as the source of the actual rows. The [original attribution](phase7/Mods/aircraft/TejasV80/NOTICE-flight.txt) and source comments describe a game prototype. The Hawk and Su-34 examples informed the **table format**. No validated Mk1 coefficients or peer-derived performance curves are claimed.

| Lines | Meaning for a Windows investigation | Evidence limit |
| --- | --- | --- |
| 58–71 | Gear positions and wheel diameters follow the V80 art. If tyres float after conversion, check scale, origin and wheel centres before touching suspension. | Travel values were chosen for a ground-spawn test. |
| 73–93 | The two thrust summaries use approximate kgf. The author marked the speed, climb, load and altitude fields for editor or AI planning. R3 lists `Mach_max = 1.6`, `Ny_min = -3.0` and `Ny_max = 7.0`. | Differences from the [public limits](AIRCRAFT_REFERENCE.md#published-figures-and-decisions) alone establish no bug. Neither these fields nor `V_take_off` and `V_land` supply measured player targets. |
| 130–140 | The recorded pitch comparison changed `Mzalfa` and `Mzalfadt` together. Roll changed with `kjx`. See [the before and after data](WINDOWS_LESSONS.md#what-changed-from-r2). | Attribution to either pitch field alone remains open. Explicit gear and brake entries do not prove an active drag change. |
| 141–150 | Seven rows with columns `Mach, Cx0, Cya, B, B4, Omxmax, Aldop, Cymax`. | Test inputs. A final row at Mach 2 cannot establish an attainable speed. No verified lift, drag, stall, damping or control-law data for the real jet. |
| 152–175 | Six engine rows contain Mach and dry / afterburning thrust in newtons. The lever settings include `MaksRUD = 0.80` and `ForsRUD = 0.88`. | The existing step ended at 0.725. It did not reach either setting. RPM, lever position and thrust are different observations. See [the engine sources](AIRCRAFT_REFERENCE.md#three-different-thrust-figures). |

## When motion and handling disagree

In R3 the game supplies control and flight readings to cockpit Lua. Lua draws the pilot indications and drives visible parts. The [display controller](phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/flight_data.lua) sends no flight commands. Two animations that use the same reading can agree even if the player response is wrong.

| Symptom | First check |
| --- | --- |
| Keyboard works, physical axis fails | Compare the Tejas binding, direction, curve, dead zone and centre with the first working R3 session. Separate hardware input from keyboard response. |
| Nose rises, grip moves sideways | Check the [crossed names on R3](WINDOWS_LESSONS.md#regressions-to-catch-before-changing-handling) and [cockpit arguments](phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/mainpanel_init.lua) 601 pitch, 602 roll and 603 lever. Lost data can produce a centred animation. |
| Stick moves, exterior response seems wrong | Test one axis at a time. The controller writes right elevons 11/15, left 12/16 and rudder 17. Combined pitch and roll can scale visible travel. Compare all four surfaces with starting trim and check the actual attitude independently. |
| Gear refuses to retract or appears out of sync | [The controller](phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/undercarriage.lua) can inhibit retraction on missing wheel-contact data. Compare [leg positions and the panel code](VALIDATION.md#two-different-meanings-of-zero-for-the-gear) before diagnosing a contact or drag problem. |
| Climb pointer stops moving or a reading disappears | [The pointer](phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/flight_reference.lua) stops at ±2,000 ft/min. Check the numeric value and the [channel validity flag](phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/sensor.lua). |

Investigate flight settings only after a difference in aircraft response survives a [matched retest](VALIDATION.md#compare-one-change). Keep that experiment separate from the V93 artwork trial.
