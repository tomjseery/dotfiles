"""KWin pointer-target adapter; never substitute the keyboard-focused app."""
import subprocess


def pointer_target():
    try:
        result = subprocess.run(['kdotool', 'getmouselocation', 'getwindowclassname'],
                                capture_output=True, text=True, timeout=.18)
        lines = result.stdout.splitlines()
        return lines[-1].strip() if result.returncode == 0 and len(lines) >= 2 else ''
    except (OSError, subprocess.TimeoutExpired):
        return ''


def compositor_cursor_loaded():
    try:
        result = subprocess.run(['busctl', '--user', 'call', 'org.kde.KWin', '/Effects',
                                 'org.kde.kwin.Effects', 'isEffectLoaded', 's', 'midscrollcursor'],
                                capture_output=True, text=True, timeout=1)
        return result.returncode == 0 and result.stdout.strip() == 'b true'
    except (OSError, subprocess.TimeoutExpired):
        return False
