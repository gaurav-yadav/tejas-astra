# P5-r01 · Intermediate finish

17 December 2026 · **HOLD for packaging**. No independent acceptance was requested for this iteration. Use [P5-r02](../P5-r02/review.md) for the actual handoff.

The first painted file was created directly from P4-r10. The local reopen check (`reopen.json` on the research Mac) identified three inherited weak source records for the body and cheeks. These local meshes did not depend on the prior file for their geometry. The partial render run stopped here, then [package.py](../../assembly/package.py) branched this file and stripped those records while verifying geometry, normals, assignments and UVs. The replacement was rendered and checked again separately.
