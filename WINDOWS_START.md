# Windows Codex · Get the Tejas flying in DCS

**Start here on `codex/windows-first-flight`.** DCS and Blender are installed on the Windows machine. The first deliverable is a **player-controlled Tejas** that loads in a fresh single-player session, responds in the air, takes off from a runway and works again after restart. Prove this with provisional game handling before spending time on custom flight behaviour, instruments or clickable controls.

The branch starts from `main` at `b2aadf53ec62`. The reviewed [H01 master](Tejas-Mk1.blend) contains the exterior, seated cockpit, synthetic display artwork and visual motion. There is no working DCS module in that baseline. Every simulator result starts **untested**.

## Give Windows Codex this instruction

> Read WINDOWS_START.md on codex/windows-first-flight and start implementing the DCS tests. Use a separate Blender export copy. Launch DCS locally and use one new, reversible per-user test package and local test missions. Preserve my files and settings. Test the Tejas loading, flying, taking off and working after restart. Report the evidence before moving on to flight-model tuning and cockpit systems.

If you already have this branch open, skip the clone. Otherwise use PowerShell from a parent directory with room for the project. The checked-out files total about 4 GB, plus Git data and build products. Use a new folder if another checkout has local changes.

```powershell
git clone --depth 1 --single-branch --branch codex/windows-first-flight https://github.com/gaurav-yadav/tejas-astra.git tejas-windows
Set-Location .\tejas-windows
```

## 1. Verify the checkout and host

Read [AGENTS.md](AGENTS.md), [the production plan](production/MASTER_PLAN.md), the current entry in [PROGRESS.md](production/PROGRESS.md) and [the Windows handoff](production/flight/WINDOWS.md). Stay on this branch. The older clone instructions there target `main`.

Run from the project root in PowerShell. Use `python -B` if that is the installed Python 3 launcher.

```powershell
git status --short --branch
git rev-parse --short HEAD
$record = Get-Content -Raw -LiteralPath .\production\evidence\hardware-h01\reopen.json | ConvertFrom-Json
$actual = (Get-FileHash -Algorithm SHA256 -LiteralPath .\Tejas-Mk1.blend).Hash
if ($actual -ne $record.sha256) { throw "H01 mismatch. Preserve this file and investigate before export." }
py -3 -B .\production\check.py
py -3 -B .\production\check.py --gate 5
```

Expect H01, P5 passed on record and P6 still open. Check the actual DCS distribution, build, active Saved Games profile, Blender version, available EDM exporter and viewer, input device and free test aircraft. Record missing tools. Continue independent checks if one dependency is unavailable.

- Keep reproducible source in the repository. Use a new local run folder such as `build/windows/run-001/` for disposable exports, staging, captures and notes. Keep raw logs and machine paths local.
- With DCS closed, deploy only the test package to a new folder such as `Mods/aircraft/TejasMk1_Test` **inside the active DCS Saved Games folder**. Check for collisions first. Record what you create and how to remove only that package.
- Preserve other mods, input profiles, the DCS installation and the packed master. No software installs, settings changes, paid dependencies, project uploads, copied game assets or unreviewed binaries.

## 2. Prove the minimum setup

