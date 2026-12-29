-- Flight-data readouts only. No scripted DCS inputs.
local util = dofile(LockOn_Options.script_path .. "sensor.lua")
local sensors = get_base_data()
local radar = util.channel("TEJAS_RADAR_HEIGHT_FT")
local vsi = util.channel("TEJAS_VERTICAL_SPEED_FPM")
local heading = util.channel("TEJAS_MAGNETIC_HEADING_DEG")
local pitch = util.channel("TEJAS_PITCH_DEG")
local bank = util.channel("TEJAS_BANK_DEG")
local trend = get_param_handle("TEJAS_CLIMB_MARK")
local tick = 0
make_default_activity(0.10)

function post_initialize()
    tick = 0
    for _, ch in ipairs({radar, vsi, heading, pitch, bank}) do ch:set(nil) end
    trend:set(-10)
end

-- Suppress the negative zero sign at whole-degree display resolution.
local function display_angle(rad)
    if rad == nil then return nil end
    local deg = math.deg(rad)
    if math.abs(deg) < 0.5 then return 0 end
    return deg
end

function update()
    tick = tick + 1
    local height = util.read(sensors, "getRadarAltitude", 0, 50000)
    local dy = util.read(sensors, "getSelfVelocity", -1000, 1000, 2)
    local hdg = util.read(sensors, "getMagneticHeading", -1000, 1000)
    local p = util.read(sensors, "getPitch", -math.pi, math.pi)
    local b = util.read(sensors, "getRoll", -math.pi, math.pi)
    local rate = dy and dy * 196.8503937
    if rate and math.abs(rate) <= 0.5 then rate = 0 end
    vsi:set(rate)
    -- The caret sits on the nearest 500 ft/min mark, with endpoints at +/-2000.
    local marker = -10
    if rate then
        local steps = math.min(4, math.floor(math.abs(rate) / 500 + 0.5))
        marker = rate < 0 and -steps or steps
    end
    trend:set(marker)
    radar:set(height and height * 3.280839895)
    heading:set(hdg and math.floor(math.deg(hdg) + 0.5 + 1e-12) % 360)
    pitch:set(display_angle(p))
    bank:set(display_angle(b))
    if tick == 1 or tick == 100 or tick == 300 then
        util.sample("right", tick, "vertical_ms=" .. tostring(dy) .. " mag_rad=" .. tostring(hdg)
            .. " pitch_rad=" .. tostring(p) .. " bank_rad=" .. tostring(b) .. " radar_m=" .. tostring(height))
    end
end
need_to_be_closed = false
