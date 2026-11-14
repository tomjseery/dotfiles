#!/usr/bin/env bash
set -euo pipefail
repo_root=$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/.." && pwd)
if [[ $EUID -eq 0 ]]; then
    printf 'Run as your desktop user.\n' >&2
    exit 2
fi
exec python3 -B "$repo_root/components/shortcut-help/install.py" "$@"
