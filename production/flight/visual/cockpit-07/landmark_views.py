"""Matched V80 visual landmarks for the future viewer check. Use a fresh capture tag."""
from pathlib import Path
import sys

# The aircraft settles by 0.236 scene units from the frame 241 art pose to frame 1.
# Compensate the root-relative focus so the two cameras stay fixed in world space.
# Each row is (frame, focus on root, camera direction, width at focus, show tanks).
VIEWS = {
    "park": (1, (.15, 0, 2.160), (1, 0, .015), 9.25, False),
    "unloaded": (241, (.15, 0, 1.924), (1, 0, .015), 9.25, False),
    "tyres": (1, (0, 0, .800), (1, -.024, -.024), 5.06, False),
    "extended": (241, (0, 0, .564), (1, -.024, -.024), 5.06, False),
    "returned": (673, (0, 0, .800), (1, -.024, -.024), 5.06, False),
    # These two names hide the presentation floor in the existing capture script.
    "doors": (241, (.16, 0, 2.2), (.009, -.175, -1), 17.55, False),
    "clean": (337, (.16, 0, 2.2), (.009, -.175, -1), 17.55, False),
}
for side, sign in (("port", 1), ("starboard", -1)):
    for pose, frame in (("Shut", 673), ("Raised", 601)):
        VIEWS[side + pose] = (frame, (-4.53, sign * .42, 2.43), (-.68, sign * .67, .84), 3.95, False)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import whole_views

    whole_views.SHOTS = VIEWS
    whole_views.main()
