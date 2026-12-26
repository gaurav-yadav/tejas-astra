-- Local instrument artwork exercise. None of these IDs belong to the module.
-- The numbers below are independent display sweeps, never aircraft dynamics.
local M = {}
M.controls = {
    {9001, "panelPower", "Display power", "", "toggle"},
    {9002, "night", "Night lighting", "", "toggle"},
    {9003, "hudPower", "HUD power", "", "toggle"},
    {9004, "lampTest", "Lamp test", "", "hold"},
    {9051, "brightness", "Display brightness"},
    {9052, "flood", "Panel light"},
    {9053, "hudLevel", "HUD brightness"}
}

function M.new()
    local byId, held, settings = {}, {}, {
        panelPower = 1, night = 0, hudPower = 1, lampTest = 0,
        brightness = 0.9, flood = 0.8, hudLevel = 0.85
    }
    for _, row in ipairs(M.controls) do byId[row[1]] = row end
    local panel = {}

    function panel.control(id) return byId[id] end

    function panel.command(id, value)
        local row = byId[id]
        local key, kind = row[2], row[5]
        if kind == "toggle" then
            if value == 1 and not held[id] then settings[key] = 1 - settings[key] end
            held[id] = value == 1 or nil
        elseif kind == "hold" then
            settings[key] = value
        else
            settings[key] = (value + 1) / 2
        end
    end

    function panel.release()
        held = {}
        settings.lampTest = 0
    end

    function panel.read(input)
        local sample = {
            iasKt = 120 + input.throttle * 200,
            verticalSpeedFpm = 1800 * input.pitch,
            pitchDeg = 15 * input.pitch + 3 * input.trim,
            bankDeg = 45 * input.roll,
            altFt = 3200 + 800 * input.pitch,
            headingDeg = (348 + 60 * input.yaw) % 360,
            rpmPct = 55 + input.throttle * 45,
            fuelKg = 1636
        }
        for key, value in pairs(settings) do sample[key] = value end
        return sample
    end

    return panel
end
return M
