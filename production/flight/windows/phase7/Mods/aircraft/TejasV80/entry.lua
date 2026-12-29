-- HAL Tejas Mk1, Tejas Astra V80 local player test. Original project Lua (MIT).

local self_ID = "TEJAS_ASTRA_V80"
local free_su25t = "./Mods/aircraft/Su-25T"

declare_plugin(self_ID, {
    installed = true,
    dirName = current_mod_path,
    displayName = _("Tejas Astra V80"),
    fileMenuName = _("TejasV80"),
    version = "0.1.0-v80-p7r3",
    state = "installed",
    developerName = _("Tejas DCS contributors"),
    info = _("First-flight prototype with a provisional SFM and an original Tejas cockpit."),
    InputProfiles = {
        ["TejasV80"] = current_mod_path .. "/Input/TejasV80",
    },
})

mount_vfs_liveries_path(current_mod_path .. "/Liveries")
mount_vfs_model_path(current_mod_path .. "/Shapes")
mount_vfs_model_path(current_mod_path .. "/Cockpit/Shapes")
mount_vfs_texture_path(current_mod_path .. "/Textures")


dofile(current_mod_path .. "/TejasV80.lua")
dofile(current_mod_path .. "/Views.lua")
make_view_settings("TejasV80", ViewSettings, SnapViews)

make_flyable(
    "TejasV80",
    current_mod_path .. "/Cockpit/Scripts/",
    { old = 54 },
    free_su25t .. "/comm.lua"
)

plugin_done()
