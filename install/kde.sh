#!/usr/bin/env bash
set -euo pipefail
repo_root=$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/.." && pwd)
if [[ ${1-} == --system && $# -eq 1 ]]; then
    exec pkexec "$repo_root/desktops/kde/system-configs/sddm/install"
fi
source "$repo_root/install/common.bash"
stow_configs "$repo_root/core/configs" kde

if (( ${#dry_run[@]} )); then
    "$repo_root/install/kde-firefox.sh" --dry-run
else
    "$repo_root/install/kde-firefox.sh"
fi
python3 "$repo_root/scripts/apply-settings.py" "$repo_root/core/settings" --kind kconfig "${dry_run[@]}"
