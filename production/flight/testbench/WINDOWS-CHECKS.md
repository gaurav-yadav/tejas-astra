# Phase 3 · Source preflight and Windows test record

[Mac bench](README.md) · [Module source](../module/README.md) · [Windows handoff](../WINDOWS.md) · [First-flight checklist](../FIRST_FLIGHT.md)

**Current scope** — The candidate supplies Lua input profiles and a cockpit device for offline study. Installation is **blocked** because this tree lacks a player aircraft and exported model. DCS behaviour is **unverified**. Keep the source in the checkout. This worksheet performs no installation and requires no changes to the game.

## Check the source tree

From the repository root on either host, use Node.js 24. The first command checks the candidate without running any of its Lua. The second returns the same result as JSON. The third exercises negative cases in memory.

```sh
node production/flight/testbench/preflight.mjs
node production/flight/testbench/preflight.mjs --json
node production/flight/testbench/test-preflight.mjs
```

Exit code 0 means the source checks passed. Exit code 1 means the inspection failed or found an issue. The installation and simulator fields remain separate. The JSON includes package-relative paths, file sizes, SHA-256 hashes, resolved references and individual findings. Hashes identify the exact local bytes. If they differ between checkouts, check line endings and local edits before comparing results.

The checker expects nine Lua files with exact spelling, including the folder name, profile directories and registered module ID. It rejects extra files and folders inside the package, links, invalid UTF-8, empty sources, Windows filename conflicts and unresolved references in the current literal Lua path conventions. It does not parse all Lua syntax or predict runtime loading. Run the [full offline checks](README.md#run-the-checks) separately to test callbacks and profile consistency. Resolve any differences in the source tree before recording a candidate for later review.

## Test session

Use a fresh copy of this record for each build or dependency change. Keep raw logs and personal paths local. Record a short evidence ID, timestamp and relevant observation for each row. Mark **PASS** only after observing the expected result, **FAIL** for a reproduced mismatch, **BLOCKED** for a missing prerequisite and **UNVERIFIED** for a check that has not run.

| Field | Local observation |
| --- | --- |
| Tester, date, timezone, machine label | — |
| Commit from `git rev-parse HEAD` and local changes | — |
| Node version, preflight exit code, source manifest ID | — |
| Windows build, DCS version and distribution | — |
| Free control aircraft, test mission, dependencies | — |
| Authorised test package ID and revision, if available | — |
| Keyboard and physical controller model, profile and calibration | — |
| Screen resolution, scale and cockpit view | — |

## Host and input evidence

First complete the [independent control case](../FIRST_FLIGHT.md#1-establish-a-control-case) on an authorised Windows host. For the later rows, use only a separate permitted test aircraft that actually includes the candidate inputs. Do not infer a Tejas result from the free aircraft. Stop at the first missing prerequisite and record the reason.

| Check | Observation needed | Initial status | Result and evidence ID |
| --- | --- | --- | --- |
| Unmodified free aircraft | Fresh launch, player seat, keyboard and controller response, cockpit and external views, reload | UNVERIFIED | — |
| Independent test package | Distinct aircraft and input profile, mission-editor visibility and actual player entry recorded separately | UNVERIFIED | — |
| Candidate source present | Exact candidate revision, loaded plugin, input profile and instantiated cockpit device confirmed on that host | BLOCKED pending a permitted integration package | — |
| Keyboard events | One press and release for G, one toggle per press, held input cleared on release, observed device ID and command | BLOCKED pending device loading | — |
| Physical axes | Record centre, minimum, maximum, sign and disconnect behaviour for each assigned axis. Compare against the offline bench | BLOCKED pending device loading | — |
| Cockpit input | Compare a key with a mapped click, check the same parameter changes once and record missing events or listener requirements | BLOCKED pending a click-enabled test cockpit | — |
| Indications | Identify each value as synthetic or simulator-provided. Compare zero, missing and recovered readings and check for stale values | BLOCKED pending instrument integration | — |
| Reload and restart | Repeat the same checks after mission reload and a fresh process launch, recording errors and changes in state | BLOCKED pending the combined test | — |

**First failure or blocker** — Record the step, expected result, observation, relevant log excerpt and smallest repeatable sequence.

**Disposition** — Record the next action, reviewer and evidence IDs. The [viewer and flight gates](../FIRST_FLIGHT.md#4-bring-in-the-reviewed-exterior) remain separate from this source and input review.
