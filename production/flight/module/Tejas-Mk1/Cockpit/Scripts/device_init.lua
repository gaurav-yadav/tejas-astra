-- Candidate device registration only. Local device numbers belong to this package.
local path = assert(_G.LockOn_Options.script_path)
local commands = dofile(path .. "command_defs.lua")
_G.creators = {
    [commands.device] = {"avLuaDevice", path .. "controls.lua"}
}
