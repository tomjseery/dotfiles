#!/usr/bin/env bash
set -euo pipefail
repo_root=$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/.." && pwd)
if [[ ${1-} == --dry-run && $# -eq 1 ]]; then
    printf 'Would install current icon dependencies and apply the saved KDE icon theme.\n'
    exit 0
fi
if (( $# )); then
    printf 'Usage: %s [--dry-run]\n' "$0" >&2
    exit 2
fi
case ":${XDG_CURRENT_DESKTOP-}:" in
    *:KDE:*) ;;
    *) printf 'Apply this icon profile from KDE Plasma.\n' >&2; exit 1 ;;
esac
icon_theme=$(kreadconfig6 --file "$repo_root/themes/current/settings/kconfig/kdeglobals" --group Icons --key Theme)
mapfile -t packages < "$repo_root/themes/current/official-packages.txt"
for package in "${packages[@]}"; do
    if ! pacman -Q "$package" >/dev/null 2>&1; then
        pkexec pacman -S --needed --noconfirm "$package"
    fi
done
if [[ ! -f /usr/share/icons/$icon_theme/index.theme ]]; then
    printf 'Saved icon theme is missing: %s\n' "$icon_theme" >&2
    exit 1
fi
state_dir=${XDG_STATE_HOME:-$HOME/.local/state}/dotfiles/kde-appearance
mkdir -p "$state_dir"
if [[ ! -f $state_dir/previous-icon-theme ]]; then
    kreadconfig6 --file kdeglobals --group Icons --key Theme > "$state_dir/previous-icon-theme"
fi
kwriteconfig6 --file kdeglobals --group Icons --key Theme "$icon_theme"
gdbus emit --session --object-path /KIconLoader --signal org.kde.KIconLoader.iconChanged 0
printf 'Applied KDE icon theme: %s\n' "$icon_theme"
