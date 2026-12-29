dofile(LockOn_Options.common_script_path .. "devices_defs.lua")

indicator_type = indicator_types.COLLIMATOR
purposes = {render_purpose.GENERAL}
init_pageID = 1
page_subsets = {[1] = LockOn_Options.script_path .. "hud_page.lua"}
pages = {[1] = {1}}
