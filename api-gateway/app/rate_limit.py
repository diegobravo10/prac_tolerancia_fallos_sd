import time
from collections import deque

class SlidingWindowRPS:
    def __init__(self, rps: int):
        self.rps = rps
        self.window = 1.0
        self.events = deque()

    def allow(self) -> bool:
        now = time.time()
        while self.events and (now - self.events[0]) > self.window:
            self.events.popleft()
        if len(self.events) >= self.rps:
            return False
        self.events.append(now)
        return True
