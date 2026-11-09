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

## Current recovery state

The first native-default deployment broke real fallback autoscroll. The user
confirmed tab/link clicks worked, then reported MMB autoscroll failed everywhere.
At 20:53 the original packaged daemon ExecStart, previous /etc/midscroll.conf,
and original user pointer helper/drop-in were restored. Both services are active.
The new native Gecko application defaults remain installed, but do not replace
an already-running browser's preferences. Managed Hyprland's one startup line
was updated earlier; no compositor restart occurred.

Root cause now reproduced: KWin's cursor drawing effect is a passive socket
subscriber. The new query waited for every connected client, including that
nonreplying subscriber, so every fallback query timed out. Uncommitted repair
adds explicit routing-helper registration and excludes passive subscribers.
A real Unix-socket check using the actual KDE target backend plus a passive
subscriber returned kitty three times and granted fallback. This isolated check
never grabbed input or changed the active daemon. 15 unit tests pass.

Incremental native review also found a tick race: clearing the routing policy
while awaiting a stopping-click decision lets the tick reset the existing toggle,
turning a stop into a new start. The uncommitted repair pauses tick emission while
the query is pending, retaining state until the decision. A regression test
executes a tick inside that pending window.

## Fresh-context direction (user correction)

The user rejects the rushed workaround-driven process and explicitly requests
injecting tj-agents standards, considering shell standards, updating AGENTS.md
and restarting in fresh context. This supersedes continuing to deploy this
candidate. The current monkey-patch implementation is diagnostic evidence, not
an approved foundation. Preserve the restored live runtime and existing user
preferences while reassessing the simplest upstream-supported design.

Standards side workstream owns only:
/home/tommy/projects/tj-agents/core/.worktrees/DesktopIntegrationStandards/plans/desktop-integration-standards/PLAN.md
A machine:handoff-codex launch has been invoked once for that owner. It audits
and repairs evidenced generic standards gaps, including whether shell conventions
need their own stack owner. Do not race its writes or install its unpublished
changes into the normal profile. The user's original CLAUDE.md symlink preference
remains authoritative.

## Next Steps

1. Acknowledge fresh ownership in this plan. Read repository/global instructions
   and inspect the actual installed packages, services and profiles read-only.
   Verify that packaged daemon + original helper/config remain active. Do not
   redeploy this branch's experimental mouse implementation.
2. Adopt tj-agents standards for this project using its supported capability
   lock/catalog and repository configuration workflow. Preview first, preserve
   unrelated settings, verify loading/enforcement separately from generated files.
   Read the standards side-workstream plan for its current evidence and source
   ownership; coordinate through artifacts, not overlapping edits. Existing
   package instructions alone did not prevent this mistake; do not claim
   injection fixes the architecture by itself.
3. Update the appropriate dotfiles AGENTS.md with local ownership and concrete
   test/install boundaries; reuse generic rules from their standards owner.
   Evaluate shell/Bash coverage with the standards workstream rather than
   inventing duplicate prose. Preserve sibling CLAUDE.md symlinks.
4. Reassess the mouse design from first principles: prefer supported upstream
   settings/APIs or a small upstream contribution over monkey-patching packaged
   private internals. Compare alternatives and explain the tradeoff plainly to
   Tommy before more live changes. Preserve native browser MMB actions and
   Windows-style autoscroll across KDE/Hyprland. Avoid app-name routing lists.
5. Implement only after design/verification justify the approach, using isolated
   production-shaped tests including passive drawing clients, actual socket IPC,
   ticker concurrency and missing helpers. Verify native autoscroll, fallback,
   tab-close and link-open together before claiming success. Keep rollback ready.
   Physical Hyprland input remains unverified. No publication of dotfiles is
   authorised; standards source repair has its separately recorded authority.

Handoff lane L3: bounded uncertain architecture/standards adoption investigation.
The successor must re-route implementation and review when reached. The current
owner stops writes before launching exactly one fresh dotfiles session.

## Acceptance

- MMB tab-close and link/YouTube-thumbnail new-tab retain browser-native events.
- Single-click native autoscroll works where supported; fallback opt-ins retain
  click-to-toggle scrolling. No per-browser input exception required.
- Unknown targets/helper failures preserve MMB; no stale class grants fallback.
- KDE and Hyprland adapters implement the same shared policy; no desktop restart.
- All mouse-owned source/configuration has one owner under core/mouse; public
  commands remain thin wrappers. Repeat installation converges safely.

## Transfer checkpoint — 2026-11-09

User clarifies tj-agents' larger refactor is WIP; established Python/Rust/etc
standards are good. Adopt those stable owners without completing or installing
the WIP refactor. Shell standards are an assessment/proposal, not justification
for a broad new framework.

Installed terminal launcher failed definitively before launch because configured
marketplace base-agents now resolves to tj-agents. No terminal successor was
opened by that attempt; do not retry it or change the normal profile to force it.
Native fresh task fallback submitted the separate standards owner as task
01a1c21b-b70e-73a2-b59b-ea59c17cb38a. Submission is not acknowledgement.

Fresh dotfiles successor: inspect this isolated evidence checkout, but start any
replacement implementation from a clean current base in an appropriate checkout
rather than preserving the failed abstraction by default. Commit 29a9481 contains
experimental passive-peer/tick-race repairs and this recovery direction; none
of that commit's runtime code is deployed. The local canonical review remains
changes-requested at e0b4af3 with unreviewed repairs, deliberately not approved.
Preserve it as evidence, not a gate already passed.

Actual live rollback verified with systemctl: midscroll ExecStart is
/usr/bin/python3 /usr/bin/midscroll; overlay ExecStart is
/home/tommy/.local/bin/midscroll-pointer-overlay containing the original helper.
Both are active. The original BLACKLIST is restored, so the original browser
routing defect may still exist. Do not claim the mouse issue is complete.
The new Gecko application preference files remain installed; no Firefox sessions
were restarted. Two settings tabs were opened; no user tabs were closed.

The current owner releases all dotfiles writes after the native fresh task is
submitted. The fallback task inherits /home/tommy as workspace; verify exact
worktree attachment before repository edits and do not represent per-command
working directories as native host retargeting. First acknowledge pickup here,
then execute Next Steps. No more live mouse changes in this predecessor.
