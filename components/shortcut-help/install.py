#!/usr/bin/env python3
"""Select and install optional shortcut help without replacing desktop preferences."""

import argparse
import json
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from features import Selection


@dataclass(frozen=True, slots=True)
class Change:
    path: Path
    content: bytes | None


BIND = 'hl.bind("SUPER + Slash", hl.dsp.global("quickshell:cheatsheetToggle"), { description = "Shell: Toggle shortcut guide" })\n'


def patch_shell(shell: Path, patch: Path, enabled: bool) -> None:
    direction = [] if enabled else ["--reverse"]
    command = [
        "patch",
        "--batch",
        "--forward",
        "--no-backup-if-mismatch",
        "-p1",
        "-d",
        str(shell),
        "-i",
        str(patch),
    ]
    result = subprocess.run(
        [*command, *direction, "--dry-run"], check=False, capture_output=True, text=True
    )
    if result.returncode:
        opposite = ["--reverse"] if enabled else []
        already = subprocess.run(
            [*command, *opposite, "--dry-run"],
            check=False,
            capture_output=True,
            text=True,
        )
        if already.returncode:
            raise ValueError(
                "Shortcut Guide patch conflicts with local shell changes: "
                + result.stdout[-1500:]
            )
        return
    subprocess.run([*command, *direction], check=True, stdout=subprocess.DEVNULL)


def guide_hooks_installed(shell: Path) -> bool:
    return "shortcutguide" in (shell / "shell.qml").read_text(
        encoding="utf-8"
    ).lower() or "shortcutGuideButton" in (
        shell / "modules/ii/bar/BarContent.qml"
    ).read_text(encoding="utf-8")


def stage_hyprland(runtime: Path, repo: Path, enabled: bool) -> None:
    source = repo / "desktops/hyprland/shortcut-help"
    shell = runtime / "config/quickshell/ii"
    if enabled:
        patch_shell(runtime / "config", source / "descriptions.patch", True)
    if enabled or guide_hooks_installed(shell):
        patch_shell(shell, source / "guide.patch", enabled)
    manifest = json.loads((source / "files.json").read_text(encoding="utf-8"))
    for relative, origin in manifest.items():
        target = shell / relative
        if (
            target.exists()
            and b"Managed by dotfiles shortcut help" not in target.read_bytes()[:200]
        ):
            raise ValueError(f"Refusing unrelated Shortcut Guide file: {target}")
        if enabled:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source / origin, target)
        elif target.exists():
            target.unlink()
    keybinds = runtime / "config/hypr/hyprland/keybinds.lua"
    lines = keybinds.read_text(encoding="utf-8").splitlines(keepends=True)
    # The upstream guide-only shortcut is owned by this feature, not by the
    # application/workspace mappings around it.
    lines = [line for line in lines if "quickshell:cheatsheetToggle" not in line]
    if enabled:
        lines.append(BIND)
    keybinds.write_text("".join(lines), encoding="utf-8")


def hyprland_changes(
    runtime: Path, repo: Path, enabled: bool, dry_run: bool = False
) -> list[Change]:
    if not (runtime / "config/quickshell/ii/shell.qml").is_file():
        if enabled:
            raise ValueError(
                "Install Hyprland first with install/hyprland.sh --shortcut-guide"
            )
        return []
    if dry_run:
        source = repo / "desktops/hyprland/shortcut-help"
        shell = runtime / "config/quickshell/ii"
        patch = source / "guide.patch"
        reverse = ["--reverse"] if not enabled else []
        command = [
            "patch",
            "--batch",
            "--forward",
            "-p1",
            "-d",
            str(shell),
            "-i",
            str(patch),
            "--dry-run",
        ]
        applies = False
        if enabled or guide_hooks_installed(shell):
            applies = (
                subprocess.run(
                    [*command, *reverse], check=False, capture_output=True
                ).returncode
                == 0
            )
            if not applies:
                opposite = [] if not enabled else ["--reverse"]
                if subprocess.run(
                    [*command, *opposite], check=False, capture_output=True
                ).returncode:
                    raise ValueError(
                        "Shortcut Guide patch conflicts with local shell changes"
                    )
        changes = []
        if enabled:
            descriptions = source / "descriptions.patch"
            describe_command = [
                "patch",
                "--batch",
                "--forward",
                "-p1",
                "-d",
                str(runtime / "config"),
                "-i",
                str(descriptions),
                "--dry-run",
            ]
            if (
                subprocess.run(
                    describe_command, check=False, capture_output=True
                ).returncode
                == 0
            ):
                changes.append(
                    Change(runtime / "config/hypr/hyprland/keybinds.lua", b"")
                )
            elif subprocess.run(
                [*describe_command, "--reverse"], check=False, capture_output=True
            ).returncode:
                raise ValueError(
                    "Shortcut descriptions conflict with local Hyprland changes"
                )
        if applies:
            for line in patch.read_text(encoding="utf-8").splitlines():
                if line.startswith("+++ b/"):
                    changes.append(Change(shell / line[6:], b""))
        manifest = json.loads((source / "files.json").read_text(encoding="utf-8"))
        for relative, origin in manifest.items():
            target = shell / relative
            if (
                target.exists()
                and b"Managed by dotfiles shortcut help"
                not in target.read_bytes()[:200]
            ):
                raise ValueError(f"Refusing unrelated Shortcut Guide file: {target}")
            content = (source / origin).read_bytes() if enabled else None
            if content != (target.read_bytes() if target.exists() else None):
                changes.append(Change(target, content))
        keybinds = runtime / "config/hypr/hyprland/keybinds.lua"
        original = keybinds.read_text(encoding="utf-8")
        content = "".join(
            line
            for line in original.splitlines(keepends=True)
            if "quickshell:cheatsheetToggle" not in line
        )
        if enabled:
            content += BIND
        if content != original:
            changes.append(Change(keybinds, content.encode()))
        return changes
    # Stage only the source configuration, never credentials, palettes or state.
    with tempfile.TemporaryDirectory(prefix="shortcut-help-") as temporary:
        staged = Path(temporary)
        shutil.copytree(
            runtime / "config/quickshell/ii",
            staged / "config/quickshell/ii",
            symlinks=True,
        )
        keybinds = Path("config/hypr/hyprland/keybinds.lua")
        (staged / keybinds).parent.mkdir(parents=True)
        shutil.copy2(runtime / keybinds, staged / keybinds)
        stage_hyprland(staged, repo, enabled)
        originals = {
            path.relative_to(runtime)
            for path in (runtime / "config/quickshell/ii").rglob("*")
            if path.is_file() and not path.is_symlink()
        }
        generated = {
            path.relative_to(staged)
            for path in (staged / "config/quickshell/ii").rglob("*")
            if path.is_file() and not path.is_symlink()
        }
        changes = []
        for relative in sorted(originals | generated | {keybinds}):
            before = runtime / relative
            after = staged / relative
            content = after.read_bytes() if after.is_file() else None
            if content != (before.read_bytes() if before.is_file() else None):
                changes.append(Change(before, content))
        return changes


