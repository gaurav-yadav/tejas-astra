# Compare a Windows build with R3

[Windows start](../../../WINDOWS_START.md) · [R3 installation and keys](phase7/README.md) · [Earlier results](WINDOWS_LESSONS.md) · [Game settings](FLIGHT_MODEL.md)

**First question — can a player repeat the flight?** Start with the stock aircraft, then the unmodified R3 package. Use one Windows machine and DCS build. Keep the working package intact. The checks below describe a single-player game test. No plug-in, automated pilot or change to DCS settings is needed.

## First session

1. Follow the [stock control](../../../WINDOWS_START.md#start-with-dcs-alone). Keep its log and reload result. Resolve a stock failure before diagnosing Tejas. If a controller is missing, mark that input **BLOCKED** and try the keyboard separately.
2. Use the existing [local worksheet](../../../WINDOWS_START.md#open-this-checkout) or a local note. Create a worksheet with `--new` only once per build and session. Append [one entry](#local-entry) per attempt. The starter covers root V80 and the earlier Mac inputs. [Verify the R3 player copy](LOG_CHECK.md#verify-the-two-r3-folders) separately.
3. Open the [three R3 missions](phase7/Missions/TejasV80) by filename. Give each launch or reload its own ID. Capture the first valid flight readings and gear state. The earlier tests used DCS 2.9.28.26385 on Caucasus. A different game version needs a fresh R3 baseline.

| Run | What to observe | What would hold the result |
| --- | --- | --- |
| 1 · Runway | Start R3 first after launch. Confirm the player seat, engine running, stationary on Kutaisi 07. Look for tyre contact, live readings, steering and braking. Check canopy motion while stopped from F1 and F2. | AI only, sliding, sinking, stale readings or missing controls. Record unsupported animations separately. |
| 2 · Air | Expect gear up and low power. Check pitch, roll, rudder and throttle separately. Check a turn, climb, descent and level recovery. | Reversed or stuck axis, missing response or loss of control. Initial descent at low power is expected. On throttle key release, the lever can hold its new setting. Flag continued lever travel after release. |
| 3 · Approach | Check gear command, three moving indications and three exterior legs. Record contact, ground roll, braking, stop and any damage. | A disagreement between legs, panel and exterior, or a landing that cannot be repeated. A short approach leaves takeoff untested. |
| 4 · Continuous runway flight | With player inputs in one run, record roll, liftoff, sustained climb, gear travel, circuit, touchdown and a full stop. Mark each event separately. | Only a spawn, scripted inputs or separate takeoff and landing runs. Record the last successful event. |
| 5 · Persistence | Repeat the air start, approach and complete player circuit after reload, then after a full restart with Tejas first. Compare bindings, textures and live indications with the initial R3 runs. Use the stock log to identify new errors. | A result depends on loading another aircraft first, a device disappears or Tejas bindings change between runs. |

For an ordinary R3 retest use [steps 1, 6 and 7](../../../WINDOWS_START.md#work-down-this-card). Follow the [acceptance checklist](../FIRST_FLIGHT.md#5-accept-or-hold) for independent reproduction and the stock check after rollback. Runtime art approval stays separate.

## Compare one change

- **A · R3.** Repeat the disputed observation on the unchanged build to see how much two attempts differ. Match the mission, weather, starting indicated speed, altitude, configuration, trim, fuel reading, controller, bindings, curves, simulation rate and camera. Record differences you cannot control.
- **B · Artwork only.** After the [integration and exporter checks](../../../WINDOWS_START.md#work-down-this-card), test the [separate V93 conversion](../visual/cockpit-31/WINDOWS.md#compare-after-conversion). Preserve the R3 player settings and live channels. Record any necessary registration or mission differences. Repeat A if a change appears. If A also changed, investigate the host or initial conditions first.
- **Later handling trial.** Use a separate build with one documented change and repeat the same case. Keep the previous build available. If the difference is smaller than run-to-run variation or display resolution, leave it unresolved. A changed stick animation alone points to the [visual mapping](FLIGHT_MODEL.md#when-motion-and-handling-disagree).

| Question | Player evidence | When more evidence is necessary |
| --- | --- | --- |
| Does pitch distinguish two input sizes? | Use matched starts and durations. Compare the direction and change from the starting pitch at release and during settling. Repeat at the same higher indicated speed before drawing conclusions. | The earlier faster run differed by 0.16° at release at unequal speeds. Whole-degree `PIT` readings cannot resolve that gap reliably. |
| Does roll stop responding to input? | Compare the stick and each elevon with their starting trim. Record further bank change after release separately. Repeat from F2 if needed. | To reproduce the [earlier pulse test](WINDOWS_LESSONS.md#what-changed-from-r2), a time-aligned command and attitude trace must cover onset, release at 0.6 s and samples at 1.2 and 2.2 s **from onset**. The player package omits that test device. |
| What did the throttle change? | Record lever movement, RPM and speed trend before, during and after one change. Note initial climb or descent. | A four-second RPM reading cannot give spool time. The upper lever range is a separate question. Record input and indication together before attributing an effect. |

## Read the right evidence

After closing DCS, preserve the matching [dcs.log](https://www.digitalcombatsimulator.com/en/support/faq/support_ticket/) locally before relaunch. Record launch order, mission filename, load time and the matching `start` marker. **Air and approach both log `case=air`.** If you lost the order, rerun separately. Do not guess from the tag.

Use the [offline reader](LOG_CHECK.md) to list starts, [check a runway sequence](LOG_CHECK.md#check-a-full-runway-attempt) or [compare two attempts](LOG_CHECK.md#compare-two-attempts). Keep the original notes. The reader cannot recover the pilot's inputs or establish which route was flown.

| File in the R3 [mission folder](phase7/Missions/TejasV80) | Observer case | Mission player altitude entry (`BARO`, m) | SHA-256 prefix for identification |
| --- | --- | ---: | --- |
| `TejasV80-runway.miz` | `runway` | 45 | `9bb6ebb12207` |
| `TejasV80-air.miz` | `air` | 1,500 | `d06806736340` |
| `TejasV80-approach.miz` | `air` | 250 | `7704cc96d86e` |

These values are the player unit's `alt` entries inside the mission archives. Use them to spot a possible mix-up. Actual starting readings can differ. Verify the filename and hash separately.

The prefixes identify the files inspected at `d7c93b67`. Compare full SHA-256 values for the checkout and installed copy when diagnosing a mismatch. In PowerShell use `Get-FileHash -Algorithm SHA256 -LiteralPath 'path-to-file'` for each copy. Include [TejasV80.lua](phase7/Mods/aircraft/TejasV80/TejasV80.lua) if handling differs.

| Source | What it records | Limits |
| --- | --- | --- |
| `TEJAS_V80_OBS` in the mission | `t` in simulation seconds since the observer started. First request at 0.05 s, then roughly every 0.2 s to 20 s and every second to about 300 s. Occupancy, life, airborne state and selected exterior arguments include gear 0/3/5, elevons 11/12/15/16 and rudder 17. | No command stream, stick 601/602, lever 603, indicated airspeed or RPM. Events after five minutes need separate evidence. Use actual timestamps. |
| Same observer, motion | `ground_mps` is horizontal ground speed, `climb_mps` is vertical velocity, `alt_m` is world altitude and `agl_m` subtracts terrain. `nose_y` and `right_y` are components of orientation vectors. | Ground speed differs from indicated airspeed. The orientation components are dimensionless. See Eagle Dynamics on [coordinate axes](https://www.digitalcombatsimulator.com/en/support/faq/1256/) and [object readings](https://www.digitalcombatsimulator.com/en/support/faq/1259/). |
| `TEJAS_V80_COCKPIT` · [left](phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/flight_data.lua) | Startup ticks 1/250/500/750 at a requested 0.02 s period. `ias_ms` is indicated airspeed in m/s. Here `alt_m` is **barometric** altitude in metres. Also RPM, fuel and aggregate gear code. | Keep both the log tag and the field name. Comparing the two `alt_m` values as identical measurements can mislead. |
| `TEJAS_V80_COCKPIT` · [right](phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/flight_reference.lua) | Startup ticks 1/100/300 at a requested 0.10 s period. `vertical_ms` uses m/s, `pitch_rad` and `bank_rad` use radians, `radar_m` uses metres. | The two devices count ticks separately. Equal tick numbers do not establish a common time. The ordinary logs cannot reproduce a 40 ms response measurement. |
| [Pilot displays](phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/instruments.lua) | `IAS KT` and `BARO FT`. Pitch `PIT` and bank `BNK` use whole degrees. Also `VS FT/MIN`, `RH` in feet, `RPM %` and `FUEL KG`. | Record the label and units. Treat dashes, `nil`, `na`, `unit=absent` and omitted samples as missing. Preserve a valid zero. |

### Two different meanings of zero for the gear

Mission `a0`, `a3` and `a5` are nose, right and left **positions**. Cockpit `gear` is a [combined state code](phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/gear_indication.lua). The panel evaluates each leg separately using the same thresholds.

| Positions at the same instant | Cockpit code | Interpretation |
| --- | --- | --- |
| All three in 0–0.02 inclusive | `gear=1` | Up. Three valid zeros are a stowed indication. |
| All three in 0.98–1 inclusive | `gear=2` | Down. |
| All valid in 0–1, any other combination | `gear=3` | Transit or disagreement. Inspect the three individual indications. |
| Any missing, invalid or outside 0–1 at the cockpit reader | `gear=0` | Unknown. An absent mission log row alone says nothing about the cockpit state. |

The observer rounds positions to four decimals. Near a threshold, check a settled frame and the adjacent samples. The panel and exterior share the same visual arguments. Check ground contact separately using the exterior and the flight state.

## Local entry

Use **PASS** for an observed check, **FAIL** for a reproduced fault, **BLOCKED** for a missing dependency and **UNVERIFIED** for missing or inconclusive evidence. Keep raw data, screenshots and personal paths out of Git.

```text
Run ID / build / commit / DCS version / first aircraft / reload or restart
Mission filename / hash / conditions / local start time / saved log ID / observer start number
Observer gaps / airborne and contact intervals / gear positions / first zero after contact
Device or keyboard / axis or key / binding / curve / dead zone / trim
Start IAS kt / BARO ft / gear / fuel kg / attitude / power / speed trend
Action / time source / press or onset / release / response / recovery
F1 and F2 capture IDs / live readings and units / missing fields / errors
Status per check / comparison run ID / one difference / next check
```
