#!/usr/bin/env python3
# =============================================================================
# Python Concurrency Locks Beast
# =============================================================================
#
# This program demonstrates the behavioral differences between:
#   1. threading.Lock          - basic mutual exclusion (non-reentrant)
#   2. threading.RLock         - reentrant lock (same thread can re-acquire)
#   3. threading.Semaphore     - allows N concurrent holders
#   4. threading.Condition     - lock + wait/notify signaling
#   5. threading.Event         - simple one-way signal flag
#   6. multiprocessing.Lock    - mutual exclusion across PROCESSES
#   7. asyncio.Lock            - mutual exclusion across COROUTINES (1 thread)
#
# Run:
#   python3 main.py
# =============================================================================

import threading
import multiprocessing
import asyncio
import time


def banner(title):
    print("\n" + "=" * 70)
    print(f" {title}")
    print("=" * 70)


# -----------------------------------------------------------------------------
# 1. threading.Lock
# -----------------------------------------------------------------------------
# Only ONE thread can hold this lock at a time. Any other thread calling
# acquire() blocks until the holder calls release(). It is NOT reentrant --
# if the same thread tries to acquire it twice, it deadlocks itself.
# Use case: protecting a simple shared variable / critical section.
# -----------------------------------------------------------------------------
def demo_lock():
    banner("1. threading.Lock")

    counter = 0
    lock = threading.Lock()

    def worker():
        nonlocal counter
        for _ in range(100_000):
            with lock:  # acquire -> critical section -> auto release
                counter += 1

    threads = [threading.Thread(target=worker) for _ in range(4)]
    start = time.perf_counter()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    elapsed = time.perf_counter() - start

    print(f"Expected: 400000 | Got: {counter} | Time: {elapsed:.3f}s")
    # Because every increment is guarded by the same lock, no updates are
    # lost to a race condition, so the result is always exactly 400000.


# -----------------------------------------------------------------------------
# 2. threading.RLock (Reentrant Lock)
# -----------------------------------------------------------------------------
# Tracks WHICH thread owns it and HOW MANY times that thread has acquired
# it (a recursion counter). The owning thread can re-acquire it without
# blocking itself. A plain threading.Lock would deadlock in this scenario.
# Use case: recursive functions, or a method that calls another method
# which needs the same lock.
# -----------------------------------------------------------------------------
def demo_rlock():
    banner("2. threading.RLock")

    rlock = threading.RLock()

    def outer():
        with rlock:
            print("  outer(): acquired lock")
            inner()  # same thread re-enters the lock -> works fine

    def inner():
        with rlock:
            print("  inner(): re-acquired lock (plain Lock would deadlock here)")

    outer()


# -----------------------------------------------------------------------------
# 3. threading.Semaphore
# -----------------------------------------------------------------------------
# Like a Lock, but allows up to N holders at once instead of just 1.
# Internally it's a counter: acquire() decrements it (blocking at 0),
# release() increments it. Useful for capping concurrent access, e.g.
# limiting simultaneous DB connections or API calls.
# -----------------------------------------------------------------------------
def demo_semaphore():
    banner("3. threading.Semaphore(2)")

    sem = threading.Semaphore(2)  # only 2 slots available
    active = []
    active_lock = threading.Lock()

    def worker(n):
        with sem:
            with active_lock:
                active.append(n)
                print(f"  worker {n} entered | active now: {active}")
            time.sleep(0.3)
            with active_lock:
                active.remove(n)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    # At no point will more than 2 workers be "active" simultaneously,
    # even though 5 threads are running.


# -----------------------------------------------------------------------------
# 4. threading.Condition
# -----------------------------------------------------------------------------
# A Condition wraps a Lock plus a wait/notify mechanism. A thread can call
# wait() to release the lock and block until another thread calls notify()
# (or notify_all()), at which point it re-acquires the lock and resumes.
# Classic producer/consumer coordination pattern.
# -----------------------------------------------------------------------------
def demo_condition():
    banner("4. threading.Condition")

    condition = threading.Condition()
    item_ready = False

    def producer():
        nonlocal item_ready
        time.sleep(0.5)
        with condition:
            item_ready = True
            print("  producer: item is ready, notifying...")
            condition.notify()  # wakes ONE waiting thread

    def consumer():
        with condition:
            while not item_ready:
                print("  consumer: waiting for item...")
                condition.wait()  # releases lock while waiting
            print("  consumer: got the item!")

    t1 = threading.Thread(target=consumer)
    t2 = threading.Thread(target=producer)
    t1.start()
    t2.start()
    t1.join()
    t2.join()


