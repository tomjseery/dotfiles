// Managed by dotfiles shortcut help.
.pragma library

function modifiers(mask) {
    return [[64, "Win"], [4, "Ctrl"], [8, "Alt"], [1, "Shift"], [2, "Caps"], [16, "Mod2"], [32, "Mod3"], [128, "Mod5"]]
        .filter(pair => (mask & pair[0]) !== 0).map(pair => pair[1]);
}

function keyName(key, code) {
    const names = { Slash: "/", Return: "Enter", space: "Space", Escape: "Esc",
        SUPER_L: "Left Win", SUPER_R: "Right Win", "mouse:272": "Left mouse",
        "mouse:273": "Right mouse", "mouse:274": "Middle mouse" };
    if (names[key] || key) return names[key] || key;
    if (code >= 10 && code <= 19) return "Number-row " + ((code - 9) % 10) + " (code " + code + ")";
    const physical = { 82: "Keypad −", 86: "Keypad +", 87: "Keypad 1", 88: "Keypad 2", 89: "Keypad 3",
        83: "Keypad 4", 84: "Keypad 5", 85: "Keypad 6", 79: "Keypad 7", 80: "Keypad 8", 81: "Keypad 9", 90: "Keypad 0" };
    return physical[code] ? physical[code] + " (code " + code + ")" : "Keycode " + code;
}

function signature(mods, key) {
    const normalized = mods.map(mod => mod.toUpperCase().replace("SUPER", "WIN").replace("CONTROL", "CTRL"));
    return normalized.sort().join("+") + ":" + key.toLowerCase();
}

function labels(tree, result) {
    result = result || {};
    for (const bind of (tree.keybinds || [])) {
        if (bind.comment) result[signature(bind.mods || [], bind.key || "")] = bind.comment;
    }
    for (const child of (tree.children || [])) labels(child, result);
    return result;
}

function category(description) {
    const text = description.toLowerCase();
    if (/workspace/.test(text)) return "Workspaces";
    if (/screenshot|record|capture|region/.test(text)) return "Screenshots";
    if (/volume|media|audio|music|play|mute|track/.test(text)) return "Media";
    if (/lock|session|logout|sleep|shutdown|reboot/.test(text)) return "Session";
    if (/window|focus|float|fullscreen|maximi|resize|snap|direction|split|group|layout/.test(text)) return "Windows";
    if (/launch|terminal|browser|file manager|editor|application|app /.test(text)) return "Applications";
    return "Desktop";
}

function entries(bindings, sourceTree) {
    const known = labels(sourceTree || {});
    return bindings.map((bind, index) => {
        const mods = modifiers(bind.modmask || 0);
        const shortcut = mods.concat([keyName(bind.key, bind.keycode)]).join("+");
        const description = bind.description || known[signature(mods, bind.key || "")]
            || ("Unnamed shortcut · " + (bind.dispatcher || "custom action"));
        const context = [];
        if (bind.mouse) context.push("hold and drag");
        if (bind.release) context.push("on release");
        if (bind.repeat) context.push("hold to repeat");
        if (bind.locked) context.push("also available while locked");
        if (bind.submap) context.push("mode: " + bind.submap);
        const group = category(description);
        return { id: index, shortcut: shortcut, description: description,
            category: group, context: context.join(" · "),
            essential: !/workspace number|keypad/.test(description.toLowerCase())
                && /app: terminal|toggle search|launcher|close window|window: close|window: focus|workspace: focus [1-3] \(|shortcut guide|cheatsheet|snap|lock screen|session: lock/.test(description.toLowerCase()),
            searchable: (shortcut + " " + description + " " + group + " " + context.join(" ")
                + " " + (bind.dispatcher || "") + " " + (bind.arg || "")).toLowerCase() };
    });
}

function filtered(entries, category, query) {
    const terms = query.toLowerCase().replace(/super/g, "win").trim().split(/\s+/).filter(Boolean);
    const result = entries.filter(entry => (terms.length > 0 || category === "All" ||
        (category === "Essentials" ? entry.essential : entry.category === category))
        && terms.every(term => entry.searchable.includes(term)));
    if (category === "Essentials" && terms.length === 0) {
        const rank = entry => {
            const text = entry.description.toLowerCase();
            if (/shortcut guide|cheatsheet/.test(text)) return 0;
            if (/terminal/.test(text)) return 1;
            if (/toggle search|launcher/.test(text)) return 2;
            if (/close/.test(text)) return 3;
            if (/snap/.test(text)) return 4;
            if (/window: focus/.test(text)) return 5;
            if (/workspace/.test(text)) return 6;
            return 7;
        };
        result.sort((a, b) => rank(a) - rank(b));
    }
    return result;
}
