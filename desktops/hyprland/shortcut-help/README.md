# Shortcut Guide shell module

This optional module supplies the top-bar keyboard button and searchable illustrated
Hyprland cheat sheet. The feature installer owns its selection; the panel starts
closed. Click the button or press Win+/ to toggle it, and Escape or a click outside
to close it. Searching checks all categories; with no search, Essentials highlights
common actions and All shortcuts exposes every configured binding.
The larger, opaque panel uses a category sidebar and illustrated note cards.
GuideBindings.js enriches the source descriptions without assigning any keys,
groups aliases while retaining every binding ID, and searches plain-language
explanations as well as the actual key combinations.

`GuideBindings.js` formats the live `hyprctl -j binds` result. Existing source
descriptions enrich missing runtime descriptions, while undescribed bindings stay
visible with an explicit fallback. Mouse bindings, keycodes, release/repeat flags,
locked bindings and submaps remain visible. Guide rows never dispatch actions.

## Reconstruction contract

Apply `guide.patch` with `-p1` at `config/quickshell/ii`, after the existing
base and Quickshell patches. Apply `descriptions.patch` with `-p1` at `config`
when enabling the guide. It labels generated workspace bindings as well as static
actions. Disabling does not require this patch or rewrite existing descriptions,
so custom binding definitions continue to work independently of the guide. Copy these owned files only when enabled:

| Source | Relative destination beneath `config/quickshell/ii` |
| --- | --- |
| `GuideBindings.js` | `modules/ii/shortcutGuide/GuideBindings.js` |
| `GuideState.qml` | `modules/ii/shortcutGuide/GuideState.qml` |
| `ShortcutGuide.qml` | `modules/ii/shortcutGuide/ShortcutGuide.qml` |
| `ShortcutDiagram.qml` | `modules/ii/shortcutGuide/ShortcutDiagram.qml` |
| `ShortcutGuideButton.qml` | `modules/ii/bar/ShortcutGuideButton.qml` |

Reconstruct without the patch and remove these feature-owned files when disabled.
The bar addition is computed from the user's existing layout, leaving saved layout
settings intact. It appends one keyboard button to the horizontal top bar.

IPC target `cheatsheet` exposes `open`, `close`, `toggle`, `visible` and `count`.
The last two return strings for isolated native acceptance. Bindings refresh when
opening, when pressing Refresh and after a compositor configuration reload while
the guide is open. `count` is the last successful runtime record count, not the
number currently visible after filtering.

## Checks

Run `node desktops/hyprland/shortcut-help/test-bindings.cjs`. Native rendering,
keyboard/focus and monitor behaviour require the repository's isolated nested
Hyprland acceptance harness; JavaScript checks alone do not prove them.
Run `lua desktops/hyprland/shortcut-help/test-descriptions.lua <reconstructed-keybinds.lua>`
to check that all generated default bindings have descriptions without dispatching
any compositor actions. `files.json` lists only the installed runtime payload;
tests and documentation stay in the repository.
