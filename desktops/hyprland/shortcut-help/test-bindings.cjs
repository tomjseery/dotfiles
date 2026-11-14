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
assert.equal(entries[5].shortcut, "Win+1");
assert.equal(entries[5].context, "hold to repeat");
assert.equal(bindings.filtered(entries, "Essentials", "mute").length, 1,
    "search spans all categories even from Essentials");
assert.equal(bindings.filtered(entries, "All", "Super+Shift").length, 1);
assert.equal(bindings.filtered(entries, "All", "nothing-matches").length, 0);
assert.equal(bindings.filtered(entries, "Media", "").length, 1);
console.log("Shortcut Guide: coverage, source labels, contexts, categories and search pass");

const common = bindings.entries([
    {modmask:64,key:"Return",description:"App: Terminal"},
    {modmask:12,key:"T",description:"App: Terminal"},
    {modmask:65,key:"S",description:"Utilities: Screen snip"},
    {modmask:65,key:"S",description:"Utilities: Screen snip (fallback)"},
    {modmask:64,key:"R",description:"App overview"},
    {modmask:64,key:"SUPER_L",release:true,description:"Shell: Toggle search"},
    {modmask:64,key:"mouse:272",mouse:true,description:"Window: Move"},
    {modmask:65,key:"Left",description:"Snap to left half"},
    {modmask:64,key:"Left",description:"Window: Focus Left"},
]);
const allNotes = bindings.notes(common,"All","");
assert.equal(allNotes.length,7,"Aliases and fallback records share a note");
assert.equal(allNotes.reduce((sum,note)=>sum+note.bindingIds.length,0),common.length,
    "Grouping retains every runtime binding identity");
const terminal = allNotes.find(note=>note.title==="Open a terminal");
assert.equal(terminal.alternatives.length,2);
assert.equal(terminal.alternatives[0].shortcut,"Win+Enter");
const snip = allNotes.find(note=>note.kind==="capture");
assert.equal(snip.bindingIds.length,2);
assert.equal(snip.alternatives.length,1,"The fallback does not repeat identical keys");
assert(snip.detail.includes("paste"));
assert(bindings.notes(common,"Essentials","").some(note=>note.title==="Find and open an app"),
    "The user's actual app launcher is in Start here");
assert(!bindings.filtered(common,"Essentials","").some(entry=>entry.context.includes("release")));
assert.equal(common[5].shortcut,"Left Win","Holding a Win key should not imply pressing two Win keys");
assert(bindings.notes(common,"Essentials","how do i move a window").some(note=>note.kind==="move"));
assert(bindings.notes(common,"All","snipping tool").some(note=>note.kind==="capture"));
assert.equal(common[7].kind,"snap");
assert.equal(common[7].direction,"left");
assert.equal(common[8].kind,"focus");
assert(common[8].detail.includes("stay in the same places"));
console.log("Illustrated notes: plain-language search, diagrams, aliases and complete coverage pass");
assert.equal(bindings.filtered(common,"All","Win + R").length,1,"Spaces around + should still find the exact chord");
const letters = bindings.entries([
    {modmask:4,key:"I",description:"Foo"},
    {modmask:4,key:"Z",description:"Zzz"},
]);
assert.equal(bindings.filtered(letters,"All","i").length,1,"A letter key must not be discarded as an English filler word");
const opaque = bindings.entries([{modmask:64,key:"R",description:"App overview",dispatcher:"HL.Dispatcher(exec_cmd)",arg:"12345"}]);
assert.equal(bindings.filtered(opaque,"All","12345").length,0,"Internal callback IDs must not create irrelevant search results");
