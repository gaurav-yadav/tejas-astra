# What should a Tejas pilot see?

**Mac studio research brief · 27 December 2026**

[Startup evidence](#what-the-clock-measures) · [Design influences](#where-the-tejas-design-comes-from) · [International comparison](#different-answers-to-the-same-attention-problem) · [Camera study](#an-experiment-the-comparison-changed) · [HUD comparison](#what-can-the-pilot-see-through-the-hud)

## Reading guide

The most useful comparison is how pilots find the information they need. Early F-16 accounts describe the risk of concentrating too much on the HUD. Some MiG-29 pilots describe pulling information together from several places. An Indian pilot familiar with the MiG valued its conventional dials. For Tejas we can test both risks by checking how easily a player can look outside, find a reading, and notice a missing value. The interviews and their limits are [listed below](#different-answers-to-the-same-attention-problem).

| For a closer look | Read on GitHub |
| --- | --- |
| Which single-seat cabin photographs support the layout? | [Cockpit reference study](../cockpit/RESEARCH.md) |
| Which details are invented for the demo? | [Evidence map](EVIDENCE.md) |
| Which motion came from footage? | [Video reference ledger](../../../References/Motion-19/README.md) |
| What actually ran on the Mac? | [Test results and screenshots](../../evidence/mac-studio-05/README.md) |
| Which parts still need DCS? | [First flight validation plan](../FIRST_FLIGHT.md) |

![The V80 preview copy viewed from behind the centre grip, with the six displays on and the runway visible through the HUD](../../evidence/mac-studio-05/08h/SeatLit.jpg)

*This is a capture from the game artwork. The photographs and accounts cited below are external evidence.*

## First decision

Separate **screen power**, **engine indication** and **system check outcome**. A green running lamp cannot tell the player all three. The first prototype reports describe a check after the engine was started. They give no production Mk1 cold-to-idle time. Preserve a fast fixture for testing and give the player control of the uncertain interval in the visual study. Do not display a taxi clearance.

## What the clock measures

| Evidence | What happened | How far it takes us |
| --- | --- | --- |
| [Flight-test director's account of the first LCA flight](https://www.bharat-rakshak.com/IAF/history/2000s/rajkumar/) · TD-1, 4 January 2001 | Ground checks began at about 09:15. The taxi request came at 10:00. Much of the interval involved ground coordination and tests. The account describes a 10–12 minute prototype diagnostic, alongside his generic comparison of about a minute for an aircraft in service. | The 45 minutes describe a historic test event. Neither the full interval nor the shorter comparison measures Mk1 engine spin-up. |
| [Air Marshal Raghunath Nambiar, Livefist](https://www.livefistdefence.com/25-years-on-my-recollections-of-the-1st-tejas-flight/) · chase pilot, same event | He remembers nearly ten minutes of diagnostics and hearing the successful outcome. | Corroborates a distinct check. Two perspectives on a single event still give a sample of one. |
| [Ministry of Defence, IOC announcement](https://www.pib.gov.in/newsite/PrintRelease.aspx?lang=2&reg=48&relid=102056) · 2013 | Development shortened the initial built-in test and changed cockpit lighting. | Timing changed across versions. The release gives no replacement duration. |
| [SP's MAI, cold-weather trials](https://www.spsmai.com/aerospace/?id=3440&q=LCA-Tejas-achieved-yet-another-accomplishment) · 2015 | Reports three successful starts under challenging cold conditions. | The count of attempts says nothing about the time of one start. |
| [India Today, first-person Tejas flight](https://www.indiatoday.in/india/story/light-combat-aircraft-tejas-defence-ministry-fighter-jet-drdo-964011-2017-03-05) · 2017 | A rear-seat observer describes a distinct system check and felt movement. The short timed interval in the story concerns the takeoff roll. | Different cockpit. The account cannot establish a surface sequence, angle, duration or single-seat display layout. |
| [Ajai Shukla on turnaround](https://www.ajaishukla.com/2015/10/iaf-wants-aerial-refuelling-jammers.html) · 2015 | The figure covers preparation between successive flights. | Exclude turnaround times, edited airshow footage and airborne restarts from ground-start estimates. |

**Evidence that would change the decision** would identify the variant and initial power state, show one continuous clock and distinguish the first engine indication, stable idle, finished checks and movement. The [local motion log](../../../References/Motion-19/README.md) contains useful visual cues but no such timed start. Keep unknown intervals uncalibrated.

## Where the Tejas design comes from

The most direct answer comes from **Group Captain Suneeth Krishna**. In a [2013 interview about the LCA](https://timesofindia.indiatimes.com/india/key-test-for-indigenous-light-combat-aircraft-tejas-today/articleshow/27670358.cms), he linked cockpit design input to experience flying MiG, Mirage and Sukhoi aircraft. The account identifies no particular borrowed switch, display or clock. [Ajai Shukla's 2011 interviews at the National Flight Test Centre](https://www.ajaishukla.com/2011/02/men-and-their-flying-machine-day-at.html) describe how pilots relayed experience to designers. Rajkumar also describes regular interaction with the cockpit team in the [Blue Skies Podcast transcript, p. 5](https://img1.wsimg.com/blobby/go/98e75ec8-cbb4-445d-ba0a-b5d72ba04163/downloads/S1Ep42-Transcript-LCA%20Part1_%20Philip%20Rajkumar.pdf?ver=1679978124414#page=5). This supports comparing design problems across aircraft while retaining Mk1-specific evidence for the answers.

- Air Marshal Philip Rajkumar's [published excerpt from *The Tejas Story*](https://www.indiandefensenews.in/2021/01/book-excerpt-in-tejas-story-retired-air.html) describes the early choice to move information onto multifunction displays. [The book record](https://books.google.com/books/about/The_Tejas_Story.html?id=dxP7hZXZheoC) identifies the work. The [DRDO monograph listing](https://drdo.gov.in/drdo/en/documents/publications/monograph/radiance-indian-skies-tejas-saga) is a further reading lead. The [Society of Flight Test Engineers India review](https://www.sfte-india.in/radiance-in-indian-skies-the-tejas-saga/) identifies Rajkumar and B. R. Srikanth as authors and describes the first-flight recollection. I accessed the review, indexed front matter and book descriptions, without access to the full monograph.
- [Robin David's 2002 report on the National Institute of Design](https://timesofindia.indiatimes.com/city/ahmedabad/LCA-goes-designer-with-NID-help/articleshow/9797404.cms) describes planned ergonomics work across disciplines. It documents intent. It cannot identify the author of a production panel or prove a proposed design entered service.
- [Test pilot Rajeev Joshi](https://hushkit.net/2020/01/25/flying-fighting-in-hal-tejas-interview-with-test-pilot-rajeev-joshi/) recalls a comfortable seat, logical grouping and three main displays. The [CSIR HUD account](https://www.csir.res.in/en/csir-success-stories/drishti-fighter-aircraft-head-display-optical-sights-and-variants) explains why the pilot should see the outside scene through the display. The actual pilot eye position, typeface and marks remain unverified.
- The target remains a **single-seat IAF Mk1**. Keep the [H01 cockpit research](../cockpit/RESEARCH.md) as the local layout authority. A newer [Mk1A description](https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=2007465&lang=2&reg=3), naval aircraft, trainer or exhibition panel can illustrate a question. Each needs separate evidence before changing the Mk1.

### Viewpoint and lighting

- [Livefist, November 2010](https://www.livefistdefence.com/exclusive-tejas-cockpit-better-suits/) reports that a study of pilot sizes in a **trainer** led to planned revisions for LSP-5. The [Anthropos India Foundation summary of Dr Shweta Rawat’s lecture](https://events.anthroposindiafoundation.com/designing-for-the-warrior-anthropology-behind-indias-defence-technologies-dr-shweta-rawat-aif-distinguished-guest-lecture-30th-december/) also discusses Tejas in the context of body measurements. The ministry later confirmed general ergonomic improvements. None of these sources calibrates a virtual camera. Treat height as a variable in the viewer.
- [CSIR-CSIO's Air Force Mk1 HUD sheet, p. 1](https://www.csio.res.in/upload/PDF/hud-lca.pdf#page=1) shows green marks with the runway visible through them. Use that transparency and compare outside visibility with the marks on and off. The older panel in the top photograph has [known differences](../../../References/Cockpit-19/README.md). Keep it separate from the later cockpit evidence.
- [CSIR-CSIO’s LCA anti-collision light sheet](https://www.csio.res.in/upload/PDF/Anti-CollisionLightforLCA.pdf) illustrates a clear, shallow dome and describes lights above and below the aircraft. The variant, exact exterior positions and flash pattern remain unclear. A [separate report, p. 106](https://www.csio.res.in/upload/AnnualReport/AR2025-26.pdf#page=106) refers explicitly to Mk2 and AMCA. Keep this as a separate viewer sample until the Mk1 installation can be identified.
- [Aviation Wall at 05:45](https://www.youtube.com/watch?v=fZs1dI_lHNo&t=345s) and [06:21–06:23](https://www.youtube.com/watch?v=fZs1dI_lHNo&t=381s) show warm and dark rear-centre appearances as the view changes. The local frame log identifies a compilation. Use a restrained warm appearance inside the rim as a visual option. The change may depend on the viewing angle. There is no usable timing or opening schedule in these frames.

### Local visual check

| Component | Full-frame observation | Confidence and gap |
| --- | --- | --- |
| Pilot view and right bank | [A2, IAF LIMA19, 03:07.5](../../../References/Cockpit-19/README.md#a--earlier-service-cockpit) shows an offset view past the helmet. An upper window is separated from the right display. The outer pair is vertical. The view through the glass is visible. | Strong for arrangement on that installation. The helmet obscures the other side. A dark screen in a bright exposure is inconclusive about power. |
| High pair, lower centre and upper group | [E1, HAL stand, 00:15](../../../References/Cockpit-19/README.md#e--panel-selection-for-views-09-and-10) shows the arrangement together and the smaller faces above. | Supporting exhibit only. Do not extract a real flight page, warning assignment or installed eye point from the stand. |
| Forward glass and supports | [D2, CSIR installed view](https://www.csir.res.in/sites/default/files/2023-06/CSIR%20Annual%20Report%202017-18%20%20English.pdf#page=218) gives a further check on the open support structure. | The small installed image cannot resolve legends. |
| 02h baseline | [Pilot](../../evidence/mac-studio-05/02h/Pilot.jpg) and [Panel](../../evidence/mac-studio-05/02h/Panel.jpg) show the open frame and the three mirrored faces. | The upper squares and forward combiner lack live marks at this checkpoint. Prioritise these over additional exterior cameras. |

## Different answers to the same attention problem

| Aircraft and context | What the evidence supports | Decision for this preview |
| --- | --- | --- |
| US YF-16 design work | James E. Tomayko's NASA history [*Computers Take Flight*, pp. 79–80](https://www.nasa.gov/wp-content/uploads/2023/04/sp-4224.pdf#page=96) describes freeing panel sightlines and keeping frequently used functions at the hands. The illustrated research installation is an F-8. | Check for view obstruction at full grip travel. Preserve the centre grip seen in the Tejas material. |
| US F-16, early and late | [Chuck Hoag on Block 10](https://www.f35.com/en-us/news/features/2024/F16PilotInterview.html) recalls how the green HUD could monopolise attention. [Ryan Blake on Block 70](https://www.twz.com/flying-the-block-70-f-16-ultimate-viper-according-to-its-test-pilot) describes additional screen area alongside the earlier pair. | Keep the forward scene legible and give each page a stable identity. Screens changed within this family. |
| Soviet-designed MiG-29 in German use | [John Sotham in *Air & Space*](https://www.smithsonianmag.com/air-space-magazine/truth-about-mig-29-180952403/) and [F-16 and MiG-29 pilot Fred Clifton](https://www.jalopnik.com/how-to-win-in-a-dogfight-stories-from-a-pilot-who-flew-1682723379/) describe the burden of piecing together context in the earlier German aircraft. | Make the current mode and reason for a caution visible together. This account concerns a particular fleet and operating context. |
| MiG-29 in Indian service | [Air Marshal Harish Masand](https://hushkit.net/2019/08/12/flying-fighting-in-the-mig-29-interview-with-indian-air-force-fulcrum-pilot-air-marshal-harish-masand/) liked quick glances at familiar dials and valued voice cues, while wanting an improved HUD. Later [naval MiG-29K/KUB coverage](https://www.vayuaerospace.in/Issue/vayu-issue-Vayu-Issue-VI-Nov-Dec-2015.pdf#page=52) describes a glass cockpit. | A simple secondary indication can help. Sound should reinforce an indication that can be understood when muted. Pilot familiarity and variant matter. |
| Indian Su-30MKI | [Samtel's supplier account](https://www.samtelavionics.com/blogs/su-30mki-indian-made-cockpit-display) describes the Indian display programme for the Russian-designed aircraft and the challenge of readability in direct light. | Check the same page in bright and dim conditions. Treat supplier experience separately from a measured Tejas brightness setting. |
| French Mirage 2000, IAF experience | [Group Captain MJA Vinod](https://hushkit.net/2019/09/25/flying-fighting-in-the-mirage-2000-interview-with-mirage-2000-pilot/) describes perceived space relative to the MiG-21. For the later Rafale, [Dassault explains](https://www.dassault-aviation.com/en/defense/rafale/synthesise-and-facilitate/) separating immediate and broader information across views. | Preserve an open seated composition and a detail view. The Rafale is a separate design. Its display geometry does not identify a Mirage or Tejas fit. |
| Swedish Gripen C/D and E | [Former Gripen pilot Mikael Grev](https://www.saab.com/newsroom/stories/2020/november/former-gripen-pilot-interviewed-in-fighter-pilot-podcast) discusses a HUD and three lower screens. [Saab's Gripen E interface team](https://www.saab.com/newsroom/stories/2021/june/gripen-es-hmi-is-a-lot-more-than-data-presentation) emphasises relevance and user arrangement on a wide display. | Keep page selection predictable on three separate screens. Preserve the other pages when the player changes one. |

Two institutional accounts reinforce the importance of version and context. The [US Air Force report on F-16 pilot feedback](https://www.af.mil/News/Article-Display/Article/134732/pilots-give-feedback-on-f-16-upgrade/) describes colour displays in the 2005 upgrade and pilots returning to the programme team with field experience. A [Rostec description of the Su-35S](https://www.rostec.ru/en/media/news/su-35s-fighter-extremely-dangerous/) describes moving information to a neighbouring screen after loss of an LCD. Only the indexed excerpt was accessible for the latter. This is a useful question for testing page continuity. It provides no basis for automatic Tejas page changes.

The accounts offer individual opinions and design histories. They do not measure workload or superiority across nations. The strongest contrast is between the reported difficulty of gathering scattered cues and the risk that one very prominent cue absorbs attention. Training, role and generation affect that tradeoff.

## What the research suggests testing

1. **Glance and return.** A player in Pilot should see through the HUD. In Panel the player should identify which screen changed. [NASA's attention-capture review](https://ntrs.nasa.gov/citations/20040065771) and [a separate study of overlapping symbology](https://ntrs.nasa.gov/citations/20040121943) support testing both the outside scene and the marks. Simply reducing the number of marks is an incomplete test.
2. **Stay consistent on attitude.** The [two common attitude conventions](https://pmc.ncbi.nlm.nih.gov/articles/PMC4914984/) move different visual elements. [Müller and colleagues](https://pubmed.ncbi.nlm.nih.gov/32915014/) found task-dependent differences. Keep one convention across browser and Blender until an identifiable Mk1 display sequence justifies a change. Check left, right, neutral and missing data.
3. **Separate state from acknowledgement.** Keep the cause visible after the player acknowledges a warning. Distinguish a lamp test from an active warning. Test lost data, mute, simultaneous indications and a repeat after recovery. [FAA human factors guidance on alerting](https://hfcc.dot.gov/publications/docs/GeneralGuidance/zz_FAA_GeneralGuidanceDoc_Chapter_04_Section_01.pdf) is a general UI reference only.
4. **Choose lights from photographs and the supplier.** CSIR-CSIO's [navigation light sheet](https://www.csio.res.in/upload/PDF/nvg.pdf) lists red port, green starboard and white fin indications. Its [taxi and landing sheet](https://www.csio.res.in/upload/PDF/taxi.pdf) shows two nose units with distinct visual modes. Use a paired change of brightness as a visual approximation. The supplier sheets do not confirm which units were fitted to the reference airframe. The [V11 crown record](../../evidence/mk1-exterior/log/V11.md) shows offset rear details. Exact emitter placement and the Mk1 anti-collision installation remain open. Avoid assigning a beacon to a convenient red marking.
5. **Stop at the evidence boundary.** The graphics and timing are a simulator art study. No real operating instructions, validated aircraft performance or flight readiness follow from these sources. A recording of the demo tests the demo alone.

## An experiment the comparison changed

Tomayko's account raised a question we could check without changing the Tejas layout. How much of the lower screen can the artwork grip obscure? [The survey](sightlines.py) projects 1,600 evenly spaced samples per screen through each virtual camera at 81 stick positions. It counts only clipping and intersections with the five moving grip parts. It excludes other obstructions, optical effects and the pilot's own body.

| Nominal camera at 16:9 | Neutral grip | Most obscured pose |
| --- | ---: | ---: |
| [Pilot](../../evidence/mac-studio-05/04h/PilotForward.jpg) | 58 of 1,600 | 426 of 1,600 |
| [Original Panel](../../evidence/mac-studio-05/04h/sightlines-before.json) | 0 | 232 of 1,600 |
| [Reframed Panel](../../evidence/mac-studio-05/04h/PanelForward.jpg) | 0 | 0 |

[Explore all 81 positions at three heights](../../evidence/mac-studio-05/04h/sightlines.html). At full forward and centred roll, the lower, nominal and higher Pilot views lose 532, 426 and 319 points respectively. The lower Panel view loses 33 at this position and 45 in the worst case. The height differences are artificial sensitivity tests, with no mapping to pilot stature. The two stills show the nominal positions only.

The [new survey](../../evidence/mac-studio-05/04h/sightlines-after.json) and actual full-forward screenshots agree. Leave Pilot unchanged for seated context. Move only the inspection camera slightly forward and higher so the centre gear indications remain visible in Panel. A deliberately lowered test camera still loses 45 sample points. These counts describe a particular model and camera. They cannot establish the visibility of an actual Mk1 cockpit.

## What changed in the prototype

[Review at your pace](../../evidence/mac-studio-05/04h/review.jpg) removes the invented start deadline. The 3 s shortcut is a test fixture. The [link check](../../evidence/mac-studio-05/04h/check-complete.jpg) requests a fresh acknowledgement from the copied Blender scene. It gives the player a separately observable outcome, without representing a real aircraft built-in test. A running indication can coexist with an unchecked or missing link. The browser keeps the synthetic ramp readings separate from airborne data. In the earlier version the same frame could show a starter at work and an airspeed of 120 knots.

Next, compare the main, secondary and head-up displays during the same left, right and missing-data cases. Preserve the central grip, provide both seated and detail views, and test at more than one brightness. Treat account-to-account disagreements as prompts for tests. Keep a feature provisional until evidence identifies the relevant installation.

## What can the pilot see through the HUD?

The [supplier illustration](https://www.csio.res.in/upload/PDF/hud-lca.pdf#page=1) and the interviews motivate two checks. Can a player still see the runway markings? Can they distinguish a reading of zero from a failed signal? These captures use the same virtual camera. Select an image on GitHub to inspect it at full size.

| Outside view | With the simulated display |
| --- | --- |
| ![Runway, HUD switched off](../../evidence/mac-studio-05/08h/Outside.jpg) | ![Same runway with green indications](../../evidence/mac-studio-05/08h/ClearHUD.jpg) |
| **Valid zeros** | **Missing data** |
| ![Numeric zeros on HUD](../../evidence/mac-studio-05/08h/ZeroHUD.jpg) | ![Amber dashes on HUD](../../evidence/mac-studio-05/08h/LossHUD.jpg) |

In the [measured crop](../../evidence/mac-studio-05/08h/pixels.json), 88.3% of the pixels stayed within four levels of the HUD-off view on each 8-bit colour channel. That is enough to show how much changed on this particular screen. It says nothing about the optical properties of the equipment or how quickly a person can read it. A useful next study would ask people unfamiliar with the controls to distinguish the two bottom states in the seated view.

The [interactive comparison](../../evidence/mac-studio-05/08h/compare.html) runs from a local checkout. The images and tables above work directly on GitHub.
