# Code review — Feature/KdeFirefoxIntegration

**Review status:** `complete`
**Reviewed up to commit:** `80d534b7e6c572ba7bb639cf528b68176ebd5141` `(2026-11-09)`
**Judgment:** `approved`

## Review pass — 2026-11-09 — full

**Candidate base:** `9641ab54307aa00c39969fcdc0a69da43915ba29`
**Candidate head:** `33b44b655f5a435d69bfbe852b690b5d52947727`
**Candidate branch:** `Feature/KdeFirefoxIntegration`
**Candidate scope:** `all`
**Candidate path-set:** `sha256:bc15002b5f2443ec8cf707a312a8bfff63b6f171c19ba8ef69f4288dd038b856` `(11 paths)`
**Candidate bundle:** `/tmp/review/hjYx6crlC32tBMHO3S34jk/kwmZrdwikeRbYKQDleoHlA/9Dqc6tEbKf230L4C4H7FHm`
**Candidate bundle identity:** `sha256:9d1209fdbb6495718e6d2f821abc6534c36d584457cd519ac93370ddf3602fc8`
**Work-order path:** `reviews/Feature-KdeFirefoxIntegration.md`
**Work-order mode:** `new`
**Pass judgment:** `changes-requested`

Selected lens: native-general; no routed or security-sensitive paths.
Native layer: codex review against frozen wallpaper-parent base.

### Findings

- [x] **FF-1 — MEDIUM — native-general** — `install/kde.sh:14`
  On a first installation through `install/kde.sh`, the preceding settings merge already replaces the browser and MIME defaults with Firefox before the Firefox installer captures its backup. Consequently, `--restore` restores Firefox rather than the original browser. Capture the owned defaults before the core merge; the current tests exercise only the standalone installer and miss this ordering.
  Fix: run the component installer before core merges. Add a full KDE-entry-point test that restores the original browser afterward.

- [x] **FF-2 — MEDIUM — native-general** — `desktops/kde/firefox/install.py:61`
  If Firefox has been uninstalled, or an upgrade changes its Exec commands, `--restore` fails here before reaching the restoration branch. This prevents recovery of the saved browser defaults and removal of the generated launcher precisely when the integration may no longer work. Read and validate the upstream desktop entry only when installing, not when restoring.
  Fix: avoid reading the upstream entry in restore mode. Test restoration with an unavailable upstream desktop entry.


## Review pass — 2026-11-09 — incremental

**Candidate base:** `33b44b655f5a435d69bfbe852b690b5d52947727`
**Candidate head:** `80d534b7e6c572ba7bb639cf528b68176ebd5141`
**Candidate branch:** `Feature/KdeFirefoxIntegration`
**Candidate scope:** `all`
**Candidate path-set:** `sha256:bae00d9bc823767b541be9ac536d34aa2c1f3f0673934bdb6188b624fa52d614` `(5 paths)`
**Candidate bundle:** `/tmp/review/hjYx6crlC32tBMHO3S34jk/_1EANWbeCuB0pHeqAOHI_B/Fi53PUwoJ3ZPfLUXyh1HOv`
**Candidate bundle identity:** `sha256:ee312873509c492c0f4e0613b4ddd2087fe8e292eb9299de8783f0803970a380`
**Work-order path:** `reviews/Feature-KdeFirefoxIntegration.md`
**Work-order mode:** `append`
**Pass judgment:** `approved`

### Findings

No new findings. Native incremental review confirmed both recovery fixes and four passing Firefox tests. Parent synthesis verified original finding dispositions and the narrowly scoped fix.
