#!/usr/bin/env bash
set -euo pipefail
repo_root=$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/.." && pwd)
packages_only=false
dry_run=false
for argument in "$@"; do
    case "$argument" in
        --packages-only) packages_only=true ;;
        --dry-run) dry_run=true ;;
        *) printf 'Usage: %s [--packages-only] [--dry-run]\n' "$0" >&2; exit 2 ;;
    esac
done
if [[ $dry_run == true ]]; then
    printf 'Would install current icon dependencies; apply the saved theme unless --packages-only.\n'
    exit 0
fi
if [[ $packages_only == false ]]; then
    case ":${XDG_CURRENT_DESKTOP-}:" in
        *:KDE:*) ;;
        *) printf 'Apply this icon profile from KDE Plasma.\n' >&2; exit 1 ;;
    esac
fi
mapfile -t packages < "$repo_root/themes/current/official-packages.txt"
for package in "${packages[@]}"; do
    if ! pacman -Q "$package" >/dev/null 2>&1; then
        pkexec pacman -S --needed --noconfirm "$package"
    fi
done
icon_theme=$(kreadconfig6 --file "$repo_root/themes/current/settings/kconfig/kdeglobals" --group Icons --key Theme)
custom_theme="$repo_root/desktops/kde/appearance/icons/$icon_theme"
user_icons=${XDG_DATA_HOME:-$HOME/.local/share}/icons
if [[ -f $custom_theme/index.theme ]]; then
    target_theme="$user_icons/$icon_theme"
    if [[ -e $target_theme || -L $target_theme ]]; then
        if [[ ! -L $target_theme || $(readlink -f "$target_theme") != "$custom_theme" ]]; then
            printf 'Refusing unrelated icon theme: %s\n' "$target_theme" >&2
            exit 1
        fi
    else
        mkdir -p "$user_icons"
        ln -s "$custom_theme" "$target_theme"
    fi
fi
if [[ ! -f /usr/share/icons/$icon_theme/index.theme && ! -f $user_icons/$icon_theme/index.theme ]]; then
    printf 'Saved icon theme is missing: %s\n' "$icon_theme" >&2
    exit 1
fi
if [[ $packages_only == true ]]; then
    printf 'Current icon theme packages are installed.\n'
    exit 0
fi
state_dir=${XDG_STATE_HOME:-$HOME/.local/state}/dotfiles/kde-appearance
mkdir -p "$state_dir"
if [[ ! -f $state_dir/previous-icon-theme ]]; then
    kreadconfig6 --file kdeglobals --group Icons --key Theme > "$state_dir/previous-icon-theme"
fi
kwriteconfig6 --file kdeglobals --group Icons --key Theme "$icon_theme"
gdbus emit --session --object-path /KIconLoader --signal org.kde.KIconLoader.iconChanged 0
printf 'Applied KDE icon theme: %s\n' "$icon_theme"
