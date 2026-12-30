# Check a V80 R3 player copy and read saved logs

[Windows start](../../../WINDOWS_START.md) · [Flight tests](VALIDATION.md) · [Earlier R3 results](WINDOWS_LESSONS.md) · [Reader](compare_logs.py) · [Tests](test_compare_logs.py)

**Before the [player test](VALIDATION.md#first-session)**, confirm the package. **After the flight**, [read the saved log](#one-flight) to find missed observations and changes between runs. These checks cannot establish a successful flight, who flew it or how closely it matches a real aircraft.

**No logs yet?** Try the [interactive example](#interactive-chart). It runs entirely offline.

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
- `2` means the reference or path is unusable. Check for a partial checkout, access errors or redirected folders. Use a trusted profile path. The checker rejects a linked profile directory and linked components within the two package paths. It does not audit the profile's ancestors. Windows can resolve differences in the root folder names' capitalisation. The checker opens no unexpected installed files and makes no repairs.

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

Use [an existing Python 3](../WINDOWS.md#using-an-existing-python-executable) with the standard library. The reader runs no Lua and has no game connection. By default it reports to the terminal. Only [`--html`](#interactive-chart) saves a file. No observer start means **unusable for this check**. Check the [build](WINDOWS_LESSONS.md#which-r3-did-you-test), log and mission. The stock control log has no Tejas observer. Keep launches separate. Multiple or late DCS launch headers make the input unusable.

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

The report compares the initial air flag and life, initial and final gear, zero versus nonzero endpoint ground speeds, coverage and transition counts. It flags a surface that moved in A when B has at least two valid readings with no observed variation. Compare the actual speeds, life and movement ranges yourself. For differences in coverage it ignores endpoint timing jitter up to 0.01 s.

The reader withholds a comparison if the DCS versions are missing or different, either run lacks occupied samples, the same start is selected from identical file copies or only one file carries the synthetic example label. An unmarked log still needs a known origin.

For each run, the first valid occupied world altitude at or before 0.25 s is the startup check. An airborne mission with no such reading needs review before comparison. A difference of 625 m or more between the two starting altitudes, or between one airborne start and its declared mission entry, also blocks the comparison. This threshold is half the separation of the two [airborne mission entries](VALIDATION.md#read-the-right-evidence). Altitude cannot identify the mission by itself.

**Cockpit deltas** are B minus A, only for the same device, tick and valid reading. Bank and heading use the shorter signed angular difference. Startup ticks from the two devices and the mission observer use separate clocks. Multiple starts, repeated sequences or stray observer rows can make cockpit attribution ambiguous. Use a fresh launch per file for this comparison. Neither the delta nor a changed final bank angle measures input delay.

## Interactive chart

Use an existing local folder for the output. If you already created a [worksheet](../../../WINDOWS_START.md#open-this-checkout), `build\windows` exists. Otherwise the first line below creates just the ignored folder. Run from the repository root in PowerShell.

```powershell
if (-not (Test-Path -LiteralPath .\build\windows)) { New-Item -ItemType Directory -Path .\build\windows | Out-Null }
py -3 -B .\production\flight\windows\compare_logs.py --example --html .\build\windows\r3-example.html
```

Open `build\windows\r3-example.html` locally. **Exit 1 is expected for this example.** It contains [synthetic signals](r3_example.py) with deliberate faults. No DCS session took place. Select the underlined contact interval in B and compare all three legs. Switch to **Surfaces** and choose **First 20 seconds** to see the flat left-side readings in B. These signals only exercise the reader.

For your own [saved runs A and B](#compare-two-attempts), use a fresh filename for each report. Omit `"$b"` to inspect one run.

```powershell
py -3 -B .\production\flight\windows\compare_logs.py --mission runway --circuit "$a" "$b" --html .\build\windows\runway-01.html
```

The [viewer](r3_review.html.in) embeds selected readings in the new file and omits raw log lines and source paths. It uses no external resources and refuses an existing filename. Use local paths for the profile, logs and output. The tools follow the paths you supply, including mapped drives, and cannot tell which folders sync to an external service. Keep reports local alongside the evidence.

- **Flight** shows world altitude, horizontal ground speed, vertical speed and reported life. The text report gives the low and high airborne samples with their first observed times. They describe this capture only.
- **Landing gear** separates the nose, right and left positions. **Surfaces** shows the four elevon arguments and rudder. Lines connect adjacent readings. Use the slider or arrow keys for actual sample values. A dash means there was no valid reading there.
- A shared time axis measures elapsed observer time per mission. It does not synchronise pilot actions. The viewer disables overlays for [withheld comparisons](#compare-two-attempts). Expand the separate startup table for the two cockpit devices.

## Interpret the report

| Output | How to read it |
| --- | --- |
| `airborne` or `contact` | Interval between adjacent occupied samples with different air flags. The observer requests a first sample at 0.05 s, roughly 0.2 s spacing until 20 s and 1 s spacing thereafter, ending around 300 s. An interval over 1.5 times the scheduled spacing breaks continuity. The reader flags an initial occupied sample later than 0.25 s. These are review rules. |
| `ground_zero` | First recorded zero after a contact transition. Speed is rounded to four decimals. Even a zero at contact cannot establish a full stop. |
| `legs` and `gear` | Visible positions in nose, right, left order. [The cockpit uses different codes](VALIDATION.md#two-different-meanings-of-zero-for-the-gear). At contact, check a frame for any disagreement. A missing leg reading leaves the state unknown. |
| `life` and `Visual range` | Look for a decrease in reported life. Compare right elevons 11/15, left 12/16 and rudder 17 with the input notes. Sparse samples can miss brief movements. |
| `?`, `unknown` or `null` | Missing or invalid evidence. Keep world altitude separate from barometric altitude and ground speed separate from indicated airspeed. See the [field guide](VALIDATION.md#read-the-right-evidence). |

**Example from a simulation of the logger.** Two synthetic traces both started with the gear down. Both bracketed a return to the ground at 21.05–22.05 s. The second showed `0/0/0` at the first ground sample and a later drop in reported life. Check a landing frame and the earlier gear travel before assigning a cause. These times come from test inputs on the Mac and have no value as DCS targets.

**Exit codes** are available in `$LASTEXITCODE`. `0` means a listing or no automated flags, `1` means review the report and `2` means unusable input or selection. Add `--json` for structured output. A zero exit code never awards a flight pass. Append the file IDs, selected starts, observed intervals and next manual check to the [local entry](VALIDATION.md#local-entry). Keep original captures and logs local.

## Reproduce the offline check

Run `py -3 -B -m unittest discover -s production/flight/windows` from the root. [`test_documented_contact_example`](test_compare_logs.py) builds both 381-sample traces in temporary files. It checks the same interval, legs and reported life as the example above. The [package tests](test_verify_r3.py) use a temporary profile. They never edit the player copy.

A separate Mac experiment exercised the shipped Lua with simulated inputs. The automated tests inspect the mission text and test the [parser](r3_log.py) with synthetic data. Compatibility with a fresh Windows log remains to be confirmed. If the reader disagrees with the original log, preserve the original locally and record the discrepancy.
