local path = LockOn_Options.script_path
local display = dofile(path .. "display_config.lua")

MainPanel = {"ccMainPanel", path .. "mainpanel_init.lua"}
creators = {
    [display.device] = {"avLuaDevice", path .. "flight_data.lua"},
    [2] = {"avLuaDevice", path .. "flight_reference.lua"},
}
indicators = {
    {"ccIndicator", path .. "ufc-init.lua", 2, {{"TEJAS_UFC_CENTER", "TEJAS_UFC_DOWN", "TEJAS_UFC_RIGHT"}}},
    {"ccIndicator", path .. "rsby-init.lua", 2, {{"TEJAS_RSBY_CENTER", "TEJAS_RSBY_DOWN", "TEJAS_RSBY_RIGHT"}}},
    {"ccIndicator", path .. "lsby-init.lua", 2, {{"TEJAS_LSBY_CENTER", "TEJAS_LSBY_DOWN", "TEJAS_LSBY_RIGHT"}}},
    {"ccIndicator", path .. "center_init.lua", display.device,
        {{"TEJAS_CDISP_CENTER", "TEJAS_CDISP_DOWN", "TEJAS_CDISP_RIGHT"}}},
    {"ccIndicator", path .. "display_init.lua", display.device,
        {{"TEJAS_DISP_CENTER", "TEJAS_DISP_DOWN", "TEJAS_DISP_RIGHT"}}},
    {"ccIndicator", path .. "right_display_init.lua", 2,
        {{"TEJAS_RDISP_CENTER", "TEJAS_RDISP_DOWN", "TEJAS_RDISP_RIGHT"}}},
    {"ccIndicator", path .. "hud_init.lua", nil,
        {{"TEJAS_HUD_CENTER", "TEJAS_HUD_DOWN", "TEJAS_HUD_RIGHT"}}},
}
creators[4] = {"avLuaDevice", LockOn_Options.script_path .. "undercarriage.lua"}
