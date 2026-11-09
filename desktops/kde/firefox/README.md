# Firefox with native KDE window controls

`./install/kde-firefox.sh` makes native Arch Firefox the default for HTTP,
HTTPS, HTML and XHTML and installs its session-aware launcher. The regular
`./install/kde.sh` also reapplies it; `--dry-run` previews the operation.
Requires the installed native `firefox` package, `kservice` and
`desktop-file-utils`. No browser profile, CSS or root installation is involved.

The generated `~/.local/share/applications/firefox.desktop` retains the installed
Arch entry's translations, URL field codes and private/new-window actions.
It calls `~/.local/bin/dotfiles-firefox`, which sets
`MOZ_GTK_TITLEBAR_DECORATION=none` **only in KDE** and forwards arguments to native
Firefox. This disables Firefox's custom GTK decoration capability, allowing
KWin to draw the native titlebar above the tabs. Despite the environment value's
name, the verified result here is a decorated window, not a borderless one.
Other desktop sessions receive no decoration environment change from this wrapper.

Firefox's existing process needs a normal restart to inherit the launch setting.
Do not kill the running browser or edit its active profile. Launching another
window while the old process runs will usually reuse that old process.
Direct `/usr/bin/firefox` calls bypass the desktop launcher integration.

Window controls have one existing source: KDE's Klassy decoration and button
order in `themes/current/settings/kconfig/kwinrc`, with style details in
`themes/current/files/.config/klassyrc`. Reapply the current appearance with
`install/theme.sh` to restore those saved choices. No duplicate icon sets,
CSS button patches or forced KWin window rules are added. Apps using native
KDE decoration inherit those buttons; other apps with their own controls need
supported integration individually.

Core owns the browser choice in `core/settings/kconfig/kdeglobals` and the
four MIME defaults in `core/settings/kconfig/mimeapps.list`. The settings merger
preserves unrelated MIME associations and preferences. Core/theme reapplication
therefore retains Firefox as the default. Native decoration integration belongs
under this KDE module. Regenerate the desktop entry by rerunning the installer
following an upstream desktop-entry change.

Initial defaults are backed up outside Git under
`${XDG_STATE_HOME:-~/.local/state}/dotfiles/kde-firefox/original/`.
`./install/kde-firefox.sh --restore` restores only the owned browser defaults
and removes this component's launcher and user desktop entry. It keeps other
subsequent preference/association changes. The repo still declares Firefox;
change that declaration too if you intend a permanent rollback.

Verified on Plasma 6.8.2 Wayland: disposable native Firefox profile showed a
28px native frame/titlebar; user visually accepted the matching buttons.
No shared browser preference was changed, preserving Hyprland's profile styling.

References: [Mozilla titlebar customisation](https://support.mozilla.org/en-US/kb/customize-firefox-controls-buttons-and-toolbars),
[GTK decoration selection](https://github.com/mozilla-firefox/firefox/blob/main/widget/gtk/nsWindow.cpp),
[GTK decoration capability](https://github.com/mozilla-firefox/firefox/blob/main/widget/gtk/nsLookAndFeel.cpp).