def apply_changes(changes: list[Change], home: Path) -> None:
    if not changes:
        return
    backup_root = home / ".local/state/dotfiles/shortcut-help/backups"
    backup_root.mkdir(parents=True, exist_ok=True)
    backup = Path(tempfile.mkdtemp(prefix="before-install-", dir=backup_root))
    originals = {}
    for index, change in enumerate(changes):
        original = change.path.read_bytes() if change.path.exists() else None
        originals[change.path] = original
        if original is not None:
            (backup / str(index)).write_bytes(original)
    (backup / "paths.json").write_text(
        json.dumps([str(change.path) for change in changes], indent=2), encoding="utf-8"
    )
    try:
        for change in changes:
            if change.content is None:
                change.path.unlink(missing_ok=True)
            else:
                change.path.parent.mkdir(parents=True, exist_ok=True)
                change.path.write_bytes(change.content)
    except OSError:
        for path, original in originals.items():
            if original is None:
                path.unlink(missing_ok=True)
            else:
                path.write_bytes(original)
        raise
    print(f"Previous files backed up to {backup}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", type=Path, default=Path.home())
    parser.add_argument(
        "--features", type=Path, help="Read choices from this JSON profile"
    )
    parser.add_argument("--hyprland", choices=["on", "off"])
    parser.add_argument(
        "--apply", choices=["all", "hyprland", "selection"], default="all"
    )
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--configs-only",
        action="store_true",
        help="Configuration only (this installer never installs packages)",
    )
    parser.add_argument("--print-selection", action="store_true")
    parser.add_argument("--stage-runtime", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[2]
    # The scoped desktop overrides XDG_CONFIG_HOME for its own shell files.
    # Installation choices belong to the user's dotfiles profile outside it.
    config = args.home / ".config"
    canonical = config / "dotfiles/features.json"
    if args.features is not None and not args.features.is_file():
        raise ValueError(f"Requested feature profile does not exist: {args.features}")
    selected = Selection.read(
        args.features or (canonical if canonical.exists() else repo / "config.json")
    )
    selected = Selection(
        *[
            value == "on" if value is not None else previous
            for value, previous in [
                (args.hyprland, selected.hyprland_guide),
            ]
        ]
    )
    if args.print_selection:
        print(json.dumps(selected.document()))
        return
    if args.stage_runtime:
        if args.dry_run:
            raise ValueError("--stage-runtime cannot be combined with --dry-run")
        stage_hyprland(args.stage_runtime, repo, bool(selected.hyprland_guide))
        return
    changes = []
    if args.apply in {"all", "hyprland"}:
        changes.extend(
            hyprland_changes(
                args.home / ".local/share/dotfiles/end4-pc-trial",
                repo,
                bool(selected.hyprland_guide),
                args.dry_run,
            )
        )
    # Save exactly the resolved choices, including explicitly disabled options.
    if (canonical.exists() or args.features or args.hyprland is not None) and (
        not canonical.exists() or canonical.read_bytes() != selected.encoded()
    ):
        changes.append(Change(canonical, selected.encoded()))
    for change in changes:
        print(
            f"{'Would remove' if change.content is None else 'Would update'} {change.path}"
        )
    if not args.dry_run:
        apply_changes(changes, args.home)
        print("Shortcut help installed; no desktop or editor session restarted.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        raise SystemExit(f"Shortcut help: {error}") from error
