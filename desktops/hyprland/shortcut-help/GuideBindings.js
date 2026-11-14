// Managed by dotfiles shortcut help.
.pragma library

function modifiers(mask) {
    return [[64, "Win"], [4, "Ctrl"], [8, "Alt"], [1, "Shift"], [2, "Caps"], [16, "Mod2"], [32, "Mod3"], [128, "Mod5"]]
        .filter(pair => (mask & pair[0]) !== 0).map(pair => pair[1]);
}

function keyName(key, code) {
    const names = { Slash: "/", Return: "Enter", space: "Space", Escape: "Esc",
        Page_Up: "Page Up", Page_Down: "Page Down", BracketLeft: "[", BracketRight: "]",
        Semicolon: ";", Apostrophe: "'", SUPER_L: "Left Win", SUPER_R: "Right Win", "mouse:272": "Left mouse",
        "mouse:273": "Right mouse", "mouse:274": "Middle mouse", "mouse:275": "Mouse back", "mouse:276": "Mouse forward",
        mouse_up: "Scroll up", mouse_down: "Scroll down", XF86AudioRaiseVolume: "Volume +", XF86AudioLowerVolume: "Volume −",
        XF86AudioMute: "Mute", XF86AudioMicMute: "Mic mute", XF86AudioPlay: "Play", XF86AudioPause: "Pause",
        XF86AudioNext: "Next track", XF86AudioPrev: "Previous track", XF86MonBrightnessUp: "Brightness +", XF86MonBrightnessDown: "Brightness −" };
    if (names[key] || key) return names[key] || key;
    if (code >= 10 && code <= 19) return String((code - 9) % 10);
    const physical = { 82: "Keypad −", 86: "Keypad +", 87: "Keypad 1", 88: "Keypad 2", 89: "Keypad 3",
        83: "Keypad 4", 84: "Keypad 5", 85: "Keypad 6", 79: "Keypad 7", 80: "Keypad 8", 81: "Keypad 9", 90: "Keypad 0" };
    return physical[code] || "Keycode " + code;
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
    if (/screenshot|record|capture|region|screen snip|google lens|character recognition|recognized text|pick color|translate screen/.test(text)) return "Screenshots";
    if (/volume|media|audio|music|play|mute|track/.test(text)) return "Media";
    if (/lock|session|logout|sleep|shutdown|reboot/.test(text)) return "Session";
    if (/window|focus|float|fullscreen|maximi|resize|snap|direction|split|group|layout/.test(text)) return "Windows";
    if (/launch|terminal|browser|file manager|editor|application|app /.test(text)) return "Applications";
    return "Desktop";
}

