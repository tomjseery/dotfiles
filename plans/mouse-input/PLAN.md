# Generic middle-click and native browser input

## Authority and ownership

User now authorises repairing middle-click tab-close/link-open/autoscroll and
organising the shared mouse module. Must work generically for every browser on
KDE and Hyprland, including future installations, with Windows-style click
for native browser autoscroll. No browser-name pass-through whitelist. Preserve
appearance, app data, sessions and existing fallback scrolling for apps needing it.

Canonical plan: `/home/tommy/projects/dotfiles.worktrees/Fix-GenericMiddleClick/plans/mouse-input/PLAN.md`.
Worktree: `/home/tommy/projects/dotfiles.worktrees/Fix-GenericMiddleClick`.
Branch: Fix/GenericMiddleClick, based on fetched origin/main 5625f55. Existing
KDE appearance checkout stays intact because installed wrappers/icons use it.
This promotes the deferred mouse requirement from plans/kde-desktop/PLAN.md;
that document retains historical appearance decisions, this file owns the repair.
No publication or live-desktop restart is authorised. Root actions use pkexec.

## Diagnosis and design

midscroll 1.15 runs in TOGGLE_MODE=true and consumes MMB unless the pointer's
class is blacklisted. The generated blacklist lists Chromium apps but omits
Firefox. The old session helper is KWin-only and polls every 0.5s, introducing
stale-pointer and Hyprland gaps. Browser names cannot solve that architectural
failure. Ordinary input must pass by default, including when helpers fail.

Implement a small wrapper around packaged midscroll: native/pass-through by
default, with explicit fallback-app opt-ins for unsupported applications. On
MMB press, request the actual pointer target over the authenticated existing
socket before permitting fallback. No response, stale/ambiguous response,
unknown backend/application, inactive session or disconnected helper means
native MMB. Keep upstream device-grab/mirror, scroll curve and overlay drawing.
Use separate KDE and Hyprland target adapters under core/mouse. Preserve native
browser semantics; any Gecko native-autoscroll preference belongs to engine
configuration, not an input-routing exception or browser list.

Current phase L4: specified wrapper/adapters, meaningful input-event regression
coverage, isolated browser checks, installation and user physical-button check.
No model switch claimed. Repository has no engineering runtime; use standalone
plan-execution, local commits and native review. Do not modify unrelated agent
standards or the completed appearance modules.

## Current evidence

- Implemented the native-default wrapper, fresh target query, exact fallback
  policy and KDE/Hyprland adapters. Moved installer, native app integration and
  cursor source under core/mouse, retaining thin public installer commands.
- Installed on KDE: both services active, root daemon grabbing the physical
  mouse, KDE target queries complete around 6–9ms. Original config backed up.
- User confirmed real-device MMB tab-close and link-open both work.
- Initial Gecko defaults were loaded too early and overwritten, leaving native
  autoscroll disabled. Fixed the application preferences path and verified in
  a fresh Firefox profile: preferences true/false/false, middle-link creates a
  tab, middle-tab closes it, and middle-page opens the native autoscroll popup.
  The open user browser needs its Use autoscrolling checkbox enabled or a
  restart to load defaults; user confirmation is pending. No tabs were closed.
- 13 mouse regression tests, 6 Hyprland composition tests and 3 installer tests
  pass. Bash syntax and diff whitespace pass. ShellCheck is unavailable.
- Hyprland startup patch now imports the instance signature and restarts the
  shared helper. The installed managed startup line was updated narrowly with
  a separate backup; physical Hyprland input has not been checked.
- Installer failure exposed a stale Thunderbird stylesheet path left by the
  earlier appearance split. Removed that styling write from the behaviour
  installer; appearance continues to have its existing theme owner.

## Next Steps

1. Confirm autoscroll in the user's already-open Firefox after enabling its
   checkbox; keep native tab/link clicks working.
2. Full native review found a swallowed-click edge after active fallback; fixed
   with fresh queries on stopping presses and two regression tests. Run incremental
   review of the fix and deploy the final daemon.
3. Record final verification and tested limits; no publication is authorised.

Review phase: L4, specified bounded correctness/security review. Host model
control is unavailable; no model switch is claimed.

## Acceptance

- MMB tab-close and link/YouTube-thumbnail new-tab retain browser-native events.
- Single-click native autoscroll works where supported; fallback opt-ins retain
  click-to-toggle scrolling. No per-browser input exception required.
- Unknown targets/helper failures preserve MMB; no stale class grants fallback.
- KDE and Hyprland adapters implement the same shared policy; no desktop restart.
- All mouse-owned source/configuration has one owner under core/mouse; public
  commands remain thin wrappers. Repeat installation converges safely.