# -----------------------------------------------------------------------------
# 5. threading.Event
# -----------------------------------------------------------------------------
# The simplest signaling primitive: just a boolean flag with set(), clear(),
# and wait(). Any thread can set/clear it, and ALL threads waiting on it
# wake up together when set() is called (unlike Condition.notify(), which
# by default wakes only one waiter).
# -----------------------------------------------------------------------------
def demo_event():
    banner("5. threading.Event")

    event = threading.Event()

    def waiter(n):
        print(f"  waiter {n}: blocked until event is set")
        event.wait()
        print(f"  waiter {n}: unblocked!")

    threads = [threading.Thread(target=waiter, args=(i,)) for i in range(3)]
    for t in threads:
        t.start()
    time.sleep(0.3)
    print("  main: setting event -> releases ALL waiters at once")
    event.set()
    for t in threads:
        t.join()


# -----------------------------------------------------------------------------
# 6. multiprocessing.Lock
# -----------------------------------------------------------------------------
# threading.Lock only works within a single process's memory space -- it
# CANNOT protect data shared across separate OS processes, since each
# process has its own memory. multiprocessing.Lock is designed to work
# with multiprocessing.Value / multiprocessing.Array, which live in real
# shared memory that multiple processes can access.
# -----------------------------------------------------------------------------
def _mp_worker(shared_counter, lock, n_iter):
    for _ in range(n_iter):
        with lock:
            shared_counter.value += 1


def demo_multiprocessing_lock():
    banner("6. multiprocessing.Lock")

    counter = multiprocessing.Value("i", 0)  # shared memory integer
    lock = multiprocessing.Lock()
    n_iter = 100_000

    procs = [
        multiprocessing.Process(target=_mp_worker, args=(counter, lock, n_iter))
        for _ in range(4)
    ]
    start = time.perf_counter()
    for p in procs:
        p.start()
    for p in procs:
        p.join()
    elapsed = time.perf_counter() - start

    print(f"Expected: {4 * n_iter} | Got: {counter.value} | Time: {elapsed:.3f}s")


# -----------------------------------------------------------------------------
# 7. asyncio.Lock
# -----------------------------------------------------------------------------
# Coordinates COROUTINES within a single thread and a single event loop.
# It is NOT thread-safe and must never be shared across threads. Instead of
# blocking the OS thread, "await lock.acquire()" yields control back to the
# event loop so other coroutines can run -- this is cooperative multitasking,
# not preemptive like OS threads.
# -----------------------------------------------------------------------------
async def demo_asyncio_lock():
    banner("7. asyncio.Lock")

    lock = asyncio.Lock()

    async def task(n):
        async with lock:
            print(f"  task {n} entered")
            await asyncio.sleep(0.1)  # simulated async I/O
            print(f"  task {n} exited")

    await asyncio.gather(*(task(i) for i in range(3)))


# -----------------------------------------------------------------------------
# Summary table
# -----------------------------------------------------------------------------
# Lock Type              | Coordinates  | Max holders | Reentrant | Best for
# ------------------------------------------------------------------------------
# threading.Lock         | Threads      | 1           | No        | Basic mutual exclusion
# threading.RLock        | Threads      | 1           | Yes       | Recursive functions needing lock
# threading.Semaphore    | Threads      | N           | No        | Limit concurrent access (pools)
# threading.Condition    | Threads      | 1           | No        | Wait until a condition is true
# threading.Event        | Threads      | N/A         | No        | One-way broadcast signal
# multiprocessing.Lock   | Processes    | 1           | No        | Shared memory across processes
# asyncio.Lock           | Coroutines   | 1           | No        | Async I/O-bound coordination
# -----------------------------------------------------------------------------
def print_summary():
    banner("SUMMARY")
    rows = [
        ("threading.Lock", "Threads", "1", "No", "Basic mutual exclusion"),
        ("threading.RLock", "Threads", "1", "Yes", "Recursive functions needing lock"),
        ("threading.Semaphore", "Threads", "N", "No", "Limit concurrent access (pools)"),
        ("threading.Condition", "Threads", "1", "No", "Wait until a condition is true"),
        ("threading.Event", "Threads", "N/A", "No", "One-way broadcast signal"),
        ("multiprocessing.Lock", "Processes", "1", "No", "Shared memory across processes"),
        ("asyncio.Lock", "Coroutines", "1", "No", "Async I/O-bound coordination"),
    ]
    header = f"{'Lock Type':<22}{'Coordinates':<14}{'Max holders':<13}{'Reentrant':<11}{'Best for'}"
    print(header)
    print("-" * len(header))
    for r in rows:
        print(f"{r[0]:<22}{r[1]:<14}{r[2]:<13}{r[3]:<11}{r[4]}")


if __name__ == "__main__":
    demo_lock()
    demo_rlock()
    demo_semaphore()
    demo_condition()
    demo_event()
    demo_multiprocessing_lock()
    asyncio.run(demo_asyncio_lock())
    print_summary()
