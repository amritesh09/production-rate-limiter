import time
from limiter.base import RateLimiter

# Token bucket configuration
# RATE: tokens added per second
# BURST: maximum capacity of bucket
RATE = 1
BURST = 20


class TokenBucketLimiter(RateLimiter):
    def __init__(self, redis_client):
        self.r = redis_client

    def allow(self, user_id: str) -> bool:
        """
        Token Bucket (Non-Atomic)

        Strategy:
        - Each user has a bucket with tokens.
        - Tokens refill continuously over time.
        - Each request consumes one token.
        - If bucket empty -> reject.

        Important:
        - This version is NOT concurrency safe.
        - Two simultaneous requests can both read and update tokens.
        """

        key = f"tb:{user_id}"
        now = time.time()

        # Fetch existing bucket state
        data = self.r.hgetall(key)

        if not data:
            # First request initializes bucket
            # We immediately consume one token
            self.r.hset(key, mapping={
                "tokens": BURST - 1,
                "timestamp": now
            })
            return True

        # Parse stored values
        tokens = float(data["tokens"])
        last_timestamp = float(data["timestamp"])

        # Calculate how much time has passed since last update
        elapsed = now - last_timestamp

        # Refill tokens proportionally to elapsed time
        tokens = min(BURST, tokens + elapsed * RATE)

        # If no tokens available -> reject
        if tokens < 1:
            return False

        # Consume one token
        tokens -= 1

        # Store updated state
        self.r.hset(key, mapping={
            "tokens": tokens,
            "timestamp": now
        })

        return True
