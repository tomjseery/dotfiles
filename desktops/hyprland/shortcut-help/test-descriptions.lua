-- Execute only binding registration; dispatcher functions are inert test doubles.
require = function() end
HOME = "/unused-test-home"
is_file_exists = function() return false end
local dispatcher = setmetatable({}, {
    __index = function(self) return self end,
    __call = function() return {} end,
})
local count = 0
hl = {
    dsp = dispatcher,
    bind = function(key, action, options)
        count = count + 1
        assert(options and type(options.description) == "string" and #options.description > 0,
            "Binding lacks a description: " .. key)
    end,
    define_submap = function(name, body) body() end,
}
dofile(assert(arg[1], "Pass the reconstructed hyprland/keybinds.lua path"))
assert(count > 0, "No bindings registered")
print("All " .. count .. " generated default bindings have descriptions")
