-- V80 pilot display reads the same three positions driving the exterior gear.
local gear = {
    parameter = "TEJAS_GEAR_POSITION_STATE",
    unknown = 0,
    up = 1,
    down = 2,
    transit = 3,
}

gear.rows = {
    {id = "unknown", label = "GEAR UNKNOWN", code = gear.unknown},
    {id = "up", label = "GEAR UP", code = gear.up},
    {id = "down", label = "GEAR DOWN", code = gear.down},
    {id = "transit", label = "GEAR TRANSIT", code = gear.transit},
}

function gear.read(read_argument)
    if type(read_argument) ~= "function" then return gear.unknown end
    local all_up = true
    local all_down = true
    for _, index in ipairs({0, 3, 5}) do
        local ok, value = pcall(read_argument, index)
        if not ok or type(value) ~= "number" or value ~= value or value < 0 or value > 1 then
            return gear.unknown
        end
        all_up = all_up and value <= 0.02
        all_down = all_down and value >= 0.98
    end
    if all_up then return gear.up end
    if all_down then return gear.down end
    return gear.transit
end

return gear
