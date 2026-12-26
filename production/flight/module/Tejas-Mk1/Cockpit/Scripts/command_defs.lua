-- Private device commands for the study. These are not EDM argument assignments.
-- The keyboard and joystick profiles are generated from this list.
return {
    device = 1,
    buttons = {
        {3001, "gear", "Landing gear", "G", "toggle"},
        {3002, "canopy", "Canopy", "C", "toggle"},
        {3003, "airbrake", "Air brakes", "B", "toggle"},
        {3004, "light", "Landing lights", "L", "toggle"},
        {3005, "brake", "Wheel brakes", "W", "hold"},
        {3006, "pitchUp", "Pitch up", "Down", "hold"},
        {3007, "pitchDown", "Pitch down", "Up", "hold"},
        {3008, "rollLeft", "Roll left", "Left", "hold"},
        {3009, "rollRight", "Roll right", "Right", "hold"},
        {3010, "yawLeft", "Rudder left", "Z", "hold"},
        {3011, "yawRight", "Rudder right", "X", "hold"},
        {3012, "throttleUp", "Throttle increase", "PageUp", "hold"},
        {3013, "throttleDown", "Throttle decrease", "PageDown", "hold"},
        {3014, "trimUp", "Pitch trim up", "K", "hold"},
        {3015, "trimDown", "Pitch trim down", "J", "hold"},
        {3016, "trimReset", "Centre pitch trim", "H", "press"},
        {3017, "steerLeft", "Steer left", "A", "hold"},
        {3018, "steerRight", "Steer right", "D", "hold"}
    },
    -- Axis values use the study's -1..1 input convention. Hardware assignments stay blank.
    axes = {
        {3051, "pitch", "Pitch"},
        {3052, "roll", "Roll"},
        {3053, "yaw", "Rudder"},
        {3054, "throttle", "Throttle"},
        {3055, "steer", "Steering"},
        {3056, "wheelBrake", "Wheel brakes"}
    }
}
