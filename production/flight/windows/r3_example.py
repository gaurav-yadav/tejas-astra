"""In-memory test signals for the log viewer. These are arbitrary, never flight targets."""
import math


PREFIX = "2026-12-30 00:00:00.000 INFO    "
BANNER = PREFIX + "APP (Main): DCS/2.9.28.26385 (test)"
OBSERVER = PREFIX + "Scripting (Main): TEJAS_V80_OBS case="
PANEL = PREFIX + "TEJAS_V80_COCKPIT (Main): "
START = OBSERVER + "runway start"


def row(t, flight=False, **values):
    args = dict(unit="TejasV80", occupied="true", life=16, air=str(flight).lower(),
                alt_m=20, agl_m=4, ground_mps=0, climb_mps=0, nose_y=0, right_y=0,
                a0=1, a3=1, a5=1, a11=0, a12=0, a15=0, a16=0, a17=0)
    args.update(values)
    return OBSERVER + f"runway t={t:.4f} " + " ".join(f"{k}={v}" for k, v in args.items())


def cockpit():
    return [
        *(PANEL + f"left tick={n} ias_ms=100 alt_m=30 rpm=65 fuel=2398 gear=2"
          for n in (1, 250, 500, 750)),
        *(PANEL + f"right tick={n} vertical_ms=5 mag_rad=-0.1 pitch_rad=0 bank_rad=0 radar_m=10"
          for n in (1, 100, 300)),
    ]


def runway_trace(fault=None):
    """Synthetic logger cadence for the two contact examples in LOG_CHECK.md."""
    lines = ["SYNTHETIC LOG - NO DCS EXECUTION.", BANNER.replace("2.9.28.26385", "0.0.0"), START]
    times = [.05 + i / 5 for i in range(101)] + [.05 + i for i in range(21, 301)]
    for t in times:
        gear = min(1, max(0, (14 - t) / 4, (t - 16) / 4))
        if (fault == "up_at_contact" and t >= 10) or (fault == "up_in_roll" and 26 <= t < 45):
            gear = 0
        moving = 4 <= t < 42
        if fault == "taxi" and 22 <= t < 28:
            moving = False
        # Simple signals distinguish the channels and expose a flat surface.
        u = max(0, min(1, (t - 8) / 14))
        wave = math.sin(math.pi * u)
        speed = min(10, (t - 4) * 2.5, (42 - t) / 2) if moving else 0
        right = round(.45 * math.sin(4 * math.pi * u), 4)
        left = 0 if fault == "up_at_contact" else right
        lines.append(row(t, 8 <= t < 22, ground_mps=round(speed, 4),
                         alt_m=round(20 + 15 * wave**2, 4), agl_m=round(4 + 15 * wave**2, 4),
                         climb_mps=round(3 * math.sin(2 * math.pi * u), 4),
                         a11=right, a15=right, a12=left, a16=left, a17=round(.2 * wave, 4),
                         life=13 if fault == "up_at_contact" and t > 24 else 16,
                         a0=round(gear, 4), a3=round(gear, 4), a5=round(gear, 4)))
    return "\n".join([*lines, *cockpit()])
