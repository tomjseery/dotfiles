# KDE wallpaper collection

A small PyQt6 picker for the five personally selected ultrawide images.
The KDE section owns the application and shortcuts. Artwork stays outside Git
in `~/Pictures/Wallpapers/selected/`; `collection.json` defines titles, order,
relative paths and original source links. Restore these assets separately on
another machine. Images are not bundled or relicensed by this repository.

Install from a Plasma session with `./install/kde-wallpapers.sh`.
Requires Arch packages `python-pyqt6`, `plasma-workspace`, `qt6-tools`,
`glib2`, `kconfig` and `kservice` (already present on this machine).
`--files-only` prepares launchers without registering session shortcuts;
run the normal installer inside KDE afterwards. Rerunning converges on the same
files and bindings and refuses unrelated launchers or occupied shortcuts.
No root access or desktop restart is required.

| Action | Shortcut |
| --- | --- |
| Open thumbnail picker | Meta+Alt+W |
| Apply next wallpaper | Meta+Alt+PgDown |
| Apply previous wallpaper | Meta+Alt+PgUp |

Meta is the Windows-logo key. Search **Wallpapers** in the KDE start menu too.
Picker Previous/Next buttons browse previews; **Apply wallpaper** (or a double
click) applies the selection. Global next/previous shortcuts apply immediately,
wrap around the collection and operate on all active screens. Images use
preserve-aspect crop; the prepared 2560×1080 images fit this ultrawide exactly.
The picker uses the system's normal Qt style and window decoration.

CLI: `kde-wallpaper pick|next|previous|current|restore`.
Wallpaper changes use KDE's `plasma-apply-wallpaperimage` and verify via Plasma's
DBus scripting API. Runtime state is locked and stored under
`${XDG_STATE_HOME:-~/.local/state}/dotfiles/kde-wallpapers/`. Before the first
application, `original.json` saves each active desktop's wallpaper plugin and
image settings. **Restore original** / `kde-wallpaper restore` restores these
wallpaper settings only; other plugins' existing settings are retained in KDE.
If the desktop containment layout changes, automatic restore refuses to guess.
Keep this backup until the original animated wallpaper is no longer needed.

Remove launchers and shortcut registration with
`./install/kde-wallpapers.sh --remove`; restore first if desired. Removal keeps
wallpaper files and the original-state backup. This component does not set
accent colours, app themes, browser defaults, panel configuration or Hyprland
settings. Runtime actions refuse non-KDE sessions.

Assembly reference: [envy-vain/plasma-themer](https://github.com/envy-vain/plasma-themer),
MIT, inspected at `9864a9330f5a636aaedfc545b00e77f06ea2c7dc`.
This implementation uses its picker/collection/next–previous interaction idea
and KDE's native APIs; no upstream source was vendored. The full upstream
themer also changes other applications and login settings, so it is not run here.
