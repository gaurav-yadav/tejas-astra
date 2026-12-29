-- Run from the repository root with Lua 5.1 or DCS bin/luae.exe.
-- Test the installed layout without dispatching commands or opening DCS.
LockOn_Options = {script_path="production/flight/windows/phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/"}
local pitch, roll, throttle, pedal
local params, surfaces = {}, {}
function get_base_data()
    return {
        getStickRollPosition = function() return pitch end,
        getStickPitchPosition = function() return roll end,
        getThrottleLeftPosition = function() return throttle end,
        getRudderPosition = function() return pedal end,
    }
end
function get_param_handle(key)
    return {set=function(_, value) params[key] = value end}
end
function set_aircraft_draw_argument_value(id, value) surfaces[id] = value end
function get_aircraft_draw_argument_value() return 0 end
function make_default_activity(seconds) assert(seconds == 0.02) end

dofile(LockOn_Options.script_path .. "flight_data.lua")
post_initialize()
local function check(p, r, right, left)
    pitch, roll, throttle, pedal = p, r, 0.725, -42.5
    update()
    assert(params.TJ_STICK_PITCH == p / 100 and params.TJ_STICK_ROLL == r / 100)
    assert(params.TJ_THROTTLE == throttle and surfaces[17] == -0.5)
    for _, id in ipairs({11, 15}) do assert(surfaces[id] == right, id) end
    for _, id in ipairs({12, 16}) do assert(surfaces[id] == left, id) end
end
check(25, 0, 0.25, 0.25)
check(-50, 0, -0.5, -0.5)
check(0, 25, 0.25, -0.25)
check(0, -50, -0.5, 0.5)
check(25, 50, 0.75, -0.25)
check(75, 75, 1, 0)
check(-100, 100, 0, -1)
check(0, 0, 0, 0)
pitch, roll, throttle, pedal = nil, nil, nil, nil
update()
for _, id in ipairs({11, 12, 15, 16, 17}) do assert(surfaces[id] == 0) end
assert(params.TJ_THROTTLE == 0)
print("PASS: cockpit, inner and outer elevons, mixed travel, rudder and sensor loss")