- [ ] **Baseline.** In a simple clear-weather mission, fly an unmodified free aircraft. Check seat entry, inputs, cockpit, outside view and reload. Keep a baseline log for comparison. If this fails, isolate the host or input issue first.
- [ ] **Player test.** Build a minimal test package with its own aircraft ID, registration, permitted placeholder shape, player slot and input profile. Launch it first after restarting DCS. Check discovery, editor placement, player spawn and actual control separately. Use only the provisional flight behaviour, usable view, basic inputs and live cues needed to fly. A placeholder success proves only this test.
- [ ] **Choose the simplest permitted route.** Test whether the Standard Flight Model supports a player on this build. Separately, allow up to one hour for a documented installed Su-25T avionics dependency if useful. Drop it if it needs another cockpit loaded first. If player flight fails, check the reviewed External Flight Model example for rights, source and interface compatibility. Record the first unmet dependency. Do not assume a cockpit supplies flight behaviour. See [reuse decisions](production/flight/README.md) and [pinned community examples](production/flight/SOURCES.md).
- [ ] **Exporter test.** Check the [DCS export skill](.agents/skills/dcs-export/SKILL.md) and [specification sections 6 and 7](Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md#6--lod-and-performance-trials). Test the matching exporter sample and a small asymmetric object in the viewer. Check orientation, scale, glass and one moving child. This can proceed while diagnosing the player test.

## 3. Test the actual Tejas

Once the small test aircraft works and the export path is verified, save that baseline. Export a clean exterior from a copy of [H01](Tejas-Mk1.blend) to EDM. Exclude studio, construction helpers and optional tanks. Preserve the cockpit opening. Check it in the viewer and replace the placeholder in the same test package. Keep the working inputs and flight provider fixed so new failures are easier to isolate.

This is an early **playability test**. Use the minimum live cues needed to fly. Hide or label synthetic readings. The full instrument requirement in [FIRST_FLIGHT.md](production/flight/FIRST_FLIGHT.md) still applies to production conversion and v0.1.

Run these checks in order on the same package. Use two repeatable missions on an available free map.

| Check | Evidence to capture |
| --- | --- |
| 1 · Load | Fresh DCS process, Tejas selected first, mission editor entry, player seat, usable forward view and actual H01 exterior. Check scale, upright orientation, textures and new log errors. AI-only placement or a viewer image is insufficient. |
| 2 · Airborne start | With the engine running and player in control, verify pitch, roll, yaw and throttle separately. Demonstrate a controlled turn, climb, descent and return to level flight. Record instability or reversed inputs. |
| 3 · Runway start | Begin stationary, engine running. Check tyre contact, gear, braking, steering and throttle. Demonstrate runway roll, liftoff and sustained controllable climb. Record a short circuit, landing and stop separately. An airborne spawn cannot prove takeoff. |
| 4 · Repeat | Reload the mission, then exit and relaunch DCS. Select Tejas first again and repeat both starts. Check for lost bindings, missing resources, duplicate registration and effects on the stock aircraft. |

If a step fails, capture the first failure, change one thing and rerun the same test. If Codex cannot operate the simulator UI, prepare everything possible and give the user a short test card with the exact mission, actions and evidence needed. Inspect the resulting log and captures. Leave unobserved steps untested.

## 4. Report and continue

Write `RESULTS.md` in the run folder. Record commit, H01 hash, host and tool versions, flight and avionics providers, package and mission paths, launch and rollback steps, cockpit and exterior captures, relevant log excerpts and first remaining blocker. Mark **stock control, test aircraft, viewer, Tejas load, airborne control, runway takeoff, landing, reload and restart** individually as passed, failed, blocked or untested. Report the result and save a reproducible checkpoint.

After the basic tests hold, keep that checkpoint available. Improve provisional game handling first, then wire live vertical speed and indicated airspeed, remaining essential instruments, keyboard/joystick controls and gear, door and canopy state. Verify missing data, units, direction and restart. Use the [cockpit connection map](production/flight/cockpit/CONNECTIONS.md), [instrument sources](production/flight/cockpit/FLIGHT_INSTRUMENT_SOURCES.md), [Windows instrument tests](production/flight/cockpit/instruments/README.md#windows-probe--later-authorised-work) and [release roadmap](production/flight/ROADMAP.md).

Complete the combined instrument and restart checks in [the full first-flight plan](production/flight/FIRST_FLIGHT.md) before production conversion and v0.1 sign-off. Keep handling labelled provisional. Leave advanced avionics, cosmetic passes and multiplayer for later. Weapons and real-world engineering are outside scope. A successful flight leaves [P6](production/QUALITY_GATES.md) open for independent runtime, LOD and performance review.
