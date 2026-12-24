"""FrontSupport relief after nose_leg. AW f01134 profile, f01502 front quarter.
The right return and depth behind the lamps are provisional.
"""
from math import cos, sin, tau

import bpy
from nose_leg import Relief, finish, slab


def crown():
    part = Relief()
    # A dark bridge carried on the post. Leave the moving lamps free.
    # Rounded section with a thin bright leading edge.
    slab(part, (2.63,0,1.039), (2.748,0,1.038), .036,.011,1,.004,end=.7)
    slab(part, (2.754,-.156,1.036), (2.754,.156,1.036),.014,.0065,0,.002)
    slab(part, (2.764,-.146,1.039), (2.764,.146,1.039),.0045,.0035,1,.0014)
    for sg in (1,-1):
        slab(part,(2.610,.036*sg,1.034),(2.751,.130*sg,1.035),.008,.008,0,.0019)
        part.sweep([(2.73,.145*sg,1.034),(2.762,.145*sg,1.034),
                    (2.771,.145*sg,1.034),(2.773,.145*sg,1.034)],
                   [.008,.008,.007,.005],[1,0,2],6)
        part.sweep([(2.622,.023*sg,1.071),(2.656,.054*sg,1.063),
                    (2.698,.109*sg,1.068),(2.724,.136*sg,1.062),
                    (2.746,.142*sg,1.052),(2.75,.143*sg,1.036)],
                   [.010,.008,.006,.006,.006,.009],[1,0,0,0,1],9)
    part.sweep([
        (2.616, .028, 1.067), (2.680, .080, 1.061),
        (2.717, .100, 1.058), (2.739, .092, 1.064),
        (2.744, .063, 1.071), (2.744, .012, 1.074),
        (2.737, -.058, 1.067), (2.724, -.087, 1.058),
        (2.695, -.078, 1.055), (2.616, -.028, 1.070)],
        [.009, .007, .006, .006, .005, .005, .005, .005, .007, .008],
        [0, 0, 1, 0, 0, 0, 0, 1, 0], 9)
    part.sweep([(2.754, .091, 1.039), (2.760, .093, 1.073),
                (2.755, .090, 1.107), (2.744, .087, 1.117),
                (2.718, .074, 1.118), (2.695, .072, 1.098),
                (2.678, .073, 1.061)],
               [.009, .006, .005, .004, .004, .005,.008], [0, 0, 1, 0, 0,0], 8)
    return part


def highlights():
    part = Relief()
    # A brighter diagonal and a dark return to the left cheek.
    part.sweep([(2.558, .069, 1.170), (2.565, .095, 1.153),
                (2.588, .105, 1.140),(2.611, .119, 1.128),
                (2.640, .124, 1.116),(2.684, .121, 1.091),
                (2.728, .115, 1.083), (2.742, .108, 1.069),
                (2.750, .098, 1.039)],
               [.009, .006, .004, .004, .004, .0045,.004,.005,.007],
               [1, 0, 2, 2, 3, 2, 1, 0], 8)
    part.sweep([(2.744, .098, 1.040), (2.683, .112, 1.048),
                (2.655, .108, 1.039), (2.634, .105, 1.032),
                (2.596, .097, 1.035), (2.566, .084, 1.056),
                (2.556, .078, 1.051)],
               [.008, .005, .005, .005, .005, .005, .008],
               [1, 0, 0, 3, 0, 1], 8)
    part.sweep([(2.594, -.065, 1.161), (2.588, -.091, 1.114),
                (2.613, -.097, 1.101), (2.654, -.111, 1.083),
                (2.692, -.112, 1.068),(2.721, -.096, 1.058)],
               [.008, .005, .004, .004, .004,.006], [1, 0, 2, 0,0], 8)
    part.sweep([(2.559,.076,1.168),(2.536,.101,1.146),
                (2.526,.103,1.134),(2.521,.102,1.089),
                (2.533,.085,1.060)],[.005,.006,.005,.004,.005],[1,0,2,0],8)
    return part


def seats():
    part = Relief()
    # Overlap the stepped edge of nose_leg.Cheeks, leaving its cap visible.
    for sign in (1, -1):
        path = [(2.536 + .034*cos(tau*i/18), sign*.089,
                 1.033 + .034*sin(tau*i/18)) for i in range(18)]
        part.sweep(path, [.0045]*18, 0, 6, closed=True)
    part.boss(2.572, 1.051, 1, [(.066, .012), (.091, .012),
                                (.096, .009)], [0, 1], 8)
    part.boss(2.572, 1.051, 1, [(.095, .006), (.099, .006)], 2, 6)
    return part


def apply():
    scene = bpy.context.scene
    leg = scene.objects["SM_TJ_FrontLeg"]
    parent = scene.objects["CTRL_TJ_FrontSupport"]
    root = scene.objects["TJ • Root"]
    assert scene.frame_current == 1 and leg.parent == parent
    assert scene.objects["SM_TJ_V3_NoseLeg_Cheeks"].parent == parent
    groups = {"Crown": crown(), "Lines": highlights(), "Seats": seats()}
    prefix = "SM_TJ_V3_Yoke_"
    if any(prefix + key in bpy.data.objects for key in groups):
        raise ValueError("Yoke relief already present")
    materials = [
        finish("Yoke_Black", (.032, .036, .039), .28, .44),
        finish("Yoke_Pewter", (.18, .19, .18), .56, .36),
        finish("Yoke_Silver", (.62, .60, .55), .73, .28),
        finish("Yoke_Ochre", (.71, .43, .12), .54, .34),
    ]
    counts = {prefix + key: part.attach(prefix + key, parent, root,
                                        leg.users_collection[0], materials)
              for key, part in groups.items()}
    return dict(id="nosegear", added=list(counts), triangles=sum(counts.values()))
