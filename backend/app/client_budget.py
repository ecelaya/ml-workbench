"""Fair use of the single training slot, per client and only in memory."""
from collections import deque
import ipaddress
import logging
import math
import time

from . import config


def client_key(scope) -> str | None:
    """Client address, or None when a proxy hides it: never blame everyone at once."""
    headers = dict(scope['headers'])
    trusted = headers.get(config.CLIENT_IP_HEADER.encode()) if config.CLIENT_IP_HEADER else None
    if trusted:
        address = trusted.decode('latin-1').strip()
    elif b'x-forwarded-for' in headers or not scope.get('client'):
        return None
    else:
        address = scope['client'][0]
    try:
        ip = ipaddress.ip_address(address)
    except ValueError:
        return address[:100]
    # One IPv6 user normally controls a whole /64.
    return str(ipaddress.ip_network((ip, 64), strict=False)) if ip.version == 6 else str(ip)


class ClientBudget:
    def __init__(self):
        self.jobs: dict[str, deque] = {}
        self._warned = False

    def wait_seconds(self, key) -> int:
        """Zero when the client may start a job; otherwise, seconds to wait."""
        if key is None:
            if not self._warned:
                self._warned = True
                logging.getLogger(__name__).warning('Client address unknown behind a proxy: set ML_CLIENT_IP_HEADER to enable per-client limits.')
            return 0
        now = time.monotonic()
        for known, jobs in list(self.jobs.items()):
            while jobs and now - jobs[0][0] >= config.CLIENT_WINDOW_SECONDS:
                jobs.popleft()
            if not jobs:
                del self.jobs[known]
        jobs = self.jobs.get(key, ())
        count, busy, wait = len(jobs), sum(seconds for _, seconds in jobs), 0
        for finished, seconds in jobs:
            if count < config.CLIENT_MAX_JOBS and busy < config.CLIENT_BUSY_SECONDS:
                break
            count, busy = count - 1, busy - seconds
            wait = max(1, math.ceil(finished + config.CLIENT_WINDOW_SECONDS - now))
        return wait

    def record(self, key, seconds):
        if key is not None:
            self.jobs.setdefault(key, deque()).append((time.monotonic(), seconds))


client_budget = ClientBudget()
