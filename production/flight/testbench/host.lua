-- Load this project's candidate scripts in separate Lua environments. This is a
-- test double for specific callbacks, not a DCS interpreter or an untrusted-code sandbox.
local M = {}
local id = "Tejas-Mk1"
M.root = "production/flight/module/" .. id
local scripts = M.root .. "/Cockpit/Scripts/"

local function load_chunk(file, globals)
    assert(file:sub(1, #M.root + 1) == M.root .. "/" and not file:find("..", 1, true), file)
    if _VERSION == "Lua 5.1" then
        return setfenv(assert(loadfile(file)), globals)()
    end
    return assert(loadfile(file, "t", globals))()
end

local function context(api)
    local globals = {
        assert = assert, ipairs = ipairs, pairs = pairs, math = math, string = string, type = type,
        _ = function(label) return label end
    }
    globals._G = globals
    globals.dofile = function(path) return load_chunk(path, globals) end
    for name, value in pairs(api or {}) do globals[name] = value end
    return globals
end

function M.open()
    local plugin, done
    load_chunk(M.root .. "/entry.lua", context({
        current_mod_path = M.root,
        declare_plugin = function(name, data)
            assert(not plugin and name == id and data.dirName == M.root, "invalid registration")
            assert(not data.binaries and data.installed and data.version and data.displayName)
            plugin = data
        end,
        plugin_done = function()
            assert(plugin and not done, "registration order")
            done = true
        end
    }))
    assert(done and plugin.InputProfiles[id] == M.root .. "/Input", "missing profile path")
    local options = {script_path = scripts}
    local devices = context({LockOn_Options = options})
    load_chunk(scripts .. "device_init.lua", devices)
    local defs = load_chunk(scripts .. "command_defs.lua", context())
    local device = assert(devices.creators[defs.device])
    assert(device[1] == "avLuaDevice" and device[2] == scripts .. "controls.lua")
    local input = plugin.InputProfiles[id] .. "/" .. id .. "/"
    local keyboard = load_chunk(input .. "keyboard/default.lua", context())
    local joystick = load_chunk(input .. "joystick/default.lua", context())
    local panelDefs = load_chunk(scripts .. "panel_commands.lua", context())
    local values, panel = {}, {}
    local period
    local callbacks = context({
        LockOn_Options = options,
        get_param_handle = function(name)
            if name:match("^TJ_PANEL_[A-Z]+$") then
                -- Restore the external spelling of each case-insensitive parameter.
                local key = name:sub(10):lower()
                local fields = {"iasKt", "verticalSpeedFpm", "pitchDeg", "bankDeg",
                    "altFt", "headingDeg", "rpmPct", "fuelKg",
                    "leftPage", "centrePage", "rightPage", "point", "stage", "stageTick"}
                for _, row in ipairs(panelDefs) do fields[#fields + 1] = row[2] end
                for _, field in ipairs(fields) do
                    if field:lower() == key then return {set = function(_, v) panel[field] = v end} end
                end
                error("Unknown panel output " .. name)
            end
            assert(name:match("^TJ_TEST_[A-Z]+$"), name)
            local key = name:sub(9):lower()
            return {set = function(_, value) values[key] = value end}
        end,
        make_default_activity = function(dt)
            assert(not period and dt == 1 / 24)
            period = dt
        end
    })
    load_chunk(device[2], callbacks)
    assert(period and callbacks.need_to_be_closed == false)
    callbacks.post_initialize()
    return {
        panel = panel, panelDefs = panelDefs,
        defs = defs, keyboard = keyboard, joystick = joystick, values = values,
        command = callbacks.SetCommand, reset = callbacks.post_initialize, tick = callbacks.update
    }
end
return M
