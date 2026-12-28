# Phase 3 · Source preflight and Windows test record

[Mac bench](README.md) · [Module source](../module/README.md) · [Windows handoff](../WINDOWS.md) · [First-flight checklist](../FIRST_FLIGHT.md)

**Current scope** — The candidate supplies Lua input profiles and a cockpit device for offline study. Installation is **blocked** because this tree lacks a player aircraft and exported model. DCS behaviour is **unverified**. Keep the source in the checkout. This worksheet performs no installation and requires no changes to the game.

## Check the source tree

The [stock control](#stock-control) can run with DCS alone. Use the [start card](../../../WINDOWS_START.md) and Python 3 for project verification. The following in-depth source review is optional. From the repository root on either host, use Node.js 24. The first command checks the candidate without running any of its Lua. The second returns the same result as JSON. The third exercises negative cases in memory.

```sh
node production/flight/testbench/preflight.mjs
node production/flight/testbench/preflight.mjs --json
node production/flight/testbench/test-preflight.mjs
```

Exit code 0 means the source checks passed. Exit code 1 means the inspection failed or found an issue. The installation and simulator fields remain separate. The JSON includes package-relative paths, file sizes, SHA-256 hashes, resolved references and individual findings. Hashes identify the exact local bytes. If they differ between checkouts, check line endings and local edits before comparing results.

The checker expects nine Lua files with exact spelling, including the folder name, profile directories and registered module ID. It rejects extra files and folders inside the package, links, invalid UTF-8, empty sources, Windows filename conflicts and unresolved references in the current literal Lua path conventions. It does not parse all Lua syntax or predict runtime loading. Run the [full offline checks](README.md#run-the-checks) separately to test callbacks and profile consistency. Resolve any differences in the source tree before recording a candidate for later review.

If you already made a worksheet for this build and session, use that record. To create one with the source revision, V80 identity and exact Lua file hashes, run `py -3 -B production/flight/windows/start.py --new` from the repository root. This requires Python and no Node installation. The [start guide](../../../WINDOWS_START.md) explains the first session. Edit the resulting `RESULTS.md` under `build/windows/`. This tracked document remains the blank template.

## Test session

Use a fresh copy of this record for each build or dependency change. Keep raw logs and personal paths local. Record a short evidence ID, timestamp and relevant observation for each row. Mark **PASS** only after observing the expected result, **FAIL** for a reproduced mismatch, **BLOCKED** for a missing prerequisite and **UNVERIFIED** for a check that has not run.

| Field | Local observation |
| --- | --- |
| Tester, date, timezone, machine label | — |
| Commit from `git rev-parse HEAD` and local changes | — |
| Python version, source check status, optional Node version and review result | — |
| Windows build, DCS version and distribution | — |
| Active Saved Games profile label and baseline log ID | — |
| Free control aircraft, test mission, dependencies | — |
| Authorised test package ID and revision, if available | — |
| Keyboard and physical controller model, profile and calibration | — |
| Screen resolution, scale and cockpit view | — |
| Blender, EDM exporter, viewer and sample versions | — |
| Mission IDs, start state, map, weather and repeat steps | — |
| Flight provider, avionics provider, live data sources and rights | — |
| Isolated package path, launch steps and rollback | — |

## Stock control

Use an existing, simple single-player mission with a free aircraft you have installed. Start DCS fresh. Keep existing bindings and record any unavailable device or missing mission. Use a short ID for each capture or relevant log excerpt. Preserve the original files locally.

| Check | Record what happened | Initial status | Result and evidence ID |
| --- | --- | --- | --- |
| Stock player | First aircraft selected, mission ID, start condition, occupied player seat | UNVERIFIED | — |
| Stock keyboard | Bound key, response on press and release | UNVERIFIED | — |
| Stock controller | Device, bound axis, response on movement and return to centre. Mark BLOCKED if unavailable. | UNVERIFIED | — |
| Stock indication | One changing cockpit reading, label, units and corresponding input or state | UNVERIFIED | — |
| Stock views | Cockpit and outside captures of the same aircraft and state | UNVERIFIED | — |
| Stock reload | Reload the same mission. Repeat the control check. Record any new errors in the baseline log. | UNVERIFIED | — |

Keep these results separate from Tejas. A stock failure calls for host diagnosis. A missing controller leaves physical input unverified. Continue the keyboard and other independent checks. The independent exporter sample can run even if a player package is missing.

## Host and input evidence

Continue the [independent control case](../FIRST_FLIGHT.md#1-establish-a-control-case) with a permitted player package. Record package discovery separately from actual control. Only run the candidate-specific rows on an aircraft that includes those inputs. Mark a blocked row and continue any independent checks. Clicks are optional for v0.1.

| Check | Observation needed | Initial status | Result and evidence ID |
| --- | --- | --- | --- |
| Independent test package | Distinct aircraft and input profile, mission-editor visibility and actual player entry recorded separately | UNVERIFIED | — |
| Candidate source present | Exact candidate revision, loaded plugin, input profile and instantiated cockpit device confirmed on that host | BLOCKED pending a permitted integration package | — |
| Keyboard events | One press and release for G, one toggle per press, held input cleared on release, observed device ID and command | BLOCKED pending device loading | — |
| Physical axes | Record centre, minimum, maximum, sign and disconnect behaviour for each assigned axis. Compare against the offline bench | BLOCKED pending device loading | — |
| Optional v0.2 cockpit click | Compare a key with a mapped click, check the same parameter changes once and record missing events or listener requirements | BLOCKED pending a click-enabled test cockpit | — |
| Indications | Identify each value as synthetic or simulator-provided. Compare zero, missing and recovered readings and check for stale values | BLOCKED pending instrument integration | — |
| Reload and restart | Repeat the same checks after mission reload and a fresh process launch, recording errors and changes in state | BLOCKED pending the combined test | — |

## First-flight evidence

Run only the rows whose prerequisites are present. The [combined control test](../FIRST_FLIGHT.md#integration-check-before-the-tejas-export) must pass before the Tejas conversion. Record a mission ID and dated observation or capture for each result. Use separate rows for the two start conditions.

| Check | Observation needed | Initial status | Result and evidence ID |
| --- | --- | --- | --- |
| Independent flying example | Fresh process, player in control with live cues, units, missing-data behaviour, reload and restart | UNVERIFIED | — |
| Combined integration | One test aircraft loaded first with the chosen flight provider, cockpit, live values and inputs together. Confirm control, reload, restart and reconnection. | BLOCKED pending integration | — |
| Exporter sample | Record sample version, exporter version, output and viewer load | UNVERIFIED | — |
| Asymmetric sample | Scale, axes, ground contact, glass and one moving child in the viewer | UNVERIFIED | — |
| Tejas in viewer | Source and derivative hashes, orientation, scale, ground contact, materials, [arguments, rest and combined poses](../windows/MOTION.md) | BLOCKED pending conversion | — |
| Tejas load | Selected first after launch, editor, actual player seat, recognisable V80 exterior and cockpit view | BLOCKED pending package | — |
| Airborne | Powered start, four controls tested separately, turn, climb, descent, level recovery, gear travel and corresponding indications inside and outside | BLOCKED pending player control | — |
| Runway | Powered start, inside and outside canopy movement while stopped, tyre contact, braking, steering, roll, liftoff and controllable climb | BLOCKED pending player control | — |
| Landing | Circuit, contact, rollout and stop, with any instability recorded | BLOCKED pending runway test | — |
| Mission reload | Repeat both starts and check for duplicate registration, bindings, missing assets and stale values | BLOCKED pending both starts | — |
| Process restart | Start Tejas first again, repeat both starts and recheck the stock control after rollback | BLOCKED pending both starts | — |
| State parity | Gear, doors, canopy and lights agree inside and outside. Confirm the clean default after restart and any supported optional states | BLOCKED pending package | — |
| Reproduction | A second tester repeats the two starts, landing and restart using only declared dependencies | BLOCKED pending repeatable build | — |
| Runtime art review | Viewer, simulator, reload and matched LOD captures, frame times, texture usage and runtime log for independent review | BLOCKED pending P6 evidence | — |

**First failure or blocker** — Record the step, expected result, observation, relevant log excerpt and smallest repeatable sequence.

**Disposition** — Record the next action, reviewer and evidence IDs. The [viewer and flight gates](../FIRST_FLIGHT.md#4-bring-in-the-reviewed-exterior) remain separate from this source and input review.
