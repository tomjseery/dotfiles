# Current KDE icon appearance

`./install/kde-icons.sh` installs the official Arch packages declared in
`themes/current/official-packages.txt` when missing, then applies the icon theme
from the existing owner `themes/current/settings/kconfig/kdeglobals`.
`--packages-only` installs dependencies and registers the local icon overlay
without selecting it or needing a running KDE session;
the documented new-machine setup runs it before applying the saved theme.
`--dry-run` writes nothing. The current choice is the Papirus-Dark-Discord overlay described below. Missing packages
use pkexec for graphical administrator approval; no root operation is needed
when they are already installed. KDE's icon-change signal refreshes running apps.

The prior icon theme name is saved outside Git under
`${XDG_STATE_HOME:-~/.local/state}/dotfiles/kde-appearance/previous-icon-theme`.
Restore that name using KDE's Icons settings if needed; the old icon pack is
retained. This module does not alter Hyprland icon styling, wallpaper, terminal,
window controls, pinned apps or panel contents.

The existing saved bottom panel has an expanding spacer on either side of its
launcher/task-manager group, with tray and clock to the right. Keep this native
centered arrangement instead of applying an entire replacement panel snapshot
inside a running session. Desktop clock and side shortcuts are separate work.

Papirus source: https://github.com/PapirusDevelopmentTeam/papirus-icon-theme
It is supplied by Arch's `papirus-icon-theme` package; icon source files are not
vendored here. The custom transparent Plasma launcher logo remains independent
of the application icon theme.

## Purple Discord icon for Vesktop

The current Papirus-Dark-Discord profile inherits Papirus-Dark and maps only
Vesktop's application icon to Papirus's standard Discord icon (Discord blurple).
The two icon aliases reference the installed Papirus SVG, so the icon stays
consistent with the pack and updates with its package. All other icons inherit
Papirus-Dark. Source: `desktops/kde/appearance/icons/Papirus-Dark-Discord/`.
The installer links this small overlay into the user icon directory, then
selects it in KDE; no system icon files or Discord accounts/settings are edited.
