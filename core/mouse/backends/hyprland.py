"""Hyprland pointer-target adapter with conservative overlap handling."""
import json
import os
import subprocess


def target_from_snapshot(pointer, clients, monitors):
    visible_workspaces = set()
    for monitor in monitors:
        for key in ['activeWorkspace', 'specialWorkspace']:
            workspace = monitor.get(key, {}).get('id')
            if workspace is not None and workspace != 0:
                visible_workspaces.add(workspace)
    x, y = pointer['x'], pointer['y']
    candidates = []
    for client in clients:
        if not client.get('mapped', True) or client.get('hidden', False):
            continue
        if client.get('workspace', {}).get('id') not in visible_workspaces:
            continue
        left, top = client['at']
        width, height = client['size']
        if left <= x < left + width and top <= y < top + height:
            candidates.append(client)
    # Never infer the top window from keyboard focus. Ambiguity stays native.
    return candidates[0].get('class', '') if len(candidates) == 1 else ''


def pointer_target():
    environment = dict(os.environ)
    if not environment.get('HYPRLAND_INSTANCE_SIGNATURE'):
        try:
            result = subprocess.run(['hyprctl', 'instances', '-j'], capture_output=True, text=True, timeout=.045)
            instances = json.loads(result.stdout)
            matches = [i for i in instances if i.get('wl_socket') == environment.get('WAYLAND_DISPLAY')]
            if len(matches) != 1:
                return ''
            environment['HYPRLAND_INSTANCE_SIGNATURE'] = matches[0]['instance']
        except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired):
            return ''
    def query(kind):
        result = subprocess.run(['hyprctl', '-j', kind], capture_output=True, text=True, timeout=.045, env=environment)
        if result.returncode:
            raise ValueError('Hyprland IPC unavailable')
        return json.loads(result.stdout)
    try:
        return target_from_snapshot(query('cursorpos'), query('clients'),
                                    query('monitors'))
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired):
        return ''
