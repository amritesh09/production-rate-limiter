import time
from limiter.base import RateLimiter

# Fixed window configuration
# WINDOW defines how long each rate limit window lasts (seconds)
# LIMIT defines how many requests are allowed per window
WINDOW = 1
LIMIT = 5


class IncrFixedWindowLimiter(RateLimiter):
    def __init__(self, redis_client):
        self.r = redis_client

    def allow(self, user_id: str) -> bool:
        """
        Fixed Window Rate Limiter

        Strategy:
        - Each second gets its own Redis key.
        - We atomically increment the counter for that key.
        - First increment sets the expiration for the window.
        - If count exceeds limit -> reject.

        Why this works:
        - Redis INCR is atomic.
        - No client-side retries.
        - Very high throughput.
        """

        # Use current second as window identifier
        current_window = int(time.time())

        # Key format isolates requests per user per time window
        key = f"fw:{user_id}:{current_window}"

        # Atomic increment — no race condition possible here
        count = self.r.incr(key)

        # If this is the first request in this window,
        # set expiry so Redis cleans up old keys automatically
        if count == 1:
            self.r.expire(key, WINDOW)

        # Allow only if within limit
        return count <= LIMIT
