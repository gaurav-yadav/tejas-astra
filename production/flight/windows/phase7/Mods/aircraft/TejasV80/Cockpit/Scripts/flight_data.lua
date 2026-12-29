-- Passive flight display and visual surface mapping. No flight commands are sent.
local path = LockOn_Options.script_path
local display = dofile(path .. "display_config.lua")
local gear = dofile(path .. "gear_indication.lua")
local util = dofile(path .. "sensor.lua")
local sensors = get_base_data()
local test_status = get_param_handle(display.test_parameter)
local legs = {}
for _, index in ipairs({0,3,5}) do
    legs[index] = get_param_handle("TEJAS_LEG_" .. index)
end
local gear_status = get_param_handle(gear.parameter)
local ias = util.channel("TEJAS_IAS_KT")
local alt = util.channel("TEJAS_BARO_FT")
local rpm = util.channel("TEJAS_ENGINE_RPM_PCT")
local fuel = util.channel("TEJAS_FUEL_KG")
local test_active, tick = false, 0
make_default_activity(0.02)

function post_initialize()
    test_active, tick = false, 0
    test_status:set(0)
    gear_status:set(gear.unknown)
    for _, ch in ipairs({ias, alt, rpm, fuel}) do ch:set(nil) end
end

function SetCommand(command, value)
    if command == display.test_command and value > 0 then
        test_active = not test_active
        test_status:set(test_active and 1 or 0)
    end
end

local function visual(key, scale)
    local v = util.read(sensors, key, -120, 120)
    if v then return math.max(-1, math.min(1, v / scale)) end
end

local stickPitch=get_param_handle("TJ_STICK_PITCH")
local stickRoll=get_param_handle("TJ_STICK_ROLL")
local powerLever=get_param_handle("TJ_THROTTLE")
local function animate()
    if type(set_aircraft_draw_argument_value) ~= "function" then return end
    -- The provisional SFM exposes crossed getter names in the prior local test.
    local pitch = visual("getStickRollPosition", 100)
    local roll = visual("getStickPitchPosition", 100)
    stickPitch:set(pitch or 0)
    stickRoll:set(roll or 0)
    powerLever:set(util.read(sensors,"getThrottleLeftPosition",0,1) or 0)
    local right, left = 0, 0
    if pitch and roll then
        local span = math.max(1, math.abs(pitch) + math.abs(roll))
        right, left = (pitch + roll) / span, (pitch - roll) / span
    end
    pcall(set_aircraft_draw_argument_value, 11, right)
    pcall(set_aircraft_draw_argument_value, 12, left)
    pcall(set_aircraft_draw_argument_value, 15, right)
    pcall(set_aircraft_draw_argument_value, 16, left)
    pcall(set_aircraft_draw_argument_value, 17, visual("getRudderPosition", 85) or 0)
end

function update()
    tick = tick + 1
    local speed = util.read(sensors, "getIndicatedAirSpeed", 0, 2000)
    local height = util.read(sensors, "getBarometricAltitude", -2000, 50000)
    local power = util.read(sensors, "getEngineLeftRPM", 0, 120)
    local mass = util.read(sensors, "getTotalFuelWeight", 0, 99999)
    local state = gear.read(get_aircraft_draw_argument_value)
    ias:set(speed and speed * 1.943844492)
    alt:set(height and height * 3.280839895)
    rpm:set(power)
    fuel:set(mass)
    gear_status:set(state)
    for index, handle in pairs(legs) do
        handle:set(gear.read(function() return get_aircraft_draw_argument_value(index) end))
    end
    animate()
    if tick <= 750 and (tick == 1 or tick % 250 == 0) then
        util.sample("left", tick, "ias_ms=" .. tostring(speed) .. " alt_m=" .. tostring(height)
            .. " rpm=" .. tostring(power) .. " fuel=" .. tostring(mass) .. " gear=" .. tostring(state))
    end
end
need_to_be_closed = false
