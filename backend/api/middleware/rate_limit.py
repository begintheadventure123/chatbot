import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request


class InMemoryRateLimiter:
    def __init__(self):
        self.events: dict[str, deque[float]] = defaultdict(deque)

    async def check(self, request: Request, per_minute: int, per_hour: int) -> None:
        subject = request.headers.get("x-forwarded-for") or (request.client.host if request.client else "unknown")
        now = time.time()
        bucket = self.events[subject]
        while bucket and bucket[0] < now - 3600:
            bucket.popleft()
        minute_count = sum(1 for item in bucket if item >= now - 60)
        if minute_count >= per_minute or len(bucket) >= per_hour:
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        bucket.append(now)
