# Tejas Mk1 · Which figures can Windows use?

[Windows start](../../../WINDOWS_START.md) · [Current game settings](FLIGHT_MODEL.md) · [Windows measurements](WINDOWS_LESSONS.md) · [Test plan](VALIDATION.md)

**Use the single-seat Indian Air Force Mk1 as the reference.** The project aircraft has a fictional serial. Keep the working R3 values fixed for the first V93 visual comparison. A published limit gives context for a later investigation. It cannot predict the response to a particular controller input.

## Why the dates matter

The Ministry of Defence dates [Initial Operational Clearance (IOC-I) to January 2011 and IOC-II to December 2013](https://www.pib.gov.in/newsite/PrintRelease.aspx?lang=2&reg=48&relid=102056). The 2011 table predates the [first series production handover in January 2015](https://www.pib.gov.in/newsite/PrintRelease.aspx?lang=2&reg=48&relid=116704). No. 45 Squadron received IOC aircraft in [July 2016](#source-access). [Final Operational Clearance (FOC) in February 2019](https://www.pib.gov.in/PressReleasePage.aspx?PRID=1565667&lang=2&reg=3) expanded the flight envelope. [No. 18 Squadron received that standard in May 2020](https://www.pib.gov.in/PressReleasePage.aspx?PRID=1627268&lang=2&reg=48). The notices do not quantify the change.

The [Department of Defence Production page](https://www.ddpmod.gov.in/en/resources/products/lca-tejas) covers several configurations. The [2021 contract notice](https://www.pib.gov.in/Pressreleaseshare.aspx?PRID=1694844&lang=2&reg=3) separates **73 Mk1A fighters** from **10 Mk1 trainers**. Neither group represents the single-seat Mk1. HAL's [brochure, PDF page 6](https://hal-india.co.in/backend/wp-content/uploads/2022/12/LCA.pdf#page=6) labels its table **Mk1A**. Keep its 6,950 kg empty mass out of the Mk1 baseline, even though the overall dimensions match. Naval prototypes and Mk2 are also outside this comparison.

## What to expect from the controls

The [DRDO catalogue, printed p. 2](https://www.drdo.gov.in/drdo/sites/default/files/schemes_services/DRDO-Product-for-Export-2021_web.pdf#page=22) identifies a tailless compound delta with relaxed static stability. The [Ministry’s 2013 initial clearance announcement](https://www.pib.gov.in/newsite/PrintRelease.aspx?lang=2&reg=48&relid=102056) describes the single-seater and its digital fly-by-wire system. The wing outline alone tells us little about what a pilot feels through the controls.

An [ADA paper in Defence Science Journal, 2006, abstract on p. 13](https://doi.org/10.14429/dsj.56.1863) describes consistent handling across flight conditions as a design aim. It predates production. Its abstract gives no Mk1 target for pitch change, roll rate or settling time. In DCS, first ask whether small and large inputs remain distinguishable at each matched starting speed. Use the [R3 observations](WINDOWS_LESSONS.md#what-changed-from-r2) for comparison. Identical angles at different speeds are not a requirement.

### What pilots described

In [a 2018 interview with No. 45 Squadron](https://www.newindianexpress.com/nation/2018/jan/27/intelligent-tejas-does-the-talking-pilots--engineers-are-not-complaining-1764203.html), Wing Commander Samarth Dhankar emphasised how readily Tejas responded to his inputs. The account distinguishes two-seat training from solo flying. It does not identify the aircraft behind that particular impression. [Test pilot Group Captain Rajeev Joshi in 2020](https://hushkit.net/2020/01/25/flying-fighting-in-hal-tejas-interview-with-test-pilot-rajeev-joshi/) described ongoing changes to the initial response following fleet feedback. He had flown prototypes, limited-series and in-service aircraft.

**Use these impressions to ask better questions.** After each [matched R3 run](VALIDATION.md#compare-one-change), note whether a small correction was easy to place, whether a larger input felt distinct and whether the player needed to correct again after release. Record the device and starting trim. Neither interview establishes a response time, a trainer difference or a target curve for a particular production build.

## Published figures and decisions

Confidence refers to the public claim for the stated version. **High** means a directly identified Mk1 figure or matching primary sources. **Qualified** means configuration, date, definition or access limits its use. **Open** means the sources reviewed do not establish a value. See [source access](#source-access) for the older tables.

| Quantity | Evidence | Decision for this project |
| --- | --- | --- |
| Length, span, height | 13.20 m × 8.20 m × 4.40 m in the [2015 and 2016 Mk1 tables](#source-access). The [government listing](https://www.ddpmod.gov.in/en/resources/products/lca-tejas) labels the middle dimension “Width”. | **High** for overall size. The tables leave reference points, stance and tyre compression unspecified. Use the saved model for visual alignment. |
| Wing area | The earlier [DRDO 2011 record](#source-access) and [Air Marshal Anil Chopra's 2022 Mk1 comparison](https://indiandefencereview.com/operational-capability-of-lca-tejas-variants/) both give 38.4 m². | **Qualified.** R3 uses this figure. The archive remains unavailable and the later article does not define the area convention or establish independent measurement. Tracing the visible wing would introduce another definition. |
| Empty mass | 6,560 kg in the [ADA fighter table](#source-access) and 6,500 kg in [DRDO 2016](#source-access). | **Qualified.** R3 uses 6,560 kg. The 60 kg discrepancy has no verified explanation. Keep both records separate. |
| Clean takeoff mass | Both [Mk1 tables](#source-access) label 9,800 kg “Take-off Clean”. Neither specifies the fuel quantity. | **High** for the published label. Mapping it to `M_nominal` was a game choice. [Check the mission mass assumption](FLIGHT_MODEL.md#mass-and-fuel) before comparing runs. |
| Maximum takeoff mass | The [2011 record](#source-access) gives 13,300 kg. In a [2019 interview, ADA chief Girish Deodhare](https://www.ajaishukla.com/2019/12/rs-26000-crore-order-for-tejas-mark-1a.html) explicitly identifies **13.5 tonnes for Mark 1**. The [DRDO catalogue, §1.1](https://www.drdo.gov.in/drdo/sites/default/files/schemes_services/DRDO-Product-for-Export-2021_web.pdf#page=22) and [government listing](https://www.ddpmod.gov.in/en/resources/products/lca-tejas) agree for the family. | **High** for 13,500 kg as the later published Mk1 figure used by R3. Neither the 2015 nor the 2016 Mk1 table lists a maximum takeoff mass. The reason for the earlier difference and any change at FOC remain open. |
| Internal fuel | [Ajai Shukla's 2019 report](https://www.ajaishukla.com/2019/12/rs-26000-crore-order-for-tejas-mark-1a.html) gives 2,400 kg for Mark 1 in a comparison with Mark 2. [Chopra's 2022 account](https://indiandefencereview.com/operational-capability-of-lca-tejas-variants/) gives 2,458 kg. | **Qualified.** The first value is the reporter's parenthetical figure. Neither account specifies usable versus total fuel or explains the 58 kg difference. Keep [2,400 kg in the R3 mission](FLIGHT_MODEL.md#mass-and-fuel). |
| Speed | The 2016 table prints Mach 1.8 under speed. The [later catalogue](https://www.drdo.gov.in/drdo/sites/default/files/schemes_services/DRDO-Product-for-Export-2021_web.pdf#page=22) and government listing give Mach 1.6 maximum. | **Qualified.** Neither establishes matched configuration, altitude or test conditions. Preserve the separate claims. R3's `Mach_max` is a planning field. |
| Service ceiling and load limits | 50,000 ft and +8 / −3.5 g in the 2016 table and [government listing](https://www.ddpmod.gov.in/en/resources/products/lca-tejas). | **High** for the headline figures. They supply no schedule by speed or mass. They are unsuitable as player pass criteria. |
| Installed thrust and handling curves | The sources below do not resolve these for the selected configuration. | **Open.** Preserve the provisional values and identify each simulation result by build. |

The [2015 government audit, §4.5.3, printed p. 50](https://cag.gov.in/webroot/uploads/download_audit_report/2015/Union_Performance_Defense_Design__Manufacture_Light_Combat%20Aircraft_17_2015_chapter_7.pdf#page=13) cites HAL records for limited series production aircraft. It lists LSP 1 at 6,707 kg **empty** (without fuel) and 9,799 kg **basic** (with fuel). The near match to 9,800 kg cannot establish what the Mk1 **clean** figure includes. Keep R3 mission fuel fixed for the comparison.

## Three different thrust figures

GE identifies the **F404-GE-IN20** for the first operational squadron. Both GE releases report **uninstalled** thrust above 19,000 lbf. The [February 2007 order announcement](https://www.geaerospace.com/news/press-releases/defense-engines/f404-ge-in20-engines-ordered-india-light-combat-aircraft) prints **85 kN** and the [June 2008 first flight report](https://www.geaerospace.com/news/press-releases/defense-engines/f404-ge-in20-powers-tejas-aircraft-successful-first-flight) prints **84 kN** for the preceding evaluations.

The [GE family sheet, p. 2](https://www.geaerospace.com/sites/default/files/2022-01/F404%20Family%20Data%20Sheet_UPDATED.pdf#page=2) lists the IN20 in the 19,000 lb / 84 kN **thrust class** at sea level on a standard day. The [government listing](https://www.ddpmod.gov.in/en/resources/products/lca-tejas) gives **85 kN with afterburner** without specifying installation conditions.

The `>85 kN` comment above [R3's Mach-zero row, lines 167–168](phase7/Mods/aircraft/TejasV80/TejasV80.lua) is more precise than the GE releases support. The game inputs are **52 kN dry and 80 kN with afterburner**. The published figures cannot establish an installation loss, fuel flow, spool time or a correction to the other rows.

## Source access

Checked 30 December 2026. The table above is usable offline. The `RECIPE.md` mentioned in the Lua header belongs to an earlier project. No access to that checkout is required.

- **DRDO, Technology Focus, February 2011**, [archived issue](https://web.archive.org/web/20110322031428id_/http://www.drdo.gov.in/drdo/pub/techfocus/2011/feb%202011%20.pdf), printed p. 3, PDF p. 2. Earlier Windows research recorded a visual reading of the table. The original URL returned 404. The archive rate-limited the earlier check and remained unavailable. Treat the area and older maximum mass as inherited evidence.
- **Aeronautical Development Agency, February 2015**, [archived brochure](https://web.archive.org/web/20171116055959id_/http://www.tejas.gov.in/ADA-Tejas%20Brochure-2015.pdf), Mk1 fighter, printed p. 2, PDF p. 4. The [indexed reproduction](https://www.scribd.com/document/294427625/ADA-Tejas-Brochure-2015) agrees with the earlier transcription of the masses. The archive was unavailable. This reproduction counts as the same source.
- **DRDO Newsletter, August 2016**, vol. 36 no. 8, [original PDF, p. 4](https://www.drdo.gov.in/drdo/sites/default/files/newsletter-document/August_16.pdf#page=4), “LCA AF MK1”. The indexed bulletin text was readable. The live PDF returned 404. Its figures are recorded above so a broken link need not delay the Windows test.
- **Later cross-checks.** The government audit, DRDO catalogue, HAL brochure, GE releases and data sheet, Ministry notices and department listing were available directly. The [comparison guide](COMPARATIVE_RESEARCH.md) explains the much narrower role of other aircraft.
