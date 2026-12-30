# Tejas Mk1 · Which figures can Windows use?

[Windows start](../../../WINDOWS_START.md) · [Current game settings](FLIGHT_MODEL.md) · [Windows measurements](WINDOWS_LESSONS.md) · [Test plan](VALIDATION.md)

**Use the single-seat Indian Air Force Mk1 as the reference.** The project aircraft has a fictional serial. Keep the working R3 values fixed for the first V93 visual comparison. A published limit gives context for a later investigation. It cannot predict the response to a particular controller input.

## Why the dates matter

The [2016 Mk1 induction report](#source-access) describes the earlier aircraft. The Ministry of Defence reported an expanded flight envelope at [Final Operational Clearance in February 2019](https://www.pib.gov.in/PressReleasePage.aspx?PRID=1565667&lang=2&reg=3). [No. 18 Squadron received that standard in May 2020](https://www.pib.gov.in/PressReleasePage.aspx?PRID=1627268&lang=2&reg=48). Those notices give no numerical translation between the two standards.

The [Department of Defence Production page](https://www.ddpmod.gov.in/en/resources/products/lca-tejas) covers several configurations. HAL's [brochure, PDF page 6](https://hal-india.co.in/backend/wp-content/uploads/2022/12/LCA.pdf#page=6) explicitly labels its table **Mk1A**. Keep its 6,950 kg empty mass out of the Mk1 baseline, even though the overall dimensions match. The tandem trainer, naval prototypes and Mk2 are also outside this comparison.

## What to expect from the controls

The [DRDO catalogue, printed p. 2](https://www.drdo.gov.in/drdo/sites/default/files/schemes_services/DRDO-Product-for-Export-2021_web.pdf#page=22) identifies a tailless compound delta with relaxed static stability. The [Ministry’s 2013 initial clearance announcement](https://www.pib.gov.in/newsite/PrintRelease.aspx?lang=2&reg=48&relid=102056) describes the single-seater and its digital fly-by-wire system. The wing outline alone tells us little about what a pilot feels through the controls.

An [ADA paper in Defence Science Journal, 2006, abstract on p. 13](https://doi.org/10.14429/dsj.56.1863) describes consistent handling across flight conditions as a design aim. It predates production. Its abstract gives no Mk1 target for pitch change, roll rate or settling time. In DCS, first ask whether small and large inputs remain distinguishable at each matched starting speed. Use the [R3 observations](WINDOWS_LESSONS.md#what-changed-from-r2) for comparison. Identical angles at different speeds are not a requirement.

## Published figures and decisions

Confidence refers to the public claim for the stated version. **High** means a directly identified Mk1 figure or matching primary sources. **Qualified** means configuration, date, definition or access limits its use. **Open** means the sources reviewed do not establish a value. See [source access](#source-access) for the older tables.

| Quantity | Evidence | Decision for this project |
| --- | --- | --- |
| Length, span, height | 13.20 m × 8.20 m × 4.40 m in the [2015 and 2016 Mk1 tables](#source-access) and [government listing](https://www.ddpmod.gov.in/en/resources/products/lca-tejas). | **High** for overall size. The tables leave reference points, stance and tyre compression unspecified. Use the saved model for visual alignment. |
| Wing area | 38.4 m² in the earlier [DRDO 2011 record](#source-access). | **Qualified.** R3 inherited this provisional reference area. The archived table could not be rechecked and the area convention remains open. Tracing the visible wing would introduce another definition. |
| Empty mass | 6,560 kg in the [ADA fighter table](#source-access) and 6,500 kg in [DRDO 2016](#source-access). | **Qualified.** R3 uses 6,560 kg. The 60 kg discrepancy has no verified explanation. Keep both records separate. |
| Clean takeoff mass | 9,800 kg in the 2015 and 2016 Mk1 tables. | **High** for the published label. Mapping it to `M_nominal` was a game choice. [Check the mission mass assumption](FLIGHT_MODEL.md#mass-and-fuel) before comparing runs. |
| Maximum takeoff mass | 13,300 kg in the 2011 record. The later [DRDO catalogue, §1.1](https://www.drdo.gov.in/drdo/sites/default/files/schemes_services/DRDO-Product-for-Export-2021_web.pdf#page=22) and [government listing](https://www.ddpmod.gov.in/en/resources/products/lca-tejas) give 13,500 kg. | **Qualified** for a particular Mk1. R3 follows the later figure. The sources leave the reason for the change unresolved. |
| Speed | The 2016 table prints Mach 1.8 under speed. The [later catalogue](https://www.drdo.gov.in/drdo/sites/default/files/schemes_services/DRDO-Product-for-Export-2021_web.pdf#page=22) and government listing give Mach 1.6 maximum. | **Qualified.** Neither establishes matched configuration, altitude or test conditions. Preserve the separate claims. R3's `Mach_max` is a planning field. |
| Service ceiling and load limits | 50,000 ft and +8 / −3.5 g in the 2016 table and [government listing](https://www.ddpmod.gov.in/en/resources/products/lca-tejas). | **High** for the headline figures. They supply no schedule by speed or mass. They are unsuitable as player pass criteria. |
| Internal fuel, installed thrust, handling curves | The sources below do not resolve these for the selected configuration. | **Open.** Preserve the provisional values and identify each simulation result by build. |

## Three different thrust figures

GE identifies the **F404-GE-IN20** for the first operational squadron. Its [2007 announcement](https://www.geaerospace.com/news/press-releases/defense-engines/f404-ge-in20-engines-ordered-india-light-combat-aircraft) describes an **uninstalled** test above 19,000 lbf and prints 85 kN. The [GE family sheet, p. 2](https://www.geaerospace.com/sites/default/files/2022-01/F404%20Family%20Data%20Sheet_UPDATED.pdf#page=2) lists the IN20 in the 19,000 lb / 84 kN thrust class at sea level on a standard day. The government listing gives 85 kN with afterburner.

R3's [Mach-zero row](phase7/Mods/aircraft/TejasV80/TejasV80.lua) contains **52 kN dry and 80 kN with afterburner**. Both are game inputs. The differences above cannot establish an installation loss, fuel flow, spool time or a correction to the other rows.

## Source access

Checked 30 December 2026. The table above is usable offline. The `RECIPE.md` mentioned in the Lua header belongs to an earlier project. No access to that checkout is required.

- **DRDO, Technology Focus, February 2011**, [archived issue](https://web.archive.org/web/20110322031428id_/http://www.drdo.gov.in/drdo/pub/techfocus/2011/feb%202011%20.pdf), printed p. 3, PDF p. 2. The earlier Windows research recorded a visual reading of the table. The original URL now returned 404 and the archive rate-limited this check. Treat the area and older maximum mass as inherited evidence.
- **Aeronautical Development Agency, February 2015**, [archived brochure](https://web.archive.org/web/20171116055959id_/http://www.tejas.gov.in/ADA-Tejas%20Brochure-2015.pdf), Mk1 fighter, printed p. 2, PDF p. 4. The [indexed reproduction](https://www.scribd.com/document/294427625/ADA-Tejas-Brochure-2015) agrees with the earlier transcription of the masses. The archive was unavailable. This reproduction counts as the same source.
- **DRDO Newsletter, August 2016**, vol. 36 no. 8, [original PDF, p. 4](https://www.drdo.gov.in/drdo/sites/default/files/newsletter-document/August_16.pdf#page=4), “LCA AF MK1”. The indexed bulletin text was readable. The live PDF returned 404. Its figures are recorded above so a broken link need not delay the Windows test.
- **Later cross-checks.** The DRDO catalogue, HAL brochure, GE release and data sheet, Ministry notices and department listing were available directly. The [comparison guide](COMPARATIVE_RESEARCH.md) explains the much narrower role of other aircraft.
