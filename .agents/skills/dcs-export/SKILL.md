---
name: dcs-export
description: Review Tejas exterior EDM conversion, LOD, viewer and in-simulator art readiness for P6. Route R3 package checks and saved flight logs to dcs-evidence.
---

# DCS Export

Read [the production specification, sections 6 and 7](../../../Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md#6--lod-and-performance-trials) and [Windows conversion checks](../../../production/flight/visual/cockpit-31/WINDOWS.md#compare-after-conversion). Identify the exact source, conversion copy, export host, tool version and loaded build. Keep the working R3 control separate. A recorded Mac binding limitation applies to the tested host. An audit grants no transfer, install, settings change or export.

Check LOD ownership, helper isolation, transforms, visibility, texture paths, excluded references, animation parity and measured performance. Separate proposed budgets from observations. Report authoring, export, viewer, simulator, reload and LOD evidence individually. Cite the build and missing proof for each. Apply [P6 requirements](../../../production/QUALITY_GATES.md) only to the actual target. Use [dcs-evidence](../dcs-evidence/SKILL.md) for offline logs and player package comparisons.
