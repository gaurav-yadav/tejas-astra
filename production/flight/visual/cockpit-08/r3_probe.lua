-- Run from the project root. CSV contains visual arguments, not mesh transforms.
local module = "production/flight/windows/phase7/Mods/aircraft/TejasV80/"
local scripts = module .. "Cockpit/Scripts/"
LockOn_Options = {script_path = scripts}
local gauges, params, external = {}, {}, {}
local pitch, roll, throttle, pedal

function CreateGauge(kind)
    assert(kind == "parameter")
    local gauge = {}
    gauges[#gauges + 1] = gauge
    return gauge
end

function get_base_data()
    -- Crossed getter names observed on the Windows R3 profile.
    return {
        getStickRollPosition = function() return pitch end,
        getStickPitchPosition = function() return roll end,
        getThrottleLeftPosition = function() return throttle end,
        getRudderPosition = function() return pedal end,
    }
end

function get_param_handle(key)
    return {set = function(_, value) params[key] = value end}
end

function set_aircraft_draw_argument_value(id, value) external[id] = value end
function get_aircraft_draw_argument_value() return 0 end
function make_default_activity(seconds) assert(seconds == 0.02) end

dofile(module .. "Views.lua")
local eye = ViewSettings.Cockpit[1].CockpitLocalPoint
assert(eye[1] == 2.875 and eye[2] == 1.690 and eye[3] == 0)
local snap = SnapViews[1][13]
assert(snap.viewAngle == 93 and snap.vAngle == -15 and snap.hAngle == 0)

dofile(scripts .. "device_init.lua")
assert(MainPanel[2] == scripts .. "mainpanel_init.lua")
assert(creators[1][2] == scripts .. "flight_data.lua")
dofile(MainPanel[2])
-- Only the lever has a power channel. Fixed bank attachment and cockpit
-- pedal motion require separate artwork evidence.
assert(#gauges == 3)
local by_arg = {}
for _, gauge in ipairs(gauges) do
    by_arg[gauge.arg_number] = gauge
end
local function channel(id, name, low)
    local gauge = assert(by_arg[id], id)
    assert(gauge.parameter_name == name, id)
    for _, range in ipairs({gauge.input, gauge.output}) do
        assert(#range == 2 and range[1] == low and range[2] == 1, id)
    end
    return name
end
local p = channel(601, "TJ_STICK_PITCH", -1)
local r = channel(602, "TJ_STICK_ROLL", -1)
local t = channel(603, "TJ_THROTTLE", 0)
dofile(creators[1][2])
post_initialize()

local rows = {"case,pitch,roll,throttle,rudder"}
local function sample(name, rawPitch, rawRoll, power, pedals, expectedP, expectedR,
                      expectedT, rudder, right, left)
    pitch, roll, throttle, pedal = rawPitch, rawRoll, power, pedals
    params, external = {}, {}
    update()
    assert(params[p] == expectedP and params[r] == expectedR, name .. " stick")
    assert(params[t] == expectedT, name .. " lever")
    assert(external[17] == rudder, name .. " rudder")
    assert(external[11] == right and external[15] == right, name .. " right")
    assert(external[12] == left and external[16] == left, name .. " left")
    rows[#rows + 1] = string.format("%s,%.6f,%.6f,%.6f,%.6f",
        name, params[p], params[r], params[t], external[17])
end

sample("neutral", 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)
sample("minimum", -100, -100, 0, -85, -1, -1, 0, -1, -1, 0)
sample("release", 0, 0, 0.4, 0, 0, 0, 0.4, 0, 0, 0)
sample("pitch_partial", 25, 0, 0.4, 0, 0.25, 0, 0.4, 0, 0.25, 0.25)
sample("roll_partial", 0, -50, 0.4, 0, 0, -0.5, 0.4, 0, -0.5, 0.5)
sample("mixed", 25, 50, 0.725, -42.5, 0.25, 0.5, 0.725, -0.5, 0.75, -0.25)
sample("mixed_limit", -100, 100, 0.725, 42.5, -1, 1, 0.725, 0.5, 0, -1)
sample("maximum", 100, 100, 1, 85, 1, 1, 1, 1, 1, 0)
sample("return-to-centre", 0, 0, 1, 0, 0, 0, 1, 0, 0, 0)
for i = 0, 20 do
    local percent = math.min(i, 20 - i) * 10
    local label = i <= 10 and "throttle_" or "reverse_"
    sample(label .. percent, 0, 0, percent / 100, 0, 0, 0, percent / 100, 0, 0, 0)
end
sample("pedal_only", 0, 0, 0, 85, 0, 0, 0, 1, 0, 0)
sample("before_loss", -50, 25, 0.75, -85, -0.5, 0.25, 0.75, -1, -0.25, -0.75)
sample("sensor_loss", nil, nil, nil, nil, 0, 0, 0, 0, 0, 0)
print(table.concat(rows, "\n"))
