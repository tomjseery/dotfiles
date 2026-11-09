# Desktop clock and icon size

`./install/kde-clock.sh` installs the pinned Modern reClock 3.2.0, adds one
transparent day/time/date widget to each active KDE desktop and sets desktop
icons to 48px (Folder View index 2, down from the 64px default).
The existing Noto Sans font is used with a large 24-hour time display.
`preset.json` owns the style and initial upper-right placement. Reapplying
updates the owned widget and preserves its position without adding duplicates.
The saved theme panel/desktop snapshot also records the smaller icon size.

The component is KDE-only and leaves panel contents, shortcut files, wallpaper,
terminal, browser, mouse and Hyprland settings alone. It does not reapply the
whole saved desktop configuration inside the running session.

Requires Arch's `cmake`, `gcc`, `make`, `pkgconf`, `qt6-base`, `qt6-declarative`,
`fontconfig`, `zlib`, `kpackage` and `plasma-workspace`. These were already
installed here. The source/archive URLs and SHA-256 hashes are in `source.json`;
downloads and build outputs stay in `${XDG_CACHE_HOME:-~/.cache}/dotfiles/kde-clock/`.
The QML backend is built against the machine's installed Qt rather than using
the release's prebuilt native library. Its two files are installed atomically
under `/usr/lib/qt6/qml/org/kde/plasma/private/modernreclock/` using pkexec.
The user widget package is installed using kpackagetool6. No upstream install
script or automatic Plasma restart is run.

Modes:

- `--install-only`: prepare the native module and widget without changing desktop layout.
- `--apply-only`: reapply the preset with the widget/module already installed.
- `--restore`: remove only this component's marked clock widget and restore the original icon size.

The original desktop icon sizes and widget identities are backed up outside Git
in `${XDG_STATE_HOME:-~/.local/state}/dotfiles/kde-clock/original.json`. Restore
retains the installed package, native module and all unrelated widgets. Existing
independently configured instances of the same clock are refused, not adopted.

After restoring external theme assets and logging into KDE on a new machine,
run `./install/kde-clock.sh` to apply this desktop component. If a later offline
full-theme restore removes the widget, rerun this narrow installer afterwards.
After a Qt upgrade, rerun the installer to rebuild the backend; the running
Plasma process will use the rebuilt native module after the next normal login.

Verified on Plasma 6.8.2 / Qt 6.12: native module load, transparent live render,
clock placement at the upper-right on 2560×1080, 48px desktop icons, repeat
application and restore/reapply. Native scripting creation uses
`addWidget(name,x,y,width,height)`; the older `widget.geometry` setter is a no-op
in Plasma 6 and is not used to position the widget.

Upstream: https://github.com/YoannDev90/KDE-Modern-reClock (GPLv3).
Pinned release: https://github.com/YoannDev90/KDE-Modern-reClock/releases/tag/v3.2.0
