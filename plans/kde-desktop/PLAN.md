# KDE wallpaper switching and consistent desktop

## Authority and ownership

Canonical plan: `/home/tommy/projects/dotfiles.worktrees/Feature-KdeWallpaperSwitcher/plans/kde-desktop/PLAN.md`.
Repository: `/home/tommy/projects/dotfiles`.
Research assets and prior backups remain outside Git at
`/home/tommy/.local/state/dotfiles/trials/kde-theme-research/`.

Authorised and completed in this goal: the five-image ultrawide wallpaper
switcher with original-art backup, accepted clean Kitty setup, Konsole removal,
Firefox default/native KDE controls, clean transparent Plasma launcher icon,
Papirus appearance with purple Discord/Vesktop override, and now the transparent
upper-right desktop clock plus 48px desktop icons. Detailed decisions and
verification are retained in the sections below.

Execution checkout: `/home/tommy/projects/dotfiles.worktrees/Feature-KdeWallpaperSwitcher`.
Active branch: `Feature/KdeDesktopClock`, based on Papirus parent `1f3b862`.
Earlier local slices are preserved as recorded below; no publication or merge
is authorised by this task. Runtime state, native builds and large artwork stay
outside Git. Preserve unrelated live-linked configuration changes and other
active worktrees. Current clock implementation/review phase (lane L4) is complete.
No model switch is claimed. Side-shortcut cleanup and a slimmer panel remain
separate proposed next steps; mouse repair/reorganisation remains deferred.

## Context

Arch Linux, KDE Plasma 6.8.2, Wayland, 2560 × 1080 ultrawide at scale 1.
Installed plasma-desktop/workspace/KWin match the Arch repository versions
checked on 2026-11-09. The switcher and clock have since been tested live on this version.

The current direction is a user-chosen anime wallpaper collection with a picker
and next/previous actions, a stable readable desktop and restrained optional
matching accents. There is no purple requirement and no dominant fixed theme.
Retain the bottom taskbar, familiar window controls and the accepted Kitty
appearance. Tommy selects artwork before any generated side extensions.

Firefox is the default browser and its KDE-only native-titlebar integration
was visually accepted. The existing Klassy style/order remains the decoration
owner. The terminal remains on its accepted opaque clean configuration.

Global `/home/tommy/AGENTS.md` and repository `AGENTS.md` apply. Root operations
use pkexec. Preserve CLAUDE.md symlinks, unrelated work, running sessions and
browser data. No forced session restart was used for the clock.

## Next Steps

Work in baby steps. The clock and smaller desktop icons are complete.

1. Preserve the accepted wallpaper collection, original wallpaper backup,
   terminal, Firefox, launcher logo and icon choices.
2. Next proposed appearance step: decide which desktop shortcuts to retain and
   their left-side arrangement, then review a slimmer bottom panel. Do not
   remove shortcuts or pinned apps without the user's selection.
3. The all-browser middle-click repair and shared core/mouse reorganisation
   remain deferred; future acceptance must cover KDE and Hyprland.
4. Current code and review are committed locally. The installed icon/wrapper
   sources still use this retained checkout; do not remove it before integrating
   the slices and reapplying installers from the final checkout.

## Pickup

Research agent acknowledged this bounded task. Native terminal launch failed before opening; fallback in-session research agent owns only this folder. Current KDE appearance inspection started read-only.

## Research result

Completed read-only current-theme inspection, primary-source comparison and visual inspection of five public screenshots. Findings and direct preview links are in IDEAS.md. Recommended first comparisons: Nothing KDE for composed widgets/bottom dock, Mystical Blue for cool-blue app styling, Imperial Geass Noir for coordinated purple anime-inspired appearance and terminal profiles. Daemon2 and Bitpunk supplied as bolder cyberpunk alternatives. Exact local Plasma6.8.2 runtime compatibility remains untested. No live configuration, package, dotfiles or Hyprland edits were made. The native terminal launcher failed before creating a session; this bounded fallback research agent performed the work. Next action belongs to user: choose a visual direction before implementation is authorised.

