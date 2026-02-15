import time
import requests
from concurrent.futures import ThreadPoolExecutor

BASE = "http://localhost:8000/allow"
REQUESTS = 200
WORKERS = 50

def run_test(algo):
    url = f"{BASE}/{algo}/123"

    allowed = 0
    rejected = 0

    def hit():
        nonlocal allowed, rejected
        res = requests.post(url).json()
        if res["allowed"]:
            allowed += 1
        else:
            rejected += 1

    start = time.time()

    with ThreadPoolExecutor(max_workers=WORKERS) as executor:
        list(executor.map(lambda _: hit(), range(REQUESTS)))

    duration = time.time() - start

    return {
        "Algorithm": algo,
        "Total": REQUESTS,
        "Allowed": allowed,
        "Rejected": rejected,
        "Time (s)": round(duration, 3)
    }

def print_table(results):
    print("\nRESULTS\n")
    print("{:<10} {:<10} {:<10} {:<10} {:<10}".format(
        "Algorithm", "Total", "Allowed", "Rejected", "Time"
    ))
    print("-" * 55)
    for r in results:
        print("{:<10} {:<10} {:<10} {:<10} {:<10}".format(
            r["Algorithm"], r["Total"], r["Allowed"],
            r["Rejected"], r["Time (s)"]
        ))

if __name__ == "__main__":
    results = [
        run_test("incr"),
        run_test("tb"),
        run_test("watch"),
    ]
    print_table(results)
