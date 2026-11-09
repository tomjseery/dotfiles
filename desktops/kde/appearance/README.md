# Current KDE icon appearance

`./install/kde-icons.sh` installs the official Arch packages declared in
`themes/current/official-packages.txt` when missing, then applies the icon theme
from the existing owner `themes/current/settings/kconfig/kdeglobals`.
`--packages-only` installs dependencies without needing a running KDE session;
the documented new-machine setup runs it before applying the saved theme.
`--dry-run` writes nothing. The current choice is Papirus-Dark. Missing packages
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