## Delivery update from originating session
Native terminal launcher returned definite failure before opening (exit1,
base-agents → tj-agents marketplace name mismatch). No profile modification was
made. Fallback research agent completed IDEAS.md. User cancelled launcher repair
and requested a pasteable prompt; originating session supplied it. Future new
session should read existing ideas before repeating the search. No automatic
retry, settings migration or theme installation is authorised by this update.

## Current state — 2026-11-09
Tommy authorised and accepted the Kitty-only appearance changes after browser comparison: KDE-only Dracula palette, opaque image-free background, JetBrains Mono Medium for ordinary text and Bold for emphasis, original 12 pt size. Settings were reloaded, backed up, checked with Kitty’s parser, and committed in dotfiles. Hyprland parsed settings remained unchanged.

He separately authorised uninstalling Konsole: both native and system Flatpak copies are now absent; Kitty remains installed and is the configured KDE default terminal. Saved Konsole profiles/data were retained. Dolphin/Kate integrations that require Konsole are optional.

A generated extension of the Plastic Memories wallpaper was produced too early and rejected as a direction, not adopted. Current explicit correction: research online anime-girl choices and discuss them FIRST; user selects before further generation or desktop changes. Existing wallpaper and launcher remain unchanged. The new gallery contains five unedited originals from port19x/Wallpapers and dharmx/walls, with dimensions, source links, restrained-purple notes and possible launcher directions. No new wallpaper or launcher has been applied.

## Switcher research — current direction
User rejected the initial five-artwork gallery, requested browsing links, then removed the purple requirement. Latest preference is a wallpaper/theme switcher for a small personally chosen collection, with restrained styling rather than a dominant fixed theme.

Primary-source research identified:
- https://github.com/envy-vain/plasma-themer — MIT, Plasma 6 Wayland, keyboard-driven picker, per-theme background collections and next/previous commands. Inspected commit `9864a9330f5a636aaedfc545b00e77f06ea2c7dc`. Best assembly reference, but broad default targets include login screen, Firefox and many apps; even `themer bg` invokes login-screen and Firefox handlers. Do not run unmodified as wallpaper-only.
- https://github.com/Xzzz0/KDE-Wallpaper-Picker — small Python/PyQt6 carousel and category picker using plasma-apply-wallpaperimage. Inspected commit `07710a49d60b40a00f0676c4f06d0b2177f7b11b`. Author-specific hardcoded paths, global /tmp cache/socket, README claims MIT but no separate licence file in the tree. Needs adaptation and a licensing check before vendoring.
- https://github.com/avinashsingh192/PlasmaWall — two-file Python/PyQt6 project with image/video library, search/favourites and optional pywal. Inspected metadata/tree at `8aa753f26ead0ed3b5c83e6d723319bcba7ef7c0`. Very small project; no explicit licence detected. Suitable feature reference, not yet selected for installation.
- https://github.com/luisbocanegra/kde-material-you-colors — Plasma 6 colour generation with colourfulness/brightness control and app integration. Broader than needed if native accent extraction suffices.

KDE’s official Colors documentation confirms native accent extraction from wallpaper independently of the optional whole-scheme tint. Preferred restrained design uses a stable dark scheme and no whole-desktop recolouring. Screenshot of plasma-themer’s real picker saved under switcher-research/plasma-themer-picker.png. Nothing from these switcher projects was executed or installed. Exact local 6.8.2 compatibility remains untested.

## Firefox default and consistent window controls

### Observed state

- Native Firefox 159.0.1 is installed; a Flatpak Firefox also exists from earlier
  inspection. Resolve the running installation and intended desktop ID before
  switching defaults; do not pick a package blindly or remove either copy.
- `xdg-settings get default-web-browser` returns `google-chrome.desktop`.
- Live KDE General/BrowserApplication and
  `core/settings/kconfig/kdeglobals` both select `google-chrome.desktop`.
- KWin uses `org.kde.klassy`; controls are on the right with
  `ButtonsOnRight=IAX` and an empty left side. This is the existing decoration
  owner to retain, not a reason to replace the desktop theme.
