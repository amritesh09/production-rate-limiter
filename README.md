# Production Rate Limiter: Distributed Concurrency Study

## Overview

This project implements and compares three distributed rate limiting strategies using Redis.

The goal is not just to implement rate limiting, but to explore:

- Concurrency behavior
- Hotspot contention
- Optimistic vs atomic coordination
- Tradeoffs between correctness and performance
- Real-world distributed system patterns

All implementations are modular and tested under concurrent load.

---

## Implemented Strategies

### 1️⃣ Fixed Window (Atomic INCR)

**Technique:** Redis `INCR`

Each time window gets a unique key:

rate_limit:{user_id}:{timestamp_second}

Every request increments a counter atomically.

If the counter exceeds the limit → request is rejected.

**Characteristics**

- Fully atomic
- No retries
- Very high throughput
- Simple and production-friendly
- Boundary burst issue possible

---

### 2️⃣ Token Bucket (Non-Atomic)

**Technique:** Read-modify-write

Each user has:

- tokens
- last_refill_timestamp

On each request:
1. Refill tokens based on elapsed time
2. If token available → consume
3. Otherwise reject

**Characteristics**

- Smooth refill behavior
- Burst tolerant
- NOT safe under concurrency
- Vulnerable to race conditions

---

### 3️⃣ Token Bucket with WATCH + MULTI

**Technique:** Redis optimistic locking

Flow:
1. WATCH key
2. Read state
3. Compute new tokens
4. MULTI
5. EXEC
6. Retry if conflict

**Characteristics**

- Concurrency safe
- Correct under contention
- Retry storms under hotspot load
- Increased latency at high concurrency

---

## Architecture

Client  
↓  
FastAPI Service  
↓  
Redis (shared state authority)

Redis enforces coordination across all requests.

---

## Load Testing

The load test simulates concurrent requests to a single hot key.

Configuration:

- 200 total requests
- 50 concurrent workers
- Same user ID (hotspot scenario)

Example output:

RESULTS

Algorithm  Total   Allowed   Rejected   Time(s)
------------------------------------------------
incr       200     5         195        2.13
tb         200     20        180        2.35
watch      200     20        180        2.51

---

## Key Learnings

### 1️⃣ Hot Keys Create Retry Storms

Optimistic locking (WATCH + MULTI) performs well under moderate load.

Under hotspot contention:
- Retry loops increase
- CPU usage increases
- Latency becomes unstable

---

### 2️⃣ Simplicity Often Wins

Atomic INCR:
- Eliminates retries entirely
- Is highly predictable
- Scales cleanly

For infrastructure protection use cases, simplicity is powerful.

---

### 3️⃣ Token Bucket vs Fixed Window

Token bucket:
- Smooth traffic shaping
- Better burst handling

Fixed window:
- Simpler
- Faster
- More predictable

Production systems often start simple and evolve only when required.

---

### 4️⃣ Configuration Masks Behavior

Refill rate and burst size heavily influence observed results.

Improper tuning can make a system appear broken when it is functioning correctly.

---

### 5️⃣ Distributed Coordination Is Expensive

Rate limiting is fundamentally a coordination problem.

More coordination:
- More latency
- More retries
- More system complexity

Production systems must balance correctness with performance.

---

## How To Run

### 1️⃣ Start Redis

redis-server

---

### 2️⃣ Install Dependencies

pip install -r requirements.txt

---

### 3️⃣ Start FastAPI Server

uvicorn app:app --host 0.0.0.0 --port 8000

Open:

http://localhost:8000/docs

Available endpoints:

POST /allow/incr/{user_id}
POST /allow/tb/{user_id}
POST /allow/watch/{user_id}

---

### 4️⃣ Run Load Tests

python load_test.py

---

## Configuration

You can modify:

Fixed Window:
- LIMIT
- WINDOW

Token Bucket:
- RATE
- BURST

Load parameters:
- REQUESTS
- WORKERS

---

## Why This Project Exists

This project was built as a focused engineering study to understand:

- Distributed concurrency control
- Optimistic vs atomic coordination
- Behavior under hotspot traffic
- Real-world scaling implications

It intentionally avoids Kubernetes and cloud infrastructure to focus purely on distributed algorithm behavior.

---

## Final Thought

Rate limiting is not about perfect fairness.

It is about protecting downstream systems.

Correctness, simplicity, and performance must be balanced intentionally.