function explain(description) {
    const clean = description.replace(/ \(fallback\)$/i, "").replace(/ \((keypad|physical number row)\)$/i, "");
    const text = clean.toLowerCase();
    const info = { title: clean.replace(/^[^:]+: /, ""), detail: "", kind: "generic", direction: "", symbol: "keyboard", keywords: "" };
    const direction = text.match(/\b(left|right|up|down)\b/);
    info.direction = direction ? direction[1] : "";
    const workspace = text.match(/workspace: focus (\d+)$/);
    const send = text.match(/window: send to workspace (\d+)$/);
    if (/snap/.test(text)) {
        info.title = "Put a window on the " + (info.direction || "chosen") + " half";
        info.detail = "Move and resize the current window to fill half the screen. Useful for working with two apps side by side.";
        info.kind = "snap"; info.keywords = "move window split screen side by side arrange";
    } else if (workspace) {
        info.title = "Go to workspace " + workspace[1];
        info.detail = "A workspace is a separate desktop of windows. Switch to this one without closing your apps.";
        info.kind = "workspace"; info.keywords = "change desktop switch desktop";
    } else if (send) {
        info.title = "Send this window to workspace " + send[1];
        info.detail = "Move the current window to another desktop so you can keep different tasks apart.";
        info.kind = "workspaceMove"; info.keywords = "move window another desktop";
    } else if (/window: focus/.test(text)) {
        info.title = "Switch to the window " + (/left|right/.test(info.direction) ? "on the " + info.direction : info.direction === "up" ? "above" : info.direction === "down" ? "below" : "nearby");
        info.detail = "Choose which window receives your typing. The windows stay in the same places.";
        info.kind = "focus"; info.keywords = "select window change active window";
    } else if (/switch to next window/.test(text)) {
        info.title = "Switch between open windows";
        info.detail = "Cycle through your open windows, like Alt+Tab on Windows.";
        info.kind = "focus"; info.direction = "right"; info.keywords = "switch apps change active window";
    } else if (/window: move/.test(text)) {
        info.title = info.direction ? "Move this window " + info.direction : "Move a window with the mouse";
        info.detail = info.direction ? "Reposition the current window in this direction." : "Hold the shown key and mouse button, then drag the window to a new position.";
        info.kind = "move"; info.keywords = "drag reposition arrange";
    } else if (/window: resize|split ratio/.test(text)) {
        info.title = /split ratio/.test(text) ? (/decrease/.test(text) ? "Give the tiled window less space" : "Give the tiled window more space") : "Change a window's size";
        info.detail = /split ratio/.test(text) ? "Adjust how much room the current window takes in the tiled layout." : "Resize the current window using the shown keys or mouse button.";
        info.kind = "resize"; info.keywords = "make window bigger smaller size";
        const dimensions = text.match(/exactly (\d+) by (\d+)/);
        if (dimensions) {
            info.title = "Resize the window to " + dimensions[1] + " × " + dimensions[2];
            info.detail = "Set the window to this width and height in pixels.";
        }
    } else if (/window: float\/tile/.test(text)) {
        info.title = "Let a window move freely / tile it again";
        info.detail = "Floating windows can overlap and move freely. Tiled windows share the screen automatically.";
        info.kind = "move"; info.keywords = "floating tiling untile overlap";
    } else if (/window: fullscreen$|window: maximize/.test(text)) {
        info.title = /maximize/.test(text) ? "Make this window fill the available space" : "Show this window fullscreen";
        info.detail = "Enlarge the current window. Press the shortcut again to return to its previous size.";
        info.kind = "fullscreen"; info.keywords = "full screen bigger expand maximize";
    } else if (/window: close$/.test(text)) {
        info.title = "Close the current window"; info.detail = "Close the window you are using. Save your work first.";
        info.kind = "app"; info.symbol = "close"; info.keywords = "quit exit app";
    } else if (/forcefully zap/.test(text)) {
        info.title = "Force-close an unresponsive window"; info.detail = "Select the window to terminate. Unsaved work in that app may be lost.";
        info.kind = "app"; info.symbol = "close"; info.keywords = "kill frozen hung app";
    } else if (/fullscreen spoof/.test(text)) {
        info.title = "Change the app's reported fullscreen state"; info.detail = "An advanced control that changes the fullscreen state reported to the app separately from its window layout.";
        info.kind = "fullscreen";
    } else if (/window: pin$/.test(text)) {
        info.title = "Keep this window on every workspace"; info.detail = "Pin a floating window so it remains visible as you switch between desktops.";
        info.kind = "app"; info.symbol = "keep"; info.keywords = "sticky all desktops";
    } else if (/explain win\+q/.test(text)) {
        info.title = "Show help for closing windows"; info.detail = "Explain the close-window shortcut. Alt+F4 is left available to virtual machines.";
        info.symbol = "help";
    } else if (/app: terminal/.test(text)) {
        info.title = "Open a terminal"; info.detail = "Open a command window for running commands, builds and terminal apps.";
        info.kind = "app"; info.symbol = "terminal"; info.keywords = "command prompt console shell";
    } else if (/toggle search|app overview/.test(text)) {
        info.title = "Find and open an app"; info.detail = "Open the app launcher. Type an app's name, then press Enter.";
        info.kind = "app"; info.symbol = "search"; info.keywords = "start menu search launch programs applications";
    } else if (/file manager/.test(text)) {
        info.title = "Browse files and folders"; info.detail = "Open your file manager to find, copy and organise files.";
        info.kind = "app"; info.symbol = "folder_open"; info.keywords = "explorer documents downloads";
    } else if (/shortcut guide|cheatsheet/.test(text)) {
        info.title = "Show or hide this shortcut guide"; info.detail = "Bring these notes back whenever you need a reminder. Escape also closes them.";
        info.symbol = "help"; info.keywords = "help cheat sheet keyboard shortcuts";
    } else if (/desktop settings and presets/.test(text)) {
        info.title = "Open desktop settings"; info.detail = "Adjust the dashboard, widgets, appearance and saved Blue/Charcoal presets.";
        info.kind = "app"; info.symbol = "settings"; info.keywords = "configure theme change colours wallpaper";
    } else if (/system monitor|app: task manager/.test(text)) {
        info.title = "See running apps and system usage"; info.detail = "Open the system monitor to inspect processes, CPU usage and memory.";
        info.kind = "app"; info.symbol = "monitoring"; info.keywords = "task manager frozen process ram performance";
    } else if (/screen snip/.test(text)) {
        info.title = "Take a screenshot of an area"; info.detail = "Drag a box around the part of the screen you want to capture. The image is copied so you can paste it.";
        info.kind = "capture"; info.keywords = "screenshot snipping tool crop select region capture";
    } else if (/screenshot/.test(text)) {
        info.title = /full.screen/.test(text) ? "Copy a screenshot of the whole screen" : /& file/.test(text) ? "Take and save a screenshot" : "Copy a screenshot";
        info.detail = /& file/.test(text) ? "Capture an image, save it as a file and copy it for pasting." : "Capture the screen as an image and copy it to the clipboard so you can paste it into another app.";
        info.kind = "capture"; info.keywords = "snipping screen capture picture image clipboard paste";
    } else if (/clipboard history/.test(text)) {
        info.title = "Find something you copied earlier"; info.detail = "Browse clipboard history and choose an earlier item to copy again.";
        info.kind = "clipboard"; info.keywords = "paste history previous copied text";
    } else if (/google lens/.test(text)) {
        info.title = "Search an image on the screen"; info.detail = "Select a screen region to search for it with Google Lens.";
        info.kind = "capture"; info.symbol = "image_search"; info.keywords = "visual search picture";
    } else if (/character recognition|recognized text/.test(text)) {
        info.title = "Copy text from an image on screen"; info.detail = "Select an area. The recognised words are copied as text so you can paste them.";
        info.kind = "capture"; info.symbol = "text_fields"; info.keywords = "ocr extract words clipboard";
    } else if (/translate screen/.test(text)) {
        info.title = "Translate text on the screen"; info.detail = "Select a screen region to read a translation of the text inside it.";
        info.kind = "capture"; info.symbol = "translate";
    } else if (/pick color/.test(text)) {
        info.title = "Copy a colour from the screen"; info.detail = "Click a colour to copy its #RRGGBB colour code to the clipboard.";
        info.kind = "capture"; info.symbol = "colorize"; info.keywords = "colour picker eyedropper hex";
    } else if (/emoji/.test(text)) {
        info.title = "Choose an emoji"; info.detail = "Find an emoji and copy it so you can paste it into another app.";
        info.kind = "clipboard"; info.symbol = "mood";
    } else if (/ai summary/.test(text)) {
        info.title = "Summarise selected text"; info.detail = "Send the selected text to the configured AI summary helper.";
        info.kind = "clipboard"; info.symbol = "summarize";
    } else if (/scratchpad/.test(text)) {
        info.title = /send/.test(text) ? "Hide this window in the scratchpad" : "Show or hide the scratchpad";
        info.detail = "The scratchpad is a hidden extra workspace for windows you want to bring back quickly.";
        info.kind = "workspace"; info.keywords = "hide window temporary desktop special workspace";
    } else if (/session: lock$/.test(text)) {
        info.title = "Lock the screen"; info.detail = "Keep your apps running and require your password before using the desktop again.";
        info.kind = "lock"; info.symbol = "lock"; info.keywords = "secure privacy away";
    } else if (/session menu/.test(text)) {
        info.title = "Open the lock and power menu"; info.detail = "Choose whether to lock, sleep, restart or shut down.";
        info.kind = "lock"; info.symbol = "power_settings_new"; info.keywords = "logout restart reboot shutdown";
    } else if (/session: sleep/.test(text)) {
        info.title = "Put the computer to sleep"; info.detail = "Suspend the computer while keeping your apps ready to resume.";
        info.kind = "lock"; info.symbol = "bedtime"; info.keywords = "suspend power";
    } else if (/session: shut down/.test(text)) {
        info.title = "Shut down the computer"; info.detail = "Power off the computer. Save your work first.";
        info.kind = "lock"; info.symbol = "power_settings_new"; info.keywords = "power off";
    } else if (/^app:/.test(text)) {
        info.title = "Open " + clean.slice(5).toLowerCase(); info.kind = "app"; info.symbol = /browser/.test(text) ? "public" : /editor/.test(text) ? "code" : "apps";
        info.detail = "Launch the application configured for this shortcut.";
    } else if (/^media:/.test(text)) {
        info.kind = "media"; info.symbol = /mic/.test(text) ? "mic" : /track|play/.test(text) ? "play_arrow" : "volume_up";
        info.detail = /mic/.test(text) ? "Change whether your microphone can be heard by apps." : /volume|speaker|mute/.test(text) ? "Adjust the computer's sound output." : "Control the music or video currently playing.";
        info.title = /mic/.test(text) ? "Mute / unmute the microphone" : /mute/.test(text) ? "Mute / unmute the speakers" : /lower/.test(text) ? "Turn the volume down" : /raise/.test(text) ? "Turn the volume up" : /next/.test(text) ? "Skip to the next track" : /previous/.test(text) ? "Go back to the previous track" : "Play or pause";
    } else if (/record/.test(text)) {
        info.title = "Record " + (/full screen|record screen/.test(text) ? "the whole screen" : "an area") + (/with sound/.test(text) ? " (with sound)" : " (no sound)");
        info.kind = "capture"; info.symbol = "videocam"; info.detail = "Start or stop a screen recording. The action name shows whether sound is included.";
    } else if (/toggle.*sidebar/.test(text)) {
        info.title = /detach/.test(text) ? "Open the left panel as a separate window" : "Show or hide the " + (info.direction || "side") + " panel";
        info.detail = "Open the desktop's side panel to access its tools and information.";
        info.kind = "app"; info.symbol = "dock_to_right";
    } else if (/toggle bar/.test(text)) {
        info.title = "Show or hide the top bar"; info.detail = "Hide the status bar for more space. Press the same shortcut to bring it back.";
        info.kind = "app"; info.symbol = "dock_to_top";
    } else if (/widget overlay/.test(text)) {
        info.title = "Bring desktop widgets over your apps"; info.detail = "Show the widget overlay without moving your application windows.";
        info.kind = "app"; info.symbol = "dashboard";
    } else if (/on-screen keyboard/.test(text)) {
        info.title = "Show a keyboard on the screen"; info.detail = "Use the mouse to press keys on a virtual keyboard. The same shortcut hides it.";
        info.kind = "app"; info.symbol = "keyboard";
    } else if (/media controls/.test(text)) {
        info.title = "Show music and video controls"; info.detail = "Open the playback controls for the current media.";
        info.kind = "media"; info.symbol = "play_arrow";
    } else if (/toggle overview/.test(text)) {
        info.title = "See open windows and workspaces"; info.detail = "Open the desktop overview to choose a window or another workspace.";
        info.kind = "workspace";
    } else if (/wallpaper/.test(text)) {
        info.title = /random/.test(text) ? "Choose a random desktop background" : "Choose a desktop background";
        info.detail = /random/.test(text) ? "Pick another image from the configured wallpaper collection." : "Open the wallpaper picker to select a background image.";
        info.kind = "app"; info.symbol = "wallpaper";
    } else if (/light\/dark/.test(text)) {
        info.title = "Switch light / dark colours"; info.detail = "Change the shell's colour mode between light and dark.";
        info.symbol = "dark_mode";
    } else if (/restart widgets/.test(text)) {
        info.title = "Reload desktop widgets"; info.detail = "Restart the desktop shell's widgets and panels. Your application windows stay open.";
        info.kind = "app"; info.symbol = "refresh";
    } else if (/cycle panel family/.test(text)) {
        info.title = "Switch to the next panel layout"; info.detail = "Cycle through the shell's available panel layouts.";
        info.kind = "app"; info.symbol = "dashboard_customize";
    } else if (/welcome guide/.test(text)) {
        info.title = "Open the desktop welcome guide"; info.detail = "Read the desktop's introduction and setup guidance.";
        info.symbol = "help";
    } else if (/edit user keybinds/.test(text)) {
        info.title = "Edit your keyboard shortcuts"; info.detail = "Open the custom shortcut configuration file in your editor.";
        info.kind = "app"; info.symbol = "code";
    } else if (/virtual-machine mode/.test(text)) {
        info.title = "Pass desktop shortcuts to a virtual machine"; info.detail = "Enter a mode where shortcuts pass through to the VM. Use the same shortcut to leave this mode.";
        info.kind = "app"; info.symbol = "desktop_windows";
    } else if (/test.*notification/.test(text)) {
        info.title = "Preview a desktop notification"; info.detail = /urgent/.test(text) ? "Send a test notification with urgent priority." : /image/.test(text) ? "Send a test notification containing an image." : "Send a sample desktop notification.";
        info.kind = "app"; info.symbol = "notifications";
    } else if (/^workspace:/.test(text)) {
        info.kind = "workspace"; info.detail = "Workspaces are separate desktops that organise your open windows."; info.keywords = "desktop change switch";
    } else if (/^window:/.test(text)) {
        info.kind = "app"; info.symbol = "web_asset";
        if (/send to workspace/.test(text)) { info.kind = "workspaceMove"; info.detail = "Move the current window to another workspace in this direction."; }
    } else if (/brightness|zoom/.test(text)) {
        info.kind = "fullscreen"; info.detail = /brightness/.test(text) ? "Make the display easier to see by adjusting its brightness." : "Magnify or shrink the desktop view.";
    } else if (/^unnamed shortcut/.test(text)) {
        info.title = "Custom shortcut";
        info.detail = "This action has no description in its shortcut configuration.";
    }
    return info;
}

