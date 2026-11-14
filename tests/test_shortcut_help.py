"""Behaviour checks for optional shortcut help, using disposable user homes."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
INSTALL = ROOT / "components/shortcut-help/install.py"


def invoke(home: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-B", str(INSTALL), "--home", str(home), *arguments],
        capture_output=True,
        text=True,
        check=False,
    )


def snapshot(home: Path) -> dict[Path, bytes]:
    return {
        path.relative_to(home): path.read_bytes()
        for path in home.rglob("*")
        if path.is_file()
    }


def test_missing_choices_are_off_without_creating_user_files(tmp_path: Path) -> None:
    result = invoke(tmp_path, "--print-selection")
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == json.loads(
        (ROOT / "config.json").read_text(encoding="utf-8")
    )
    assert snapshot(tmp_path) == {}


@pytest.mark.parametrize(
    "document",
    [
        {"schema_version": 2},
        {"schema_version": True},
        {"schema_version": 1, "features": {"shortcut_guide": "false"}},
        {"schema_version": 1, "features": {"shortcut_guide": None}},
        {"schema_version": 1, "features": {"unknown": False}},
        {"schema_version": 1, "features": {"typo": True}},
    ],
)
def test_invalid_choices_refused_before_writes(
    tmp_path: Path, document: dict[str, object]
) -> None:
    profile = tmp_path / "profile.json"
    profile.write_text(json.dumps(document), encoding="utf-8")
    before = snapshot(tmp_path)
    result = invoke(tmp_path, "--features", str(profile), "--apply", "selection")
    assert result.returncode != 0
    assert snapshot(tmp_path) == before


def test_missing_explicit_profile_does_not_replace_saved_choice(tmp_path: Path) -> None:
    saved = tmp_path / ".config/dotfiles/features.json"
    saved.parent.mkdir(parents=True)
    saved.write_text(
        '{"schema_version":1,"features":{"shortcut_guide":true}}', encoding="utf-8"
    )
    before = snapshot(tmp_path)
    result = invoke(
        tmp_path, "--features", str(tmp_path / "missing.json"), "--apply", "selection"
    )
    assert result.returncode != 0
    assert "does not exist" in result.stderr
    assert snapshot(tmp_path) == before


@pytest.fixture(scope="module")
def reconstructed(tmp_path_factory: pytest.TempPathFactory) -> Path:
    path = tmp_path_factory.mktemp("shortcut-reconstruction")
    caches = {
        "base": Path.home() / ".cache/dotfiles/end-4",
        "shell": Path.home() / ".cache/dotfiles/end4-pC",
    }
    if not all((cache / ".git").is_dir() for cache in caches.values()):
        pytest.skip("Pinned upstream caches unavailable")
    code = (
        "import runpy; from pathlib import Path, PosixPath; module=runpy.run_path("
        + repr(str(ROOT / "desktops/hyprland/prepare.py"))
        + "); module['reconstruct'](Path("
        + repr(str(path / "runtime"))
        + "),Path("
        + repr(str(path / "home"))
        + "),"
        + repr(caches)
        + ")"
    )
    result = subprocess.run(
        [sys.executable, "-B", "-c", code], check=False, capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr
    return path / "runtime"


def test_hyprland_enable_disable_and_dry_run_preserve_user_state(
    tmp_path: Path, reconstructed: Path
) -> None:
    runtime = tmp_path / ".local/share/dotfiles/end4-pc-trial"
    shutil.copytree(reconstructed, runtime, symlinks=True)
    cfg = runtime / "config/illogical-impulse/config.json"
    cfg.write_text('{"my_custom_preference":true}', encoding="utf-8")
    original = cfg.read_bytes()
    before = snapshot(tmp_path)
    preview = invoke(tmp_path, "--apply", "hyprland", "--hyprland", "on", "--dry-run")
    assert preview.returncode == 0, preview.stderr
    assert snapshot(tmp_path) == before
    enabled = invoke(tmp_path, "--apply", "hyprland", "--hyprland", "on")
    assert enabled.returncode == 0, enabled.stderr
    shell = runtime / "config/quickshell/ii"
    assert (shell / "modules/ii/shortcutGuide/ShortcutGuide.qml").is_file()
    assert "ShortcutGuide {}" in (shell / "shell.qml").read_text(encoding="utf-8")
    keybinds = runtime / "config/hypr/hyprland/keybinds.lua"
    assert "quickshell:cheatsheetToggle" in keybinds.read_text(encoding="utf-8")
    stable = snapshot(tmp_path)
    assert invoke(tmp_path, "--apply", "hyprland").returncode == 0
    assert snapshot(tmp_path) == stable
    disabled = invoke(tmp_path, "--apply", "hyprland", "--hyprland", "off")
    assert disabled.returncode == 0, disabled.stderr
    assert "ShortcutGuide {}" not in (shell / "shell.qml").read_text(encoding="utf-8")
    assert not (shell / "modules/ii/shortcutGuide/ShortcutGuide.qml").exists()
    assert "quickshell:cheatsheetToggle" not in keybinds.read_text(encoding="utf-8")
    assert cfg.read_bytes() == original


def test_disabled_guide_preserves_customized_binding_definitions(
    tmp_path: Path, reconstructed: Path
) -> None:
    runtime = tmp_path / ".local/share/dotfiles/end4-pc-trial"
    shutil.copytree(reconstructed, runtime, symlinks=True)
    keybinds = runtime / "config/hypr/hyprland/keybinds.lua"
    original = keybinds.read_text(encoding="utf-8")
    customized = original.replace(
        'hl.bind("SUPER + SUPER_R", searchToggle, { release = true',
        'hl.bind("SUPER + SUPER_R", searchToggle, { release = false',
    )
    assert customized != original
    keybinds.write_text(customized, encoding="utf-8")
    result = invoke(tmp_path, "--hyprland", "off")
    assert result.returncode == 0, result.stderr
    assert keybinds.read_text(encoding="utf-8") == customized


def test_disabled_guide_preserves_custom_shell_layout(
    tmp_path: Path, reconstructed: Path
) -> None:
    runtime = tmp_path / ".local/share/dotfiles/end4-pc-trial"
    shutil.copytree(reconstructed, runtime, symlinks=True)
    bar = runtime / "config/quickshell/ii/modules/ii/bar/BarContent.qml"
    original = bar.read_text(encoding="utf-8")
    customized = original.replace(
        "filterLayout(Config.options.bar.layouts.rightLayout)",
        'filterLayout(Config.options.bar.layouts.rightLayout).filter(widget => widget !== "unused")',
    )
    assert customized != original
    bar.write_text(customized, encoding="utf-8")
    result = invoke(tmp_path, "--hyprland", "off")
    assert result.returncode == 0, result.stderr
    assert bar.read_text(encoding="utf-8") == customized


@pytest.mark.parametrize("dry_run", [False, True])
def test_partial_guide_refuses_deletion_with_dangling_component(
    tmp_path: Path, reconstructed: Path, dry_run: bool
) -> None:
    runtime = tmp_path / ".local/share/dotfiles/end4-pc-trial"
    shutil.copytree(reconstructed, runtime, symlinks=True)
    assert invoke(tmp_path, "--hyprland", "on").returncode == 0
    shell = runtime / "config/quickshell/ii/shell.qml"
    shell.write_text(
        shell.read_text(encoding="utf-8").replace(
            "import qs.modules.ii.shortcutGuide\n", ""
        ),
        encoding="utf-8",
    )
    bar = runtime / "config/quickshell/ii/modules/ii/bar/BarContent.qml"
    bar.write_text(
        bar.read_text(encoding="utf-8").replace(
            '.filter(name => name !== "shortcutGuideButton").concat(["shortcutGuideButton"])',
            "",
        ),
        encoding="utf-8",
    )
    before = snapshot(tmp_path)
    result = invoke(tmp_path, "--hyprland", "off", *(["--dry-run"] if dry_run else []))
    assert result.returncode != 0
    assert "conflict" in result.stderr
    assert snapshot(tmp_path) == before
