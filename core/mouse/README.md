# Mouse behaviour

Run `./install/mouse.sh` from the repository root. `--dry-run` prints the
configuration without changing files or services. Root changes use a graphical
polkit prompt; the desktop and existing browser tabs stay running.

Middle-click is native by default for **every application**: browsers receive
the ordinary button press/release for tab-close and opening links in new tabs.
There is no browser-name exception list. Apps with native autoscroll use their
own indicator and scrolling implementation.

`policy.json` explicitly opts unsupported apps into packaged midscroll's
click-to-toggle fallback. The session helper queries the application under the
pointer on each new middle press. KDE uses KWin via kdotool; Hyprland uses its
IPC geometry/workspace data. Missing, slow, disconnected or ambiguous targets
leave the click native. Overlapping Hyprland windows deliberately do not grant
fallback. Heartbeats expire any stale fallback permission.

## Native autoscroll

`apps/chromium/` configures the upstream `middleclick-autoscroll` integration,
which discovers supported Chromium/Electron applications and watches new installs.
`apps/gecko-defaults.py` discovers native packaged Gecko installations by their
engine files and installs application defaults enabling autoscroll and disabling
middle-click paste. GRE defaults load too early and are overwritten by the
application, so these belong in the application's `defaults/preferences/`.
Existing user preferences take precedence. Reopen apps to load new defaults;
an already-open Gecko browser can enable **Use autoscrolling** in its settings
without closing tabs. Rerun the installer after adding another native Gecko app.
Sandboxed apps may need their own native autoscroll setting.

Thunderbird intentionally uses the explicit fallback for message-list scrolling;
its small AutoConfig disables native autoscroll to avoid competing handlers.
This is an application preference, separate from default input routing.

## Session integration and recovery

`daemon.py` wraps packaged midscroll 1.15, retaining its input mirroring and
authenticated local socket. Root-owned runtime copies live in
`/usr/local/lib/dotfiles-mouse`; session copies in `~/.local/lib/dotfiles-mouse`.
The shared user service starts with the graphical session. Managed Hyprland
startup imports its display/instance environment and restarts that same helper.

On Plasma Wayland, `backends/kwin-scroll-cursor/` supplies the fallback cursor;
other sessions use the packaged transparent indicator. The pacman hook rebuilds
the effect after KWin upgrades. Updates activate at the next login; installation
does not unload the live effect. To disable it on the next login, run
`core/mouse/backends/kwin-scroll-cursor/install --disable`.

The first installation saves the previous midscroll configuration in
`/var/lib/dotfiles-mouse/before-native-default/`. The installer removes obsolete
input-remapper autoload mappings and xmousepasteblock to avoid competing MMB
handlers. Ordinary wheel scrolling remains mirrored by upstream midscroll.

## Verification

`python3 -m unittest discover -s tests -p test_mouse_routing.py -v`
tests native-default policy, stale/missing helpers, pointer adapters, and balanced
button events through the real packaged midscroll pump. No real input is injected.
Actual tab-close/link-open/autoscroll should also be checked in a browser; input
routing and browser autoscroll preferences are separate requirements.
