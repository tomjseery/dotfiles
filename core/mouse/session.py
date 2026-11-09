#!/usr/bin/env python3
"""Session-side target queries and the packaged transparent autoscroll indicator."""
import importlib.machinery
import importlib.util
import os
import socket
import threading
import time


def backend():
    desktop = os.environ.get('XDG_CURRENT_DESKTOP', '').casefold().split(':')
    if 'hyprland' in desktop:
        from backends import hyprland
        return hyprland
    if 'kde' in desktop:
        from backends import kde
        return kde
    return None


def load_overlay():
    loader = importlib.machinery.SourceFileLoader('dotfiles_midscroll_overlay', '/usr/bin/midscroll-overlay')
    spec = importlib.util.spec_from_loader(loader.name, loader)
    overlay = importlib.util.module_from_spec(spec)
    loader.exec_module(overlay)
    return overlay


def watch_socket(overlay, target_backend, drawing):
    def target():
        value = (target_backend.pointer_target() if target_backend else '') or ''
        return ''.join(c for c in value if c.isprintable())[:256] or '-'

    while True:
        stop = threading.Event()
        try:
            if not overlay.socket_is_trustworthy():
                raise OSError('State socket is not trusted')
            with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
                connection.connect(overlay.SOCK_PATH)
                lock = threading.Lock()

                def send(line):
                    with lock:
                        connection.sendall((line + '\n').encode('utf-8'))

                send('router 1')

                def heartbeat():
                    while not stop.is_set():
                        try:
                            send('focus ' + target())
                        except OSError:
                            return
                        stop.wait(.5)

                threading.Thread(target=heartbeat, daemon=True).start()
                for line in connection.makefile('r'):
                    text = line.strip()
                    if text.startswith('query '):
                        token = text[6:]
                        if len(token) == 16 and all(c in '0123456789abcdef' for c in token):
                            send('route ' + token + ' ' + target())
                    elif drawing is not None:
                        overlay.GLib.idle_add(overlay.handle_line, drawing, text)
        except (OSError, ValueError):
            pass
        finally:
            stop.set()
        if drawing is not None:
            overlay.GLib.idle_add(drawing.set_active, False)
        time.sleep(2)


def main():
    selected = backend()
    overlay = load_overlay()
    overlay.watch_socket = lambda drawing: watch_socket(overlay, selected, drawing)
    if selected and hasattr(selected, 'compositor_cursor_loaded') and selected.compositor_cursor_loaded():
        watch_socket(overlay, selected, None)
    else:
        overlay.main()


if __name__ == '__main__':
    main()
