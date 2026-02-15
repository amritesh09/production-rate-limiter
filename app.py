from fastapi import FastAPI
import redis
from limiter.incr_fixed_window import IncrFixedWindowLimiter
from limiter.token_bucket import TokenBucketLimiter
from limiter.token_bucket_watch import TokenBucketWatchLimiter

r = redis.Redis(host="localhost", port=6379, decode_responses=True)

fw_limiter = IncrFixedWindowLimiter(r)
tb_limiter = TokenBucketLimiter(r)
tb_watch_limiter = TokenBucketWatchLimiter(r)

app = FastAPI()

@app.post("/allow/{algo}/{user_id}")
def allow(algo: str, user_id: str):
    if algo == "incr":
        allowed = fw_limiter.allow(user_id)
    elif algo == "tb":
        allowed = tb_limiter.allow(user_id)
    elif algo == "watch":
        allowed = tb_watch_limiter.allow(user_id)
    else:
        return {"error": "unknown algo"}

    return {"allowed": allowed}
