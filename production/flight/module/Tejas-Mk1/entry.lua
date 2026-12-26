-- Phase 1 registration candidate. No aircraft, model or flight provider is registered.
local path = assert(_G.current_mod_path, "missing module path")
local translate = assert(_G._, "missing translator")
local id = "Tejas-Mk1"
_G.declare_plugin(id, {
    installed = true,
    dirName = path,
    displayName = translate("Tejas Mk1 · Input study"),
    fileMenuName = translate("Tejas Mk1"),
    version = "0.1.0-dev",
    state = "installed",
    info = translate("Local input and cockpit test. No player aircraft included."),
    InputProfiles = {[id] = path .. "/Input"}
})
_G.plugin_done()