- No live Firefox preference, default-browser or decoration change was made
  during this planning update.

### Planned behaviour and ownership

1. Make the selected Firefox installation the default for HTTP, HTTPS and HTML,
   as well as KDE's preferred browser. Preserve Chrome for explicit use and
   preserve bookmarks, profiles, extensions, accounts and sessions.
2. Persist the generic browser preference through the established dotfiles
   browser/KConfig/MIME owners. Add Firefox application integration in
   `core/app-configs/firefox/` if needed; avoid duplicating the same preference
   in several managed layers. Do not commit profile databases or credentials.
3. Keep one system decoration style in KWin. Prefer Firefox's supported native
   Title Bar integration so KWin draws the buttons. This normally adds a
   separate native titlebar above the tab strip; review this visual tradeoff
   before applying it to the real profile.
4. Test the official titlebar option/preference (`browser.tabs.inTitlebar=0`)
   and, for a KDE-only launch path where appropriate, the supported
   `MOZ_GTK_TITLEBAR_DECORATION=system` mechanism. Mozilla source recognises
   `system`, `client` and `none`. These are candidate mechanisms, not a claim
   that setting an environment variable alone has been verified on this host.
5. Do not write a shared Firefox profile preference that changes Hyprland's
   decoration behaviour. Keep the KDE-specific environment/launch integration
   under `desktops/kde/`; select the smallest supported mechanism that the
   disposable-profile experiment demonstrates works.
6. Avoid userChrome.css button replacements, duplicated icon sets, forced
   cross-session GTK overrides or broad window rules as the initial solution.
   A compositor cannot universally replace controls drawn inside arbitrary
   client applications. Inventory real exceptions and use supported native
   decoration settings where available, rather than promising a global switch
   that every program obeys.
7. Keep wallpaper switching independent of Firefox's default-browser and
   decoration preferences. Upstream plasma-themer's Firefox recolouring should
   not silently become another configuration owner.

### Acceptance checks

- HTTP/HTTPS/HTML and KDE preferred-browser queries resolve to the chosen
  Firefox desktop entry. A local test link opens that installation.
- Firefox, Kitty, Chrome and Dolphin use the same KDE button geometry, order
  and style when native decorations are enabled; check normal, maximised,
  snapped and fullscreen states, with no duplicated controls.
- Close/minimise/maximise and window dragging/snapping work normally. Firefox
  tabs and browser toolbar remain usable with the chosen titlebar arrangement.
- Reapplying dotfiles keeps the result without duplicate entries, resets or
  overwritten application data; a documented restore returns prior settings.
- Hyprland settings and behaviour remain unchanged. Any unsupported app is an
  explicit tested exception, not silently covered by a vague universal claim.

### Primary-source references

- Mozilla's supported Title Bar control:
  https://support.mozilla.org/en-US/kb/customize-firefox-controls-buttons-and-toolbars
- Mozilla GTK decoration selection implementation:
  https://github.com/mozilla-firefox/firefox/blob/main/widget/gtk/nsWindow.cpp
  (`GetSystemGtkWindowDecoration`).

### Current gate

Superseded by the separately authorised and accepted Firefox preview and active
implementation slice below. Default browser is now Firefox; running normal
Firefox processes need a normal close/relaunch to inherit native controls.

## Deferred idea: cleaner Catppuccin panel

Reference supplied by Tommy:
https://www.youtube.com/watch?v=ZyPSlm8D9ZQ
("Aesthetic & Productive: My KDE Plasma Desktop Workflow", Lau).

Tommy likes its calmer, more minimal appearance, especially the cleaner
taskbar. Keep Catppuccin as a possible base and borrow only selected details;
this is not a request to reproduce or install the complete setup. The actual
panel details have not been visually verified here. User explicitly deferred
this investigation and asked for baby steps. Do not change the panel now;
revisit this reference only when that small work item is selected.

### Verified video description and selected exclusions

