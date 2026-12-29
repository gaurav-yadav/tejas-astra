"""C08 visual estimates fitted to display edges in the five Windows R3 captures. Pixel coordinates start at the top left
of the original 3440 x 1440 frames. Poses are fixed virtual camera fits.
"""

import math

import numpy as np


PILOT = {
    # Eye xyz, yaw left, depression, optical roll, horizontal field of view in degrees.
    'lap': ((2.875,0.,2.656), 0.,41.01,0.,106.19),
    'pilot': ((2.875,0.,2.656), 0.,15.42,0.,126.22),
    'left': ((2.875,0.,2.656), 32.98,33.22,-.73,127.60),
    'right': ((2.875,0.,2.656), -32.01,33.42,.01,125.99),
    'instruments': ((2.875,0.,2.656), 0.,27.26,0.,52.83),
}

FACE_PIXELS = {
    'left': [
        (1887, 567), (2037, 595), (1850, 735), (1990, 766),
        (2074, 749), (2264, 791),
        (2400, 699), (2688, 747), (2315, 866), (2557, 939),
    ],
    'right': [
        (751, 752), (1045, 684), (866, 943), (1125, 873),
        (1179, 800), (1385, 755),
        (1391, 594), (1565, 562), (1433, 758), (1603, 720),
    ],
    'lap': [
        (1240, 337.5), (1505, 337.5), (1270, 582.5), (1520, 582.5),
        (1600, 517.5), (1840, 517.5),
        (1935, 337.5), (2200, 337.5), (1920, 582.5), (2170, 582.5),
    ],
    'pilot': [
        (1397.5, 862.5), (1585, 862.5), (1402.5, 1027.5), (1582.5, 1027.5),
        (1630, 980), (1810, 980),
        (1855, 862.5), (2042.5, 862.5), (1857.5, 1027.5), (2037.5, 1027.5),
    ],
    'instruments': [
        (470, 550), (1165, 550), (532.5, 1187.5), (1182.5, 1187.5),
        (1397.5, 1022.5), (2042.5, 1022.5),
        (2275, 550), (2970, 550), (2257.5, 1187.5), (2907.5, 1187.5),
    ],
}


def check(quad_points):
    """Project ten aircraft-root XYZ corners in metres, in the order used for FACE_PIXELS.

    Left then centre then right display, top left and top right followed
    by bottom left and bottom right. Omit the centre display's bottom pair.
    Raise ValueError for invalid points or errors above 14 RMS or 24 peak px.
    """
    points = np.asarray(quad_points, dtype=float)
    if points.shape != (10, 3) or not np.isfinite(points).all():
        raise ValueError("Expected ten finite XYZ corners")

    results = {}
    for view, (eye, yaw, dip, roll, fov) in PILOT.items():
        yaw, dip, roll, fov = map(math.radians, (yaw, dip, roll, fov))
        forward = np.array([math.cos(yaw) * math.cos(dip),
                            math.sin(yaw) * math.cos(dip), -math.sin(dip)])
        right = np.array([math.sin(yaw), -math.cos(yaw), 0.0])
        up = np.cross(right, forward)
        horizontal = right * math.cos(roll) + up * math.sin(roll)
        down = right * math.sin(roll) - up * math.cos(roll)

        relative = points - eye
        depth = relative @ forward
        if np.any(depth <= 0):
            raise ValueError(f"{view}: corner at or behind camera")
        focal_px = 1720 / math.tan(fov / 2)
        pixels = (relative @ np.stack((horizontal, down)).T) / depth[:, None]
        errors = np.linalg.norm(pixels * focal_px + (1720, 720) - FACE_PIXELS[view], axis=1)
        rms = math.sqrt(np.mean(errors ** 2))
        peak = float(errors.max())
        if not (rms <= 14 and peak <= 24):
            raise ValueError(f"{view}: RMS {rms:.2f} px, max {peak:.2f} px")
        results[view] = {"rms_px": rms, "max_px": peak}
    return results
