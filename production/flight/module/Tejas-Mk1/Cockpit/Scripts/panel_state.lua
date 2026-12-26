-- Shared synthetic panel. Values are independent artwork sweeps, never flight dynamics.
local M = {}
function M.new(rows)
    local byId, held, settings = {}, {}, {
        panelPower = 1, night = 0, hudPower = 1, lampTest = 0,
        brightness = 0.9, flood = 0.8, hudLevel = 0.85,
        leftPage = 1, centrePage = 2, rightPage = 3, point = 1,
        stage = 2, stageTick = 0
    }
    for _, row in ipairs(rows) do
        assert(not byId[row[1]], "duplicate panel ID")
        byId[row[1]] = row
    end
    local panel = {}

    -- Fictional display transitions at the 24 Hz review clock. The four stages
    -- are dark, display check, ready and closing. No real systems are modeled.
    local function stage(next_stage)
        settings.stage, settings.stageTick = next_stage, 0
        settings.panelPower = next_stage == 0 and 0 or 1
        settings.hudPower = next_stage == 2 and 1 or 0
        settings.lampTest = 0
        if next_stage == 0 or next_stage == 1 then
            settings.leftPage, settings.centrePage, settings.rightPage, settings.point = 1, 2, 3, 1
        end
    end

    function panel.tick()
        local current = settings.stage
        if current ~= 1 and current ~= 3 then return end
        settings.stageTick = settings.stageTick + 1
        if current == 1 and settings.stageTick >= 72 then stage(2) end
        if current == 3 and settings.stageTick >= 48 then stage(0) end
    end

    local function select_page(field, value)
        if settings.panelPower == 0 or settings.stage ~= 2 then return end
        if field == "point" or field == "advance" then
            if settings.leftPage ~= 5 and settings.centrePage ~= 5 and settings.rightPage ~= 5 then
                settings.centrePage = 5
            end
            settings.point = field == "point" and value or (settings.point - 1 + value) % 5 + 1
        else
            settings[field] = value
        end
    end

    function panel.command(id, value)
        local row = byId[id]
        if not row or type(value) ~= "number" or not (value >= -1 and value <= 1) then return false end
        local key, kind = row[2], row[5]
        if kind and value ~= 0 and value ~= 1 then return false end
        if kind == "press" then
            if value == 1 and not held[id] then
                if key == "cold" then stage(0) end
                if key == "start" then stage(1) end
                if key == "shutdown" then stage(settings.panelPower == 1 and 3 or 0) end
            end
            held[id] = value == 1 or nil
        elseif kind == "select" then
            if value == 1 and not held[id] then select_page(row[6], row[7]) end
            held[id] = value == 1 or nil
        elseif kind == "toggle" then
            if value == 1 and not held[id] then
                if key == "panelPower" and settings.stage ~= 2 then
                    stage(settings.stage == 0 and 1 or 0)
                elseif key ~= "hudPower" or settings.stage == 2 then
                    settings[key] = 1 - settings[key]
                end
            end
            held[id] = value == 1 or nil
        elseif kind == "hold" then
            settings[key] = value
        else
            settings[key] = (value + 1) / 2
        end
        return true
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
