# Code review — Feature/KdeWallpaperSwitcher

**Review status:** `complete`
**Reviewed up to commit:** `9402b02987a1409f9382c0bed6330506ade121aa` `(2026-11-09)`
**Judgment:** `changes-requested`

## Review pass — 2026-11-09 — full

**Candidate base:** `48d643cba407e2c36cb75c4a805ea8fd3dc38c98`
**Candidate head:** `9402b02987a1409f9382c0bed6330506ade121aa`
**Candidate branch:** `Feature/KdeWallpaperSwitcher`
**Candidate scope:** `all`
**Candidate path-set:** `sha256:57f084fe3b18f8f9c6623a7e7f432442c99cadfc4e13299a1feeec91e77cdaf5` `(8 paths)`
**Candidate bundle:** `/tmp/review/hjYx6crlC32tBMHO3S34jk/Jw249J8LUvr-fAixfiOAzG/ZkfUJ8vKMIGCzhUFFGQUVE`
**Candidate bundle identity:** `sha256:124b514769169801b7fd82b78e59a3387cac8d389dd6595cc62488f5325717e3`
**Work-order path:** `reviews/Feature-KdeWallpaperSwitcher.md`
**Work-order mode:** `new`
**Pass judgment:** `changes-requested`

Native layer: `codex review --base 48d643cba407e2c36cb75c4a805ea8fd3dc38c98`.
Selected lens: native-general; no routed or security-sensitive paths.
Synchronization: base behind 0, candidate head unchanged.

### Findings

- [x] **KDE-1 — MEDIUM — native-general** — `desktops/kde/wallpapers/wallpapers.py:184`
  When the picker opens without an existing backup, applying the first wallpaper by double-click creates `original.json` but leaves **Restore original** disabled. Its enabled state is refreshed only by the Apply button's `clicked` signal, which double-click application bypasses. Update restore availability in the shared action handler so users can immediately undo either application path without reopening the picker.
  Disposition: refresh restore availability in the shared action handler; add a Qt signal regression test for double-click application without a prior backup.