Video description retrieved from YouTube's indexed result on 2026-11-09.
The tutorial covers Catppuccin (0:23), Tela icon theme (2:58), Catppuccin
wallpapers (5:25), Modern Clock widget (5:59), Inter desktop font (6:55),
JetBrains Mono Nerd Font for the terminal (7:45), and Fastfetch presets (8:50).
It describes a manual KDE customization walkthrough, not a named all-in-one
dotfiles installation. Its chapter list does not identify a panel replacement;
exact taskbar dimensions, spacing and widgets remain visually unverified.

User likes selected aspects and explicitly rejects the circular app icons.
Icon packs are now explicitly in scope: compare packs with ordinary app shapes
rather than forced circular containers. User subsequently chose Papirus (option 1). Accepted terminal appearance remains
unchanged. Panel/clock/font ideas are still research/proposals, not live-change
authorisation. Source: https://www.youtube.com/watch?v=ZyPSlm8D9ZQ

## Selected collection — 2026-11-09

Tommy explicitly selected the following five Alpha Coders images and asked to
make them ultrawide. This originally authorised downloading the originals and generating
side extensions. The later switcher approval is recorded in Authority above;
panel/browser/launcher appearance changes remain outside that approval.

| Source ID | Title | Artist credited by source |
| --- | --- | --- |
| [1359466](https://wall.alphacoders.com/big.php?i=1359466) | Skybound Serenity | robokoboto |
| [1407458](https://wall.alphacoders.com/big.php?i=1407458) | Hatsune Miku Glitch | hwancat |
| [1358147](https://wall.alphacoders.com/big.php?i=1358147) | Anime Girl in Blue | robokoboto |
| [1384235](https://wall.alphacoders.com/big.php?i=1384235) | Aesthetic Gaming Lofi | patrika |
| [1314137](https://wall.alphacoders.com/big.php?i=1314137) | Serene Anime Girl at Train Station | 葛城ナコモ |

Files stay outside Git in `/home/tommy/Pictures/Wallpapers/selected/`:
- `originals/`: unmodified source downloads.
- `ultrawide/`: five AI side extensions, exported and dimension-checked at 2560 × 1080.
- `collection.json`: titles, source URLs, credited artists, original/generated file paths and SHA-256 checksums.
- `SOURCES.md` and `PROMPTS.md`: attribution and generation notes.
- `index.html`: local review gallery with Original/Ultrawide comparison and full-size image links; it does not apply wallpapers.

The third selection was thought to be saved already. Exact-byte and approximate
visual checks in Pictures/Downloads found no matching prior copy. All originals
were therefore retained in the curated collection; nothing pre-existing was
removed. The train-station artwork is nearly square and required substantially
more side extension than the other four. Generated subjects and scenes were
visually checked; originals remain available for comparison. No live desktop,
Firefox, launcher or Hyprland configuration was changed by this preparation.

## Switcher implementation checkpoint

Implemented the KDE-only PyQt6 picker, portable five-image manifest, locked
next/previous commands, original-wallpaper restore, separate installer and
three desktop launchers. Artwork remains outside Git. Shortcuts use
Meta+Alt+W / Meta+Alt+PgDown / Meta+Alt+PgUp; KWin already owns the arrow-key
variants, which were preserved. Installer rejects unrelated occupied shortcuts.

Validation on Plasma 6.8.2: eight focused tests passed; Qt offscreen render
visually inspected with all five thumbnails, preview navigation verified not
to apply; shell syntax and diff whitespace passed. Live installer rerun passed.
All five wallpapers applied/read back correctly through KDE; registered next
and previous actions invoked through KGlobalAccel cycled and wrapped correctly.
Original animated wallpaper restored and its plugin/settings readback matched
the starting snapshot. Physical keypress delivery has not been simulated.
No panel/browser/terminal/Hyprland settings were edited by this component.
Native review found one first-use UI defect: double-click Apply did not enable
Restore until reopening. Fixed the shared action handler and added a Qt signal
regression test. Nine focused tests pass; incremental review follows.
User requested explicit preservation of the existing wallpaper: copied both
England animated WebM and still PNG, their original-plugin snapshot and video
settings to `~/Pictures/Wallpapers/backups/england-before-switcher-2026-11-09/`.
Both copied assets match originals by SHA-256; originals remain untouched.

## Completion — wallpaper switcher

The authorised switcher step is complete, installed, and the picker was opened
through its real KGlobalAccel action. Native full review found KDE-1; fixed in
`c187f5b`, followed by a clean native incremental review and parent synthesis.
Canonical review: `reviews/Feature-KdeWallpaperSwitcher.md`. Nine focused tests
passed, including the first-use double-click restore regression. Both original
artwork backup checksums passed. The original wallpaper was restored after live
cycling tests; no further wallpaper change was made by the agent afterwards.
The picker is ready for Tommy's selection. Firefox and panel ideas remain
deferred. Commits remain local on the isolated dependent branch; no push or
merge was performed. The installed wrapper points into this checkout, so keep
it until the component is integrated and the installer rerun from its final
checkout. Plugin review helpers were available and used despite the absence of
a repository-local engineering runtime.

## Active slice — Firefox native KDE integration

User selected Firefox default and matching window buttons, accepted the separate
preview, and explicitly requested permanent dotfiles KDE configuration.
Branch `Feature/KdeFirefoxIntegration` starts at wallpaper parent `9641ab5`;
reuse its clean checkout to keep the one canonical plan without another writer.
Investigation L3 complete; implementation/review L4: bounded session-aware
launcher plus core browser defaults. No model switch is claimed. No browser
profile preferences/CSS or Hyprland files are edited.

Native Arch Firefox is running. Tested `MOZ_GTK_TITLEBAR_DECORATION=none` in a
separate disposable profile, without changing browser.tabs.inTitlebar. It makes
Firefox report custom GTK decorations unavailable so KWin draws the titlebar.
KWin read-only geometry confirmed a 28px native titlebar on the preview versus
zero frame/client offset on the existing instance. User visually accepted it.
This replaces the earlier candidate mechanism (`system` plus a profile pref).
KDE’s Klassy style/order are already permanently owned by
`themes/current/settings/kconfig/kwinrc` and `themes/current/files/.config/klassyrc`.
Retain these single owners; do not duplicate icon files or add window rules.

The generated user Firefox desktop entry calls a wrapper that sets the
environment override only for KDE, forwards all arguments and runs native
Firefox. Existing Firefox processes require a normal restart to inherit it;
do not terminate the user's running session automatically.

Firefox validation: three component tests and three existing installer tests
passed, including repeat installation, MIME merge/restore preservation, session
scoping and argument forwarding. Bash syntax and desktop-file validation passed. Shellcheck is not installed;
that optional check was unavailable. Installed twice successfully; xdg-settings get/check and all
four xdg-mime queries now return firefox.desktop, as does KDE BrowserApplication.
The generated launcher uses `/usr/bin/env` followed by its quoted absolute path
so both paths containing spaces and xdg-utils' simple executable lookup work.
No browser process was stopped; the user's accepted preview remains separate.
Native review found two recovery defects: full KDE entry-point ordering backed
up defaults after the merge, and restore read the upstream Firefox desktop entry.
Both fixed with focused regression coverage. Four component tests and the
existing three installer tests pass. Incremental native review completed without new findings; parent synthesis agrees.

## Completion — Firefox configuration

Firefox is the verified default browser. HTTP, HTTPS, HTML and XHTML resolve to
firefox.desktop; KDE BrowserApplication and xdg-settings agree. The default
handler opened the local preview page successfully. The accepted native-titlebar
launcher and permanent settings are installed and committed. Live Klassy styling
was byte-compared with its existing saved dotfiles source and matches.
Four Firefox component tests, three existing installer tests, Bash syntax and
desktop-file validation pass. Shellcheck is unavailable. Review FF-1/FF-2 fixed
and the incremental review is clean; see
`reviews/Feature-KdeFirefoxIntegration.md`.

Remaining runtime transition: the user's already-running normal Firefox process
retains its previous environment. Close all regular Firefox windows and reopen
from its start-menu/taskbar entry when convenient to inherit native buttons.
No forced termination, active-profile edit or browser-data migration was made.
The separate preview already demonstrated the user-approved result.

No remote publication or merge was performed. Active branch is
Feature/KdeFirefoxIntegration, based on wallpaper parent 9641ab5; both remain
local. Installed source paths use the retained checkout at
`/home/tommy/projects/dotfiles.worktrees/Feature-KdeWallpaperSwitcher`.
Start-menu icon and cleaner panel remain unselected future work.

## Rejected application — start-menu icon

User selected the dots-and-arrow Plasma icon from their screenshot and said
“yep do that”. Applied only Kickoff widget 238's icon on bottom panel 237.
Uses `file:///usr/share/icons/breeze-dark/places/32/start-here-kde.svg` so the
installed Colloid theme cannot substitute its coloured logo. This is a native
Breeze SVG supplied by Plasma, not a new custom raster icon or menu replacement.
Saved the same single-key change in the established theme panel configuration;
previous anime icon asset remains untouched. Previous panel settings backed up
outside Git in research `launcher-before-plasma-icon.json`.

Lane L5: small specified configuration edit with live readback. Plasma scripting
API confirmed the icon; parsed before/after panel configurations were identical
except that one icon key. No panel geometry, widgets, wallpaper, terminal or
Hyprland settings changed. No new tests needed for this reversible icon edit.
Active local slice: Feature/KdeLauncherIcon, based on Firefox completion c367178,
reusing the retained checkout. No publication or merge. Cleaner taskbar remains
a deferred separate choice.

User rejected the applied icon as different from their screenshot. Restored the
previous anime launcher icon live and in the saved panel source. Readback
confirmed restoration. The prior “completion” claim is withdrawn; matching the
actual supplied artwork remains open. The mistake was an unverified visual
identification, not a request for a different launcher. Compare rendered artwork
against the screenshot before proposing another live application.

## Rejected correction — screenshot crop

User reiterated that they want the exact screenshot icon, not a guessed theme
substitute. Copied the supplied 23×20 PNG without modification into the existing
theme Stow package at `.local/share/icons/custom/plasma-launcher-reference.png`.
The source and installed asset match the supplied file byte for byte. Applied
that unique PNG to Kickoff widget 238 and saved the same icon path in the panel
source. Plasma readback confirms the exact PNG path. Original anime asset remains
untouched. No fullscreen or taskbar-visibility action is needed from the user.

## Corrected implementation — clean transparent Plasma logo

User clarified that the screenshot is a visual reference; the desired asset is
a clean transparent PNG of that logo. The previous screenshot-as-icon attempt
was wrong and is removed from both the theme package and live icon path.
Found official KDE artwork at
https://kde.org/stuff/clipart/logo/plasma-logo-monochrome.svg (monochrome Plasma
logo; symbolic launcher name commonly start-here-kde-symbolic). Preserved that
vector shape, recoloured it to saved theme text #cdd6f4, and exported directly
with Qt SVG to a 256×256 transparent PNG. Stored editable SVG, PNG and source
notes under the existing theme Stow package's `.local/share/icons/custom/`.
Verified the PNG alpha channel, transparent corners/background and foreground
colour; visually inspected the clean rendered artwork before application.
Applied the uniquely named plasma-launcher-monochrome.png; Plasma readback
confirmed its exact path. Only the launcher icon changed. No fullscreen action
or new selection is required from the user.

## Selected desktop composition — Papirus and centered apps

User chose Papirus from the real upstream icon comparison and requested central
taskbar icons. The broader requested direction includes a transparent desktop
clock/date, left-side desktop shortcuts and a calmer bottom panel. Preview at
`~/.local/state/dotfiles/trials/kde-theme-research/desktop-composition/index.html`
uses the current Skybound Serenity wallpaper, actual Papirus/Tela/Fluent icon
samples and an explicitly illustrative HTML layout. Rendered and inspected via
a separate headless Firefox profile. No icon sample installer was executed.

Current bounded live step: install and apply Papirus-Dark, persist the existing
centered launcher/task group and retain the right-hand tray/clock. Panel 237
already reports centered alignment, floating mode and expanding spacers 261/262
on either side of Kickoff+taskmanager; retain these saved native choices.
Do not bulk-restore the saved panel file over unrelated live changes. Clock and
shortcut arrangement remain a next component for selection/testing. Modern
reClock advertises Plasma 6 support, but exact local compatibility is untested.
Arch's official papirus-icon-theme package was installed via pkexec. Active local
slice Feature/KdePapirusIcons starts at icon parent da03734, reusing the same
checkout and plan. Implementation lane L4; no model switch claimed.

## Deferred defect — Firefox middle-click, both desktops

User reports middle-click no longer closes Firefox tabs, while Chrome still
works. User explicitly deferred repair ("eventually"). This is a shared mouse/app
integration task under core/, with both KDE and Hyprland acceptance coverage;
do not apply a KDE-only workaround or change it during appearance work.
Diagnosis is not yet established. Check routing/pass-through, browser-native
settings and event delivery before attributing the cause. Acceptance: MMB closes
Firefox tabs and opens links in new tabs, intended autoscroll still works, and
Chrome/terminal mouse behaviour remains intact on both sessions.

MMB scope correction: user explicitly requires every browser, including future
installations, on both KDE and Hyprland. The shared mouse layer must preserve
normal MMB delivery generically. Browsers supporting native MMB tab-close and
link-open should retain those actions without requiring a new per-browser
workaround. Do not claim support for behaviours a browser itself lacks. Firefox
and Chrome are known regression cases, not the full scope of the repair.

Papirus step verification: installed official package 20260801-1, applied
Papirus-Dark twice through the new narrow installer and verified live KConfig
readback. The previous Colloid theme name is backed up. Existing centered panel
alignment and two expanding spacers remain saved; no bulk panel restore or
changes to pinned apps, window controls, wallpaper, terminal or Hyprland styling.
Preview updated to show the launcher/app group centered with the tray on the
right. Bash syntax, dry-run and diff whitespace checks passed; shellcheck is
unavailable. Desktop clock and side shortcuts remain next-step proposals.

## Shared mouse ownership requirement

User wants all mouse functionality generic and separated into one mouse module.
`core/mouse/` already exists. Inventory found generic config there, KWin cursor
and pointer routing there, installer logic in core/configs/bin, and browser/app
mouse manifests and settings in core/app-configs. The deferred repair should
consolidate mouse-owned source/configuration under core/mouse with a shared
engine/policy, app integration where genuinely required and separate KDE and
Hyprland adapters. Keep browser-native MMB actions generic; adapters should
provide desktop capabilities, not duplicate policy or require browser whitelists
for ordinary MMB delivery. Preserve thin existing public installer/command entry
points where needed. Current working behaviour must survive a source move.
No mouse runtime/configuration refactor has been applied during appearance work;
repair/reorganisation remains explicitly deferred by the user's "eventually".

Papirus review found a fresh-machine dependency gap. Added --packages-only to
the narrow icon installer and included it in the documented new-machine setup
before theme application; it works without a running KDE session. Existing
normal application remains KDE-only. Syntax/dry-run and no-session package-only
checks pass; installed icon source and centered panel remain unchanged.

Papirus step completion: native full review's dependency finding fixed and the
incremental native review is clean. Canonical artifact:
`reviews/Feature-KdePapirusIcons.md`. Live default browser remains Firefox and
live icon theme is Papirus-Dark. No mouse behaviour was modified. The shared
mouse reorganisation/repair requirements above are recorded for the deferred
work, not implemented or verified cross-desktop yet.

## Vesktop icon correction — standard purple Discord

User requests replacing Papirus Vesktop's rainbow application icon with the
standard purple Discord icon. Added the tiny KDE-selected Papirus-Dark-Discord
overlay: inherits Papirus-Dark, maps vesktop.svg and discord.svg to the installed
Papirus Discord artwork (#5865f2, the normal Discord blurple colour). All other
icons remain inherited. This uses the pack's real artwork; no invented drawing,
screenshot crop, system-file edit or Discord application-data change.
Updated the existing icon installer to link the owned user overlay safely and
refuse unrelated existing directories. Live refresh uses KDE's icon-change signal.

Discord icon verification: applied profile twice successfully. Qt's real icon
loader resolves Vesktop to the installed Discord SVG, pixel-identical at
24/32/48/64/128px. Rendered icon visually inspected; no rainbow artwork remains
in that resolution path. No-session --packages-only mode registers the local
overlay while leaving live kdeglobals byte-identical, so the documented fresh
theme setup can resolve the selected icon profile. Bash syntax and diff checks
passed. The custom Plasma launcher icon is independent and remains unchanged.

Vesktop icon step complete: official Papirus Discord artwork is selected via
the tiny Papirus-Dark-Discord KDE icon overlay. Native incremental review found
no actionable regressions; repeated isolated package-only installs also passed.
The correction and its verification are committed locally on the existing
Papirus appearance branch. Other app icons, session data, launcher logo and
Hyprland configuration remain unchanged by this step.

## Active step — desktop clock and smaller desktop icons

User approved the preview-style upper-right transparent clock/day/date and
separately requested smaller desktop icons. Scope: Modern reClock 3.2.0, 24-hour
large time, day above/date below, normal existing Noto Sans font, no background
box; reduce native Folder View iconSize from default 3 (64px) to 2 (48px).
Clock is KDE-only. Keep panel, side-shortcut arrangement, wallpaper, terminal,
mouse and Hyprland unchanged. Active branch Feature/KdeDesktopClock, based on
Papirus parent 1f3b862, same retained checkout. Implementation lane L4: specified
preset and pinned upstream component with native build/API verification.

Modern reClock's release .plasmoid requires a separate native QML plugin despite
the README saying it is bundled. Built the pinned source against installed Qt
6.12 and verified its QML ClockModel loads in an isolated offscreen engine.
Archives stay in cache, with committed URLs/SHA-256 pins. Native module installs
through pkexec; no upstream broad installer or Plasma restart is run. Native
Plasma addWidget(name,x,y,width,height) supports initial placement; the old
widget.geometry setter is a no-op in Plasma 6, so it is intentionally avoided.
Reapplication finds the owned widget and preserves its position without duplicates.

Clock/icon-size verification: pinned backend built and loaded with installed
Qt 6.12, then installed through graphical polkit approval; widget package added
with kpackagetool6. Live Plasma 6.8.2 clock rendered at x=2000,y=112,400×224 on
2560×1080, with NoBackground and day/time/date. Actual desktop screenshot inspected
after temporarily minimising visible windows and restoring their exact IDs and
active window. Removed the upstream time-character decoration to keep plain HH:mm.
Desktop icons reduced from default 64px to 48px and persisted in the saved profile.
Five focused tests pass: checksum rejection, foreign-version preflight, owned
widget idempotence/position, unmanaged-clock refusal, and restore preservation.
Live restore returned icon size to the original value and removed only our
clock; two reapplications produced exactly one clock (new ID 264). No clock
QML/module launch errors appeared in the filtered journal. Native review pending.

## Completion — desktop clock and smaller icons

Clock is live and verified in the upper-right with a transparent background,
plain 24-hour HH:mm, day above and date below. Actual final desktop screenshot
visually inspected: `~/.local/state/dotfiles/trials/kde-theme-research/desktop-clock-applied.png`.
Desktop icons are 48px. All temporarily minimised windows were restored after
capturing the actual desktop. No panel, shortcut files, wallpaper, terminal,
mouse or Hyprland settings were changed by this step.
Native review is clean; canonical artifact `reviews/Feature-KdeDesktopClock.md`.
The five new clock tests and three existing installation tests passed; native
review additionally ran all 18 focused KDE tests. Shell syntax passed; optional
shellcheck is not installed. Source/preset, pinned component installer and
restore mode are committed locally. This authorised step is complete.
