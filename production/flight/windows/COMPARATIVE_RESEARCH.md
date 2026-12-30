# Tejas Mk1 · Four questions about flight feel in DCS

[Windows session card](../../../WINDOWS_START.md) · [Aircraft reference](AIRCRAFT_REFERENCE.md) · [Flight model](FLIGHT_MODEL.md) · [Windows lessons](WINDOWS_LESSONS.md) · [Validation](VALIDATION.md)

After the stock check, use [V80 Phase 7 R3](phase7/README.md) and `TejasV80-air.miz`. These optional comparisons require no extra modules. [V93](../visual/cockpit-31/WINDOWS.md) is artwork awaiting Windows conversion and game checks.

## Mirage 2000C · What keeps moving after release?

The [DCS 2.7.18.30348 Open Beta notes](https://www.digitalcombatsimulator.com/en/news/changelog/openbeta/2.7.18.30348/) describe independent inner and outer elevons on RAZBAM’s M-2000C. The [R3 report](phase7/README.md#r3-handling-checks) records further bank change after the roll input ended. Its raw trace is absent from this checkout.

**In R3**, watch the stick and bank reading in cockpit view (F1) as you release a roll input. Repeat in exterior view (F2) and check whether each elevon returns to its starting position. Continued bank change alone cannot prove a stuck input. Leave Mirage travel and timing out of the comparison.

## Gripen C · Do larger pitch inputs feel distinct?

[Saab’s Gripen C sheet, p. 2, item 15](https://www.saab.com/globalassets/products/aeronautics/gripen-c-series/gripen_c_factsheet.pdf#page=2) shows a canard ahead of the wing. [DRDO’s Tejas overview, p. 22](https://www.drdo.gov.in/drdo/sites/default/files/schemes_services/DRDO-Product-for-Export-2021_web.pdf#page=22) describes a tailless compound delta. Shape alone cannot predict pitch response in DCS.

**In R3**, use a pitch axis if available. Compare a small input and a larger one of equal duration at matching speed and trim. Does the nose move farther by release, only later, or neither? The [earlier high-speed comparison](phase7/README.md#lessons-for-the-next-build) used different starting speeds.

The [Community JAS-39C maintainers](https://github.com/whisky-actual/Community-JAS-39-C/blob/be0739d9c7d3905306b92551bc68dccd5d509552/README.md#L55-L60) separately reported ground and low-speed limitations in their DCS mod. That experience makes a useful case for keeping the [R3 runway and approach tests](VALIDATION.md#first-session) even when the air start works. It establishes no fault in Tejas.

## F-16C · Does the visible response match the input?

The [DCS Viper guide, p. 2](https://www.digitalcombatsimulator.com/upload/iblock/e78/33zl8132hi71d3tv0194vvkzpzl3mrr6/DCS%20F-16C%20Early%20Access%20Guide%20EN.pdf#page=2) covers Block 50. Its [Controls Indicator, pp. 25–26](https://www.digitalcombatsimulator.com/upload/iblock/e78/33zl8132hi71d3tv0194vvkzpzl3mrr6/DCS%20F-16C%20Early%20Access%20Guide%20EN.pdf#page=25) shows stick position and trim separately. Keep the existing Tejas bindings and curves.

**In R3**, note the command, animated stick direction and first change in pitch or bank. If a pitch command raises the nose while the stick moves sideways, flag the animation for review. The [stick and elevons](phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/flight_data.lua) share input readings. Check the horizon independently.

## FA-50 · What changes first after a throttle input?

[GE Aerospace](https://www.geaerospace.com/military-defense/engines/f404) lists the F404-GE-102 for the FA-50 and F404-GE-IN20 for Tejas Mk1. The shared family name cannot predict throttle response in DCS.

**In R3**, the [air start](phase7/README.md) begins at low power. Note the initial speed trend, then compare lever movement, indicated RPM and airspeed after one throttle change. If RPM rises while speed is still falling, record both observations. The [scripted check](phase7/README.md#lessons-for-the-next-build) left engine response time open.

**Source limits**

Eagle Dynamics publishes the Mirage notes and Viper guide. The Gripen mod report concerns that release only. Saab and DRDO describe aircraft layouts. Both engine labels come from one GE list. Keep R3 observations local and derive no tuning values from these comparisons.
