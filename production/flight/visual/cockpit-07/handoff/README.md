# V80 Windows handoff preflight

Run from the project root with Python 3 and the standard library. On macOS substitute `.venv/bin/python` for `py -3`.

```powershell
py -3 -B production/flight/visual/cockpit-07/handoff/preflight.py
py -3 -B production/flight/visual/cockpit-07/handoff/preflight.py --json --require-evidence
py -3 -B production/flight/visual/cockpit-07/handoff/test_preflight.py
```

The first command verifies the V80 bytes against the recorded digest, revision log and Studio inventory. It cross-checks object, packed image and action counts, requires distinct nonblank action names, checks four handoff documents and reuses the [production checker](../../../../check.py) for registry validation. It verifies the reviewed blank worksheet from the `Test session` heading onward. This prevents copying prior results or a partial checklist into a fresh session. The six stock rows include separate keyboard and controller results. It does not open Blender or modify the checkout.

The evidence inventory follows the P6 view keys in the checker. Without arguments it uses the registered P6 record if one exists. At the current P5 baseline all four views and the runtime log are marked **NOT SUPPLIED**. This refers only to registered or explicitly selected inputs. Local folders are never searched for screenshots.

For a local rehearsal add any of `--viewer FILE`, `--simulator FILE`, `--reload FILE`, `--lod FILE` and `--runtime-log FILE`. Supplied paths replace the entire registered set for that run, preventing accidental mixing of evidence. These are optional arguments. Use separate PNG or JPEG captures and a nonblank UTF-8 text, Markdown or log file. Keep the files and any personal paths local. The check examines image signatures, extensions, end markers and repeated bytes. It rejects NUL characters in the runtime log. It cannot decode or judge the images, authenticate the log, determine if the evidence is for V80 or verify any runtime behaviour.

| Exit | Meaning |
| --- | --- |
| 0 | Local inputs match, with any required files supplied. |
| 1 | One or more evidence inputs absent when `--require-evidence` was requested. |
| 2 | Invalid checkout, invalid arguments or broken supplied file. |

For a fresh local test worksheet, follow the [start guide](../../../../../WINDOWS_START.md). Begin with the [Windows control case](../../../WINDOWS.md), use the [worksheet](../../../testbench/WINDOWS-CHECKS.md) and follow the [runtime review criteria](../../../../QUALITY_GATES.md). P6 requires measured performance, state and LOD comparisons, viewer and simulator review on the tested Windows build. File checks do not establish acceptance.

When intentionally revising the tracked blank form, review the session fields, row ownership, starting status and empty result cells first. Update `BLANK_SESSION` in [preflight.py](preflight.py) for the UTF-8 text from `## Test session` to the end, with LF line endings and one final newline. Run [the preflight tests](test_preflight.py) and [the generated worksheet tests](../../../windows/test_start.py). Personal notes belong only in the ignored run.
