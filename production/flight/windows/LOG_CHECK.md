# Read a saved V80 R3 flight log

[Windows start](../../../WINDOWS_START.md) · [Flight tests](VALIDATION.md) · [Earlier R3 results](WINDOWS_LESSONS.md) · [Reader](compare_logs.py) · [Tests](test_compare_logs.py)

Use this after a [player test](VALIDATION.md#first-session). The reader looks for missed observations, changes between runs and signs of a possible regression. It cannot establish a successful flight, who flew it or how closely it matches a real aircraft.

## One flight

1. Note the exact `.miz` filename and whether this was a fresh launch or a reload. After closing DCS, save a local copy of [`dcs.log`](https://www.digitalcombatsimulator.com/en/support/faq/support_ticket/) **before relaunching**. Use a different filename for each launch. Keep logs in a local run folder such as the existing ignored `build/windows/run-…`. Never commit them.
2. In PowerShell at the repository root, run the first two lines below. At the prompt paste the full path to the **saved file**, without surrounding quotes. Read the list of observer starts in file order.
3. For one runway start, run the last line. Replace `runway` with `air` or `approach` to match the [mission actually flown](VALIDATION.md#read-the-right-evidence). Both airborne missions log `case=air`. If you cannot recover the filename, leave the comparison open.

```powershell
$a = Read-Host 'Full path to saved R3 log A'
py -3 -B .\production\flight\windows\compare_logs.py --list "$a"
py -3 -B .\production\flight\windows\compare_logs.py --mission runway "$a"
```

Use [an existing Python 3](../WINDOWS.md#using-an-existing-python-executable) with the standard library. The reader opens only the supplied files, runs no Lua and writes the report to the terminal. It has no game connection. No observer start means **unusable for this check**. Check the [build](WINDOWS_LESSONS.md#which-r3-did-you-test), log and mission. The stock control log has no Tejas observer.

## Check a full runway attempt

```powershell
py -3 -B .\production\flight\windows\compare_logs.py --mission runway --circuit "$a"
```

Use `--circuit` when you intended one continuous departure and landing. Omit it for a short runway check. The reader looks for the following **samples**, in order.

| Part of the attempt | Observations needed |
| --- | --- |
| Start and roll | First occupied sample on the ground at zero recorded ground speed, then a positive reading before flight. |
| Flight | Airborne flag, all three visible legs up, then all three down while still airborne. |
| Return | Ground flag, positive ground speed during rollout, then a recorded zero. Check the three leg positions at the first ground sample. |

The sequence is withheld for a late or interrupted start, missing occupancy or air flag, a timing gap or extra air/ground transitions. Review the individual observations for a possible bounce. A missing observation can mean the event fell between samples or outside the recording. Keep player input, sustained climb, the turn back to the runway, braking and a stable stop on the [manual test card](VALIDATION.md#first-session).

## Compare two attempts

Choose A as the unchanged R3 reference. First compare a repeat of A to learn how much the player runs vary. Then [change one thing](VALIDATION.md#compare-one-change). Use the same mission, DCS version, start conditions and input method. Both files must retain the original R3 markers and `TejasV80` type. Record the installed build separately. The reader cannot identify a converted aircraft by its appearance.

```powershell
$b = Read-Host 'Full path to saved R3 log B'
py -3 -B .\production\flight\windows\compare_logs.py --mission runway --circuit "$a" "$b"
```

**Reload in the same file.** Use `--list` first. If starts 1 and 2 were both the runway mission, the following compares them. For a single selected start pass only `"$a" --run 2` after the mission.

```powershell
py -3 -B .\production\flight\windows\compare_logs.py --mission runway "$a" "$a" --run 1 --other-run 2
```

The report flags changed start or end states, shorter coverage, changes in transition counts and a previously moving surface that stayed flat. Compare both sets of ranges against the actual inputs. It withholds pairwise comparisons without matching DCS headers and occupied samples.

**Cockpit deltas** are B minus A, only for the same device, tick and valid reading. Bank and heading use the shorter signed angular difference. Startup ticks from the two devices and the mission observer use separate clocks. Multiple starts, repeated sequences or stray observer rows can make cockpit attribution ambiguous. Use a fresh launch per file for this comparison. Neither the delta nor a changed final bank angle measures input delay.

## Interpret the report

| Output | How to read it |
| --- | --- |
| `airborne` or `contact` | Interval between adjacent occupied samples with different air flags. The observer requests a first sample at 0.05 s, roughly 0.2 s spacing until 20 s and 1 s spacing thereafter, ending around 300 s. An interval over 1.5 times the scheduled spacing breaks continuity. The reader flags an initial occupied sample later than 0.25 s. These are review rules. |
| `ground_zero` | First recorded zero after a contact transition. Speed is rounded to four decimals. Even a zero at contact cannot establish a full stop. |
| `legs` and `gear` | Visible positions in nose, right, left order. [The cockpit uses different codes](VALIDATION.md#two-different-meanings-of-zero-for-the-gear). A disagreement at contact warrants a frame check. |
| `life` and `Visual range` | Look for a decrease in reported life. Compare right elevons 11/15, left 12/16 and rudder 17 with the input notes. Sparse samples can miss brief movements. |
| `?`, `unknown` or `null` | Missing or invalid evidence. Keep world altitude separate from barometric altitude and ground speed separate from indicated airspeed. See the [field guide](VALIDATION.md#read-the-right-evidence). |

**Example from a simulation of the logger.** Two synthetic traces both started with the gear down. Both bracketed a return to the ground at 21.05–22.05 s. The second showed `0/0/0` at the first ground sample and a later drop in reported life. Check a landing frame and the earlier gear travel before assigning a cause. These times come from test inputs on the Mac and have no value as DCS targets.

**Exit codes** are available in `$LASTEXITCODE`. `0` means a listing or no automated flags, `1` means review the report and `2` means unusable input or selection. Add `--json` for structured output. A zero exit code never awards a flight pass. Append the file IDs, selected starts, observed intervals and next manual check to the [local entry](VALIDATION.md#local-entry). Keep original captures and logs local.

The [parser](r3_log.py) was checked offline against synthetic logs and the shipped R3 scripts exercised with simulated inputs. Compatibility with a fresh Windows log remains to be confirmed. If the reader disagrees with the original log, preserve the original locally and record the discrepancy.
