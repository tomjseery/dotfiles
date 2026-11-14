# Help & shortcuts

The optional **Shortcut Guide** puts a small keyboard icon in the Hyprland top
bar. Click it or press **Win+/** to open a searchable cheat sheet. Press **Escape**,
click outside, or press **Win+/** again to close it. It starts hidden and does not
move or resize application windows.

Search for an action such as `screenshot`, or a key such as `Win+Shift`. Search
covers every category; **All shortcuts** shows every active desktop binding.
**Start here** collects everyday actions. A category sidebar separates windows,
workspaces, apps, screen capture, sound, desktop tools and power controls.
Larger note cards use a diagram, readable key labels and a short explanation;
expand “other shortcuts” to see alternative key combinations for the same action. The guide reads
Hyprland's effective bindings, including mouse controls and custom mappings, and
refreshes after configuration reloads. Descriptions live beside the bindings.
Application-specific shortcuts belong to their applications' own configurations.

## Repository configuration

[`config.json`](../../config.json) at the repository root contains portable install
choices. Optional features ship disabled:

```json
{
  "schema_version": 1,
  "features": {
    "shortcut_guide": false
  }
}
```

Set `shortcut_guide` to `true`, then apply that profile:

```sh
./install/shortcut-help.sh --features ./config.json --dry-run
./install/shortcut-help.sh --features ./config.json
```

The Hyprland configuration must already be installed. For a fresh desktop,
`./install/hyprland.sh --features ./config.json` reconstructs the selected feature.
The package stage accepts the same profile; this guide reuses the existing shell
and adds no package dependencies.

For a machine-specific selection without editing the shared profile:

```sh
./install/shortcut-help.sh --hyprland on
./install/shortcut-help.sh --hyprland off
```

The installer saves effective choices in `~/.config/dotfiles/features.json`.
Repeating either installer without a profile or switch preserves those saved
choices; explicitly passing `--features ./config.json` reapplies the repository
profile. Missing choices default off. Invalid types, unknown features and unsupported
schema versions fail before writes. `--configs-only` is accepted; this installer
always changes configuration only.

Disabling removes the guide files, button, panel hook and guide shortcut. Other
shortcuts, visual preset, dock pins and desktop preferences are preserved. Existing
unrelated files at guide-owned paths or conflicting shell patches are refused.
Changed configuration is backed up under
`~/.local/state/dotfiles/shortcut-help/backups/`. No desktop is restarted.

## Checks

Installer checks use disposable homes:

```sh
uvx --with pytest pytest -q tests/test_shortcut_help.py tests/test_hyprland.py
node desktops/hyprland/shortcut-help/test-bindings.cjs
```

For native keyboard, rendering and focus checks in a private nested compositor:

```sh
python3 -B desktops/hyprland/preview.py --shortcut-guide --output /tmp/shortcut-guide-preview
```

Native verification additionally needs `wtype` (or an executable supplied through
`DOTFILES_WTYPE`). The harness aligns the virtual keyboard's slash key with its physical keycode
and injects pointer events into its own temporary QML items. These test hooks
are never installed into the live desktop.
