---
name: dcs-evidence
description: Check the Tejas DCS R3 repository or selected player copy, interpret saved dcs.log runs, compare attempts, or identify missing Windows retest evidence. Use for offline evidence, including differences between a package check and player flight.
---

# DCS Evidence

Read the [session card](../../../WINDOWS_START.md) and [package and log guide](../../../production/flight/windows/LOG_CHECK.md). Work from the project root with existing Python 3 and `-B`. Use only supplied local paths. Keep raw logs and personal paths private. Default to terminal output. Never install, repair or launch DCS during this check.

- **Which copy?** `production/flight/windows/start.py` checks V80 and the archived Phase 3 input study. `production/flight/windows/verify_r3.py` checks the R3 source. Add `--profile` only for a specifically identified player profile. Report exactly which copy matched or differed. Leave the loaded build unverified without runtime evidence.
- **Which run?** Use `production/flight/windows/compare_logs.py --list` on each saved log first. Identify the actual `.miz` filename, build, launch or reload and observer start from the operator's notes. Both airborne missions log `case=air`. Never choose between them from that tag. If identity is missing, list observations and leave the mission-specific comparison open.
- **What changed?** Use the [test card](../../../production/flight/windows/VALIDATION.md#read-the-right-evidence) and documented `--mission`, `--run` and `--other-run` choices. Use `--circuit` only for one continuous runway attempt. Report withheld comparisons, sampling gaps and the last supported event. Compare like conditions and record uncontrolled differences. Check [earlier Windows results](../../../production/flight/windows/WINDOWS_LESSONS.md) against the same build.
- **What remains?** A zero exit from `--list` only confirms the listing. For a log report, 0 means no automated flags, 1 needs review and 2 means unusable input or selection. Label `--example` as synthetic. Keep scripted, AI and player observations separate. A clean report alone cannot establish pilot input, successful flight or P6. Name the next missing observation.
