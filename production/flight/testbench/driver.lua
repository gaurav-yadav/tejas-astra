-- Line protocol for a single local review session. Only registered numeric events are accepted.
local host = dofile("production/flight/testbench/host.lua")
local poses = dofile("production/flight/testbench/pose.lua")
local device, preview, buttons, axes, panel
local function reload()
    device, preview = host.open(), poses.new()
    buttons, axes = {}, {}
    for _, row in ipairs(device.defs.buttons) do buttons[row[1]] = row end
    for _, row in ipairs(device.defs.axes) do axes[row[1]] = row end
end
reload()

local function snapshot()
    local fields = {}
    for _, source in ipairs({device.values, preview.read(), panel and device.panel}) do
        for key, value in pairs(source) do fields[#fields + 1] = key .. "=" .. tostring(value) end
    end
    table.sort(fields)
    return table.concat(fields, " ")
end

local function catalog(groups)
    local rows = {}
    for _, group in ipairs(groups) do
        for _, row in ipairs(group) do
            local fields = {row[1], row[2], row[3], row[4] or "", row[5] or "axis"}
            for _, area in ipairs(row.areas or {}) do fields[#fields + 1] = table.concat(area, ",") end
            rows[#rows + 1] = table.concat(fields, "|")
        end
    end
    return table.concat(rows, "\t")
end

local function dispatch(line)
    if line == "catalog" then return catalog({device.defs.buttons, device.defs.axes}) end
    if line == "panel" then
        panel = {}
        for _, row in ipairs(device.panelDefs) do panel[row[1]] = row end
        return catalog({device.panelDefs})
    end
    if line:match("^select ") then
        local ids = {}
        for token in line:sub(8):gmatch("%S+") do
            local id = tonumber(token)
            if not panel or not panel[id] or panel[id][5] ~= "select" or #ids >= 32 then
                return "error selection"
            end
            ids[#ids + 1] = id
        end
        if #ids == 0 then return "error selection" end
        for _, id in ipairs(ids) do
            device.command(id, 1)
            device.command(id, 0)
        end
    elseif line == "reload" then
        reload()
    elseif line == "reset" then
        device.reset()
        preview = poses.new()
    elseif line == "release" then
        for id, row in pairs(panel or {}) do
            if row[5] then device.command(id, 0) end
        end
        for id in pairs(buttons) do device.command(id, 0) end
        for id, row in pairs(axes) do
            if row[2] ~= "throttle" then device.command(id, row[2] == "wheelBrake" and -1 or 0) end
        end
        -- Releases publish immediately without advancing any review timeline.
    elseif line == "heap" then
        collectgarbage("collect")
        return tostring(collectgarbage("count"))
    else
        local ticks, data = line:match("^step (%d+)(.*)$")
        ticks = tonumber(ticks)
        if not ticks or ticks < 1 or ticks > 192 or #data > 4096 then return "error step" end
        local events = {}
        for token in data:gmatch("%S+") do
            local id, value = token:match("^(%d+):([^:]+)$")
            id, value = tonumber(id), tonumber(value)
            local extra = panel and panel[id]
            local row = extra or buttons[id] or axes[id]
            if not row or not value or value ~= value or value < -1 or value > 1
                or (row[5] and value ~= 0 and value ~= 1) then return "error event" end
            events[#events + 1] = {id, value}
        end
        -- Validation of the entire packet precedes mutation.
        for _, event in ipairs(events) do device.command(event[1], event[2]) end
        for _ = 1, ticks do
            device.tick()
            preview.tick(device.values)
        end
    end
    return snapshot()
end

io.stdout:setvbuf("line")
for line in io.lines() do print(dispatch(line)) end
