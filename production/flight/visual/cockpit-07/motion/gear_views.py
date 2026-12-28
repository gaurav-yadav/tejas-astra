"""Two authored main gear poses at equal offsets from the stowed hold."""
from pathlib import Path
import sys

# Reuse the whole-aircraft camera and the two slots which hide the floor.
# Both views are in transit. The frame number identifies the direction.
VIEWS = {
    name: (frame, (-1.66, 0, 1.51), (.86, 0, -.63), 3.62, False)
    for name, frame in (("doors", 293), ("clean", 513))
}

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import whole_views

    whole_views.SHOTS = VIEWS
    whole_views.main()
