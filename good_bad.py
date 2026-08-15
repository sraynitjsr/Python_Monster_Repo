import asyncio
import time


NUM_TASKS = 5
FAKE_IO_DELAY = 1  # seconds, simulates a network/DB call


# ---------------------------------------------------------------------------
# BAD: uses time.sleep() inside async def -> blocks the ENTIRE event loop
# ---------------------------------------------------------------------------
async def fetch_bad(task_id):
    print(f"[BAD]  Task {task_id} starting...")
    time.sleep(FAKE_IO_DELAY)  # <-- blocking call, freezes everything
    print(f"[BAD]  Task {task_id} done")
    return task_id


async def run_bad():
    print("\n--- Running BAD version (blocking calls) ---")
    start = time.perf_counter()
    # Even though we use gather, tasks can't overlap because each one
    # blocks the single thread the event loop runs on.
    await asyncio.gather(*[fetch_bad(i) for i in range(NUM_TASKS)])
    elapsed = time.perf_counter() - start
    print(f"[BAD]  Total time: {elapsed:.2f}s  (expected ~{NUM_TASKS * FAKE_IO_DELAY}s)")


# ---------------------------------------------------------------------------
# GOOD: uses asyncio.sleep() -> yields control back to the event loop
# ---------------------------------------------------------------------------
async def fetch_good(task_id):
    print(f"[GOOD] Task {task_id} starting...")
    await asyncio.sleep(FAKE_IO_DELAY)  # <-- non-blocking, loop runs others
    print(f"[GOOD] Task {task_id} done")
    return task_id


async def run_good():
    print("\n--- Running GOOD version (non-blocking calls) ---")
    start = time.perf_counter()
    # Now all 5 tasks genuinely overlap while "waiting"
    await asyncio.gather(*[fetch_good(i) for i in range(NUM_TASKS)])
    elapsed = time.perf_counter() - start
    print(f"[GOOD] Total time: {elapsed:.2f}s  (expected ~{FAKE_IO_DELAY}s)")


# ---------------------------------------------------------------------------
async def main():
    await run_bad()
    await run_good()


if __name__ == "__main__":
    asyncio.run(main())