function entries(bindings, sourceTree) {
    const known = labels(sourceTree || {});
    return bindings.map((bind, index) => {
        const mods = modifiers(bind.modmask || 0);
        const displayMods = /^SUPER_[LR]$/.test(bind.key || "") ? mods.filter(mod => mod !== "Win") : mods;
        const shortcut = displayMods.concat([keyName(bind.key, bind.keycode)]).join("+");
        const description = bind.description || known[signature(mods, bind.key || "")]
            || ("Unnamed shortcut · " + (bind.dispatcher || "custom action"));
        const context = [];
        if (bind.mouse) context.push("hold and drag");
        if (bind.release) context.push("on release");
        if (bind.repeat) context.push("hold to repeat");
        if (bind.locked) context.push("also available while locked");
        if (bind.submap) context.push("mode: " + bind.submap);
        const group = category(description);
        const note = explain(description);
        return { id: index, shortcut: shortcut, description: description,
            workspace: parseInt((description.match(/(?:workspace: focus |send to workspace )(\d+)/i) || [])[1] || "0"),
            title: note.title, detail: note.detail, kind: note.kind, direction: note.direction, symbol: note.symbol,
            keyParts: displayMods.concat([keyName(bind.key, bind.keycode)]),
            category: group, context: context.join(" · "),
            essential: !bind.release && !/workspace number|keypad/.test(description.toLowerCase())
                && /app: terminal|toggle search|app overview|file manager|launcher|switch to next window|close window|window: close$|window: focus|window: float|window: fullscreen$|window: maximize|screen snip|workspace: focus [1-3] \(|shortcut guide|cheatsheet|snap|lock screen|session: lock/.test(description.toLowerCase()),
            searchable: (shortcut + " " + description + " " + note.title + " " + note.detail + " " + note.keywords + " " + group + " " + context.join(" ")
                + " " + (bind.dispatcher || "") + " " + (bind.arg || "")).toLowerCase() };
    });
}

function filtered(entries, category, query) {
    const words = query.toLowerCase().replace(/windows key|super/g, "win").replace(/\s*\+\s*/g, "+").trim().split(/\s+/).filter(Boolean);
    const terms = words.length > 2 ? words.filter(term => !["how", "do", "i", "a", "an", "the", "my", "to"].includes(term)) : words;
    const result = entries.filter(entry => (terms.length > 0 || category === "All" ||
        (category === "Essentials" ? entry.essential : entry.category === category))
        && terms.every(term => entry.searchable.includes(term)));
    if (category === "Essentials" && terms.length === 0) {
        const rank = entry => {
            const text = entry.description.toLowerCase();
            if (/toggle search|launcher|app overview/.test(text)) return 0;
            if (/terminal/.test(text)) return 1;
            if (/file manager/.test(text)) return 2;
            if (/snap/.test(text)) return 3;
            if (/switch to next window/.test(text)) return 4;
            if (/window: focus/.test(text)) return 5;
            if (/close/.test(text)) return 6;
            if (/float|fullscreen|maximize/.test(text)) return 7;
            if (/workspace/.test(text)) return 8;
            if (/screen snip/.test(text)) return 9;
            if (/shortcut guide|cheatsheet/.test(text)) return 11;
            return 10;
        };
        result.sort((a, b) => rank(a) - rank(b));
    }
    return result;
}

function notes(entries, category, query) {
    const grouped = [];
    const byMeaning = {};
    for (const entry of filtered(entries, category, query)) {
        const identity = entry.title + "\0" + entry.detail + "\0" + entry.context + (/^Unnamed shortcut/.test(entry.description) ? "\0" + entry.id : "");
        let note = byMeaning[identity];
        if (!note) {
            note = Object.assign({}, entry, { alternatives: [], bindingIds: [] });
            byMeaning[identity] = note;
            grouped.push(note);
        }
        note.bindingIds.push(entry.id);
        if (!note.alternatives.some(alternative => alternative.shortcut === entry.shortcut)) {
            note.alternatives.push({ shortcut: entry.shortcut, keyParts: entry.keyParts });
        }
    }
    for (const note of grouped) {
        note.alternatives.sort((a, b) => a.keyParts.length - b.keyParts.length || a.shortcut.localeCompare(b.shortcut));
    }
    return grouped;
}
