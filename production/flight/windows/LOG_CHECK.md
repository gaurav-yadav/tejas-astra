# Check a V80 R3 player copy and read saved logs

[Windows start](../../../WINDOWS_START.md) · [Flight tests](VALIDATION.md) · [Earlier R3 results](WINDOWS_LESSONS.md) · [Reader](compare_logs.py) · [Tests](test_compare_logs.py)

**Before the [player test](VALIDATION.md#first-session)**, confirm the package. **After the flight**, [read the saved log](#one-flight) to find missed observations and changes between runs. These checks cannot establish a successful flight, who flew it or how closely it matches a real aircraft.

## Verify the two R3 folders

Use this optional check on the unmodified R3 control. Both [Git checkout options](../WINDOWS.md#fresh-checkout) include the package. The earlier offline source ZIP omits it. Close DCS. Run the first line in PowerShell at the repository root for the source alone. Run the last two lines for a local [player copy](phase7/README.md). Paste the full path to the active profile, such as `C:\Users\YourName\Saved Games\DCS`, without surrounding quotes. Choose the parent of `Mods` and `Missions`.

```powershell
py -3 -B .\production\flight\windows\verify_r3.py
$dcsRoot = Read-Host 'Full path to active Saved Games DCS profile'
py -3 -B .\production\flight\windows\verify_r3.py --profile "$dcsRoot"
```

The [checker](verify_r3.py) verifies the source against the fingerprint of the original R3 files in `d7c93b67`. It then compares **`Mods\aircraft\TejasV80`** and **`Missions\TejasV80`** under the selected profile. Expect `87/87 identical` and no extra entries. A match confirms the selected files only. Verify the loaded aircraft in DCS.

- `0` means the selected check matched. Without `--profile` this covers the repository files alone.
- `1` identifies a difference. Review listed paths and extra entries, including custom additions or old test scripts. Even line-ending changes count. Preserve local work.
- `2` means the reference or path is unusable. Check for a partial checkout, access errors or redirected folders. The checker refuses linked package paths, opens no unexpected installed files and makes no repairs.

## One flight

1. Note the exact `.miz` filename and whether this was a fresh launch or a reload. After closing DCS, save a local copy of [`dcs.log`](https://www.digitalcombatsimulator.com/en/support/faq/support_ticket/) **before relaunching**. Use a different filename for each launch. Keep logs in a local run folder such as the existing ignored `build/windows/run-…`. Never commit them.
2. Run the first two lines in PowerShell at the repository root. Paste the full path to the **saved file**, without surrounding quotes. The list shows observer starts in file order. Use your notes to identify a reload.
3. For one runway start, run the last line. Replace `runway` with `air` or `approach` to match the [mission actually flown](VALIDATION.md#read-the-right-evidence). Both airborne missions log `case=air`. If you cannot recover the filename, leave the comparison open.

```powershell
$a = Read-Host 'Full path to saved R3 log A'
py -3 -B .\production\flight\windows\compare_logs.py --list "$a"
py -3 -B .\production\flight\windows\compare_logs.py --mission runway "$a"
```

**Multiple starts in A?** Append `--run 2` for the second start, or use the number you recorded. The same selection applies to `--circuit`. Use `--other-run` for B. Without a selection the reader exits 2. With a selection it returns the observer report and exits 1 because cockpit ticks cannot be assigned reliably. See the [reload example](#compare-two-attempts).

Use [an existing Python 3](../WINDOWS.md#using-an-existing-python-executable) with the standard library. The reader opens only the supplied files, runs no Lua and writes the report to the terminal. It has no game connection. No observer start means **unusable for this check**. Check the [build](WINDOWS_LESSONS.md#which-r3-did-you-test), log and mission. The stock control log has no Tejas observer. Keep launches separate. Multiple or late DCS launch headers make the input unusable.

## Check a full runway attempt

```powershell
py -3 -B .\production\flight\windows\compare_logs.py --mission runway --circuit "$a"
```

Use `--circuit` when you intended one continuous departure and landing. Omit it for a short runway check. The reader looks for the following **samples**, in order.

| Part of the attempt | Observations needed |
| --- | --- |
| Start and roll | First occupied sample on the ground at zero recorded ground speed, then a positive reading before flight. |
| Flight | Airborne flag, all three visible legs up, then all three down while still airborne. |
| Return | Ground flag, positive ground speed before the first recorded zero, then zero. Later taxi movement cannot substitute for rollout. Check all three visible legs through ground travel. |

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

The report compares the initial air flag and life, initial and final gear, zero versus nonzero endpoint ground speeds, coverage, transition counts and previously moving surfaces that stayed flat. Compare the actual speed, life and movement ranges yourself. For differences in coverage it ignores endpoint timing jitter up to 0.01 s.

The reader withholds comparisons without matching DCS headers or occupied samples, and for identical file copies with the same run number. It also holds pairs whose initial world altitudes differ by at least 625 m. That warning threshold is half the separation of the two airborne mission entries. It is a local check for swapped files. Neither altitude nor a file difference establishes that two matching attempts were flown.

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

## Reproduce the offline check

Run `py -3 -B -m unittest discover -s production/flight/windows` from the root. [`test_documented_contact_example`](test_compare_logs.py) builds both 381-sample traces in temporary files. It checks the same interval, legs and reported life as the example above. The [package tests](test_verify_r3.py) use a temporary profile. They never edit the player copy.

A separate Mac experiment exercised the shipped Lua with simulated inputs. The automated tests inspect the mission text and test the [parser](r3_log.py) with synthetic data. Compatibility with a fresh Windows log remains to be confirmed. If the reader disagrees with the original log, preserve the original locally and record the discrepancy.
