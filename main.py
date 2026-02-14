RATE = 1         # tokens per second
BURST = 20         # max bucket size

from fastapi import FastAPI, HTTPException
import redis
import time

app = FastAPI()

# Connect to Redis
r = redis.Redis(host="localhost", port=6379, decode_responses=True)

@app.get("/")
def health():
    return {"status": "ok"}

@app.post("/allow/{user_id}")
def allow(user_id: str):
    key = f"rate_limit:{user_id}"
    now = time.time()

    data = r.hgetall(key)
    print("REDIS DATA:", data)

    if not data:
        r.hset(key, mapping={
            "tokens": BURST - 1,
            "timestamp": now
        })
        return {"allowed": True, "tokens_left": BURST - 1}

    tokens = float(data["tokens"])
    last_timestamp = float(data["timestamp"])

    elapsed = now - last_timestamp
    refill = elapsed * RATE
    tokens = min(BURST, tokens + refill)

    if tokens < 1:
        return {"allowed": False, "reason": "Rate limit exceeded"}

    tokens -= 1

    r.hset(key, mapping={
        "tokens": tokens,
        "timestamp": now
    })

    return {"allowed": True, "tokens_left": int(tokens)}

