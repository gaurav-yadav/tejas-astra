# Who supplies each cockpit value?

[Mac checklist](../MAC_TODO.md) · [Try the instruments](displays/index.html) · [Read the r04 seated review](../../evidence/mac-cockpit-r04/review.md) · [Windows checks](../FIRST_FLIGHT.md)

**Mac study** · The [browser](displays/displays.js) owns six labelled presets. It draws a number on the left and a needle with a signed number on the right. Blender shows stills from those same screen images. There is no connection between a running browser and Blender or DCS.

**Study 02 · 19 December 2026.** The [parallel flight display lab](instruments/README.md) adds heading, attitude, barometric altitude, RPM, fuel and per-leg indications to the original two readings, with eight synthetic fixtures and offline playback. See the [source evidence](FLIGHT_INSTRUMENT_SOURCES.md) and the local Lua conversion checks. The mappings below and all live Tejas bindings await Windows verification. The six-preset study remains available.

## Proposed game software responsibilities

The visual mesh defines the shape the player sees. The game needs a separate provider for simulated flight behaviour. Controls request changes. Instruments and exterior animation should show the state the provider reports, even if it differs from the input. The table leaves unverified DCS bindings blank.

| Event or value | Intended path | Display unit | DCS binding |
| --- | --- | --- | --- |
| Stick movement | Stick or keyboard → input mapping → flight provider → aircraft motion. Reported surface positions drive visible wing edges. | | |
| Throttle movement | Input mapping → flight provider → simulated engine response. Reported power → cockpit data device → future power indication. | | |
| Indicated airspeed | Simulator airspeed source → cockpit data device checks validity and converts units → left digital display. | KT | |
| Vertical speed | Simulator vertical velocity → cockpit data device checks validity and converts units → right needle and signed readout. | FT/MIN | |
| Page selection | Bezel and key issue one command. A display controller owns the page. Unassigned pages stay unavailable. | | |
| Brightness | Display controller owns presentation. Changing brightness leaves data, units and simulated motion alone. | | |

## Try the state changes

1. Press **1 → 2 → 3 → 1**. The needle centres, rises, falls and recentres.
2. Press **4 → 5 → 6**. Zero retains its units and needle. Loss clears both readings and the needle. Recovery shows 268 KT and +500 FT/MIN once. The centre face always has no assigned page.
3. Press **P** or either **PAGE** bezel twice. The unavailable page gives way to the current preset. Use **− / +** to dim or brighten while keeping the same values. These are local controls. A missing sample is simulated with an explicit empty value. Real timeouts and source validation remain open.

The proposed split follows [the A-4E-C walkthrough](../SOURCES.md#a-4e-c--where-the-boundaries-go), [vertical-speed experiment](../SOURCES.md#experiment-1--one-moving-needle) and [digital readout experiment](../SOURCES.md#experiment-2--one-digital-airspeed-readout).

## Windows questions

- [Control case](../FIRST_FLIGHT.md#1-establish-a-control-case) — Can a player enter and control the test aircraft from a fresh session?
- [Reuse decision](../FIRST_FLIGHT.md#2-decide-what-to-reuse) — Which [flight provider](../SOURCES.md#flight-behaviour-and-cockpit-fidelity-are-independent-choices) works with player control? Standard Flight Model and External Flight Model are untested candidates. Evaluate any [installed avionics dependency](../SOURCES.md#the-closest-precedent-for-borrowing-avionics) separately.
- [Combined restart test](../FIRST_FLIGHT.md#integration-check-before-the-tejas-export) — Which sources, units and bindings are valid? Do visuals and indications agree with reported state after loss, reload and restart?
