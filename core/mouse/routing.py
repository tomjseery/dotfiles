"""Native middle-click is the default; only fresh, explicit targets get fallback."""
import time
import re


class NativePolicy:
    def __init__(self, config, clock=time.monotonic):
        if config.get('default') != 'native':
            raise ValueError('Mouse routing must default to native input.')
        apps = config.get('fallback_apps')
        if not isinstance(apps, list) or any(not isinstance(x, str) or not re.fullmatch(r'[A-Za-z0-9_.-]+', x) for x in apps):
            raise ValueError('Fallback applications must be an explicit list of application IDs.')
        self.fallback = {x.casefold() for x in apps}
        self.timeout = config.get('query_timeout_seconds', .25)
        self.heartbeat_timeout = config.get('heartbeat_timeout_seconds', 1.5)
        if not 0 < self.timeout <= 1 or not self.timeout < self.heartbeat_timeout <= 10:
            raise ValueError('Invalid mouse routing timeouts.')
        self.clock = clock
        self.writer = None
        self.target = ''
        self.deadline = 0

    def reset(self):
        self.writer = None
        self.target = ''
        self.deadline = 0

    def grant(self, writer, target):
        target = target.strip().casefold()
        if target not in self.fallback:
            self.reset()
            return False
        self.writer, self.target = writer, target
        self.deadline = self.clock() + self.heartbeat_timeout
        return True

    def heartbeat(self, writer, target):
        if writer is self.writer:
            if target.strip().casefold() == self.target:
                self.deadline = self.clock() + self.heartbeat_timeout
            else:
                self.reset()

    def blocked(self, writers):
        return self.writer not in writers or self.clock() >= self.deadline
