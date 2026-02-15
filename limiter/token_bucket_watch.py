import time
from redis.exceptions import WatchError
from limiter.base import RateLimiter

RATE = 1
BURST = 20


class TokenBucketWatchLimiter(RateLimiter):
    def __init__(self, redis_client):
        self.r = redis_client

    def allow(self, user_id: str) -> bool:
        """
        Token Bucket using Redis WATCH + MULTI (Optimistic Locking)

        Strategy:
        - WATCH the key to detect concurrent modification.
        - Read bucket state.
        - Compute refill + token deduction.
        - Use MULTI/EXEC to attempt atomic update.
        - If conflict detected -> retry.

        This guarantees correctness under concurrency,
        but may introduce retry overhead under hotspot contention.
        """

        key = f"tb_watch:{user_id}"
        now = time.time()

        # Retry loop for optimistic locking conflicts
        while True:
            try:
                with self.r.pipeline() as pipe:

                    # Watch key for modifications
                    pipe.watch(key)

                    data = pipe.hgetall(key)

                    if not data:
                        # First request initialization
                        tokens = BURST - 1
                    else:
                        tokens = float(data["tokens"])
                        last_timestamp = float(data["timestamp"])

                        elapsed = now - last_timestamp

                        # Refill bucket
                        tokens = min(BURST, tokens + elapsed * RATE)

                        # If no tokens -> reject immediately
                        if tokens < 1:
                            pipe.unwatch()
                            return False

                        tokens -= 1

                    # Begin transaction block
                    pipe.multi()

                    # Update bucket state
                    pipe.hset(key, mapping={
                        "tokens": tokens,
                        "timestamp": now
                    })

                    # Expire to prevent stale keys
                    pipe.expire(key, 60)

                    # Attempt atomic commit
                    result = pipe.execute()

                    # If another client modified key,
                    # EXEC returns None -> retry
                    if result is None:
                        continue

                    return True

            except WatchError:
                # Conflict detected during EXEC
                # Retry until successful
                continue
