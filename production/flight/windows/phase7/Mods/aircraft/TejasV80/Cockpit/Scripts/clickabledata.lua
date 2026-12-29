dofile(LockOn_Options.common_script_path .. "clickable_common.lua")
local display = dofile(LockOn_Options.script_path .. "display_config.lua")

elements = {
    [display.test_connector] = {
        class = {class_type.BTN},
        hint = "Flight display test",
        device = display.device,
        action = {display.test_command},
        stop_action = {display.test_command},
        arg = {display.test_button_arg},
        arg_value = {1},
        arg_lim = {{0, 1}},
        use_release_message = {true},
    },
}
