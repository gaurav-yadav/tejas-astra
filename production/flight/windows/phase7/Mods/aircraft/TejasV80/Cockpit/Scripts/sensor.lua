-- Local cockpit controller helpers. Handles are private to each device.
local M = {}
function M.number(v, low, high)
    return type(v) == "number" and v == v and v >= low and v <= high
end

function M.read(sensors, key, low, high, index)
    local ok, a, b = pcall(function() return sensors[key]() end)
    local v = a
    if index == 2 then v = b end
    if ok and M.number(v, low, high) then return v end
end

function M.channel(key)
    local ch = {value=get_param_handle(key), valid=get_param_handle(key .. "_VALID")}
    function ch:set(v)
        self.value:set(v or 0)
        self.valid:set(v ~= nil and 1 or 0)
    end
    return ch
end

function M.sample(name, tick, values)
    -- Caller selects the sample interval.
    if log and log.write then
        pcall(log.write, "TEJAS_V80_COCKPIT", log.INFO or 4,
            name .. " tick=" .. tostring(tick) .. " " .. values)
    end
end
return M
