const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const path = require("node:path");
const bindings = vm.createContext({});
vm.runInContext(fs.readFileSync(path.join(__dirname, "GuideBindings.js"), "utf8")
    .replace(".pragma library", ""), bindings);

const input = [
    { modmask: 65, key: "Left", description: "Snap window left" },
    { modmask: 0, key: "XF86AudioMute", description: "Mute audio", locked: true },
    { modmask: 64, key: "mouse:272", description: "Move window", mouse: true },
    { modmask: 64, key: "U", dispatcher: "opaque", arg: "13", submap: "resize" },
    { modmask: 64, key: "Return", release: true },
    { modmask: 64, keycode: 10, repeat: true },
];
const source = { children: [{ keybinds: [
    { mods: ["SUPER"], key: "Return", comment: "Launch terminal" },
] }] };
const entries = bindings.entries(input, source);
assert.equal(entries.length, input.length, "every runtime record remains discoverable");
assert.equal(entries[0].shortcut, "Win+Shift+Left");
assert.equal(entries[2].shortcut, "Win+Left mouse");
assert.equal(entries[3].description, "Unnamed shortcut · opaque");
assert.equal(entries[3].context, "mode: resize");
assert.equal(entries[4].description, "Launch terminal");
assert.equal(entries[4].context, "on release");
assert.equal(entries[5].shortcut, "Win+Number-row 1 (code 10)");
assert.equal(entries[5].context, "hold to repeat");
assert.equal(bindings.filtered(entries, "Essentials", "mute").length, 1,
    "search spans all categories even from Essentials");
assert.equal(bindings.filtered(entries, "All", "Super+Shift").length, 1);
assert.equal(bindings.filtered(entries, "All", "nothing-matches").length, 0);
assert.equal(bindings.filtered(entries, "Media", "").length, 1);
console.log("Shortcut Guide: coverage, source labels, contexts, categories and search pass");
