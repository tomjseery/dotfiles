#!/usr/bin/env bash
set -euo pipefail
repo_root=$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/.." && pwd)
dry_run=false
feature_args=()
while (( $# )); do
    case "$1" in
        --dry-run) dry_run=true; shift ;;
        --features)
            if (( $# < 2 )); then printf 'Missing --features path.\n' >&2; exit 2; fi
            feature_args+=(--features "$2"); shift 2 ;;
        *) printf 'Usage: %s [--dry-run] [--features FILE]\n' "$0" >&2; exit 2 ;;
    esac
done
# Guide components reuse the existing shell; no optional package is needed.
selection=$(python3 -B "$repo_root/components/shortcut-help/install.py" --print-selection "${feature_args[@]}")
mapfile -t packages < "$repo_root/desktops/hyprland/packages.txt"
packages+=("$(python3 "$repo_root/themes/shared/icons/apply.py" --package)")
if "$dry_run"; then
    printf 'Help & shortcuts selection: %s\n' "$selection"
    printf 'Would install Arch packages through graphical approval:\n'
    printf '  %s\n' "${packages[@]}"
    exit 0
fi
exec pkexec pacman -S --needed --noconfirm "${packages[@]}"
