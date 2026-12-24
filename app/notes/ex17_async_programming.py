# ============================================================
# 17. ASYNC PROGRAMMING  (async / await)
# ============================================================
# Concept : handle MANY requests at the same time without blocking, by letting
#           a request PAUSE while it waits (database, network, file) so the
#           server can work on other requests meanwhile.
#           Covers: sync vs async, async/await, why async matters,
#           performance benefit, the biggest trap, interview questions.
# Run     : uvicorn app.notes.ex17_async_programming:app --reload
# Test    : open 3 browser tabs on one of the /...-sleep URLs at the same moment
#           (or use the timing test described under each route)
#
#   Route              Function style        Waits with        3 requests at once
#   ----------------   -------------------   ---------------   -------------------
#   /async-sleep       async def             await asyncio     ~3s total   (good)
#   /sync-sleep        def                   time.sleep        ~3s total   (good: FastAPI uses threads)
#   /blocking-trap     async def             time.sleep        ~9s total   (BAD: blocks everything)
#
#   (measured on this machine: the 3 requests were sent at the same time)
# ============================================================
import asyncio
import time

from fastapi import FastAPI

app = FastAPI()


# ============================================================
# 1. WHAT IS SYNC (SYNCHRONOUS) PROGRAMMING?
# ============================================================
# Code runs one line after another. While one step waits (a sleep, a DB call, an
# API call), the whole program just STANDS STILL, then continues. A waiting task
# BLOCKS everything behind it.
#
#   def task():
#       time.sleep(3)          # program is frozen for 3 seconds
#       return "done"
#
#   Real-life picture: ONE cashier. Each customer is served fully, start to finish,
#   and everyone behind them waits, even while the first customer is just
#   searching for their wallet.
#
#   3 tasks of 3s each, run one after another:   3 + 3 + 3 = 9 seconds
#
#
# ============================================================
# 2. WHAT IS ASYNC / AWAIT?
# ============================================================
# ASYNC = while one task is WAITING, the program works on another task instead of
# freezing. The waiting is done with `await`.
#
#   async def task():
#       await asyncio.sleep(3)  # "I'm waiting; run someone else meanwhile"
#       return "done"
#
#   async def  -> defines a COROUTINE (a function that is allowed to pause).
#                 Calling task() does NOT run it; it returns a coroutine object
#                 that must be awaited (or scheduled by the event loop).
#   await      -> "pause HERE until the result is ready, and let others run".
#                 Only allowed inside an `async def`.
#   event loop -> the manager (inside uvicorn) that switches between paused and
#                 ready tasks. It runs on ONE thread; tasks take turns, and they
#                 give up their turn at every `await`.
#
#   Real-life picture: ONE cashier who, while a customer searches for their wallet,
#   serves the next customer, and returns when the first one is ready.
#
#   3 tasks of 3s each, started together:        ~3 seconds in total
#
#   Plain Python proof (no FastAPI), 3 tasks of 1s each:
#       sync   : time.sleep(1) x 3                    -> 3.0 s
#       async  : await asyncio.gather(sleep(1) x 3)   -> 1.0 s
#
#   IMPORTANT: async does NOT make ONE request faster (it still takes 3s).
#   It lets MANY requests overlap, so the server handles more at the same time.
#
#
# ============================================================
# 3. WHY ASYNC MATTERS FOR APIs
# ============================================================
# Most API time is spent WAITING, not computing: waiting for the database, another
# service, a file, the network. That is called I/O-bound work. Async lets the server
# use that waiting time to serve other users, so one server handles far more
# simultaneous requests with the same hardware.
#
#   Async does NOT help CPU-bound work (heavy calculations, image processing):
#   there is no waiting to overlap. That needs separate processes/workers.
# ============================================================


# Your original route: many requests at the same time do not block each other.
@app.get("/")
async def home():
    await asyncio.sleep(3)  # non-blocking wait
    return {
        "message": "Async API",
    }


# ------------------------------------------------------------
# ROUTE A: async def + await  -> GOOD
# `await asyncio.sleep(3)` pauses only THIS request; the event loop keeps
# serving others. 3 requests at once finish in ~3s total.
# ------------------------------------------------------------
@app.get("/async-sleep")
async def async_sleep():
    await asyncio.sleep(3)
    return {"route": "async def + await asyncio.sleep", "waited": 3}


# ------------------------------------------------------------
# ROUTE B: plain def + time.sleep  -> ALSO GOOD (surprise!)
# FastAPI runs a normal `def` route in a separate THREAD (a thread pool), so the
# blocking sleep freezes only that thread, not the event loop.
# 3 requests at once finish in ~3s total.
# (The thread pool has a limit, 40 threads by default; beyond that requests queue.)
# ------------------------------------------------------------
@app.get("/sync-sleep")
def sync_sleep():
    time.sleep(3)
    return {"route": "def + time.sleep", "waited": 3}


# ------------------------------------------------------------
# ROUTE C: async def + time.sleep  -> THE TRAP, NEVER DO THIS
# An `async def` route runs ON the event loop itself. A blocking call
# (time.sleep, requests.get, a sync DB call) freezes the WHOLE loop, so every
# other request (even a trivial one) waits. 3 requests at once take ~9s total.
# ------------------------------------------------------------
@app.get("/blocking-trap")
async def blocking_trap():
    time.sleep(3)  # BLOCKS the event loop (should be: await asyncio.sleep(3))
    return {"route": "async def + time.sleep (bad)", "waited": 3}


# A trivial route to SEE the damage: call /ping while /blocking-trap is running.
# With /async-sleep or /sync-sleep running, /ping answers instantly.
# With /blocking-trap running, /ping hangs until the sleep ends.
# Measured: /ping took 0.0s during /async-sleep and /sync-sleep, but 2.5s during
# /blocking-trap (sent 0.5s after it started, so it waited for the remaining 2.5s).
@app.get("/ping")
async def ping():
    return {"pong": True}


# ============================================================
# WHEN TO USE async def vs def  (rule of thumb)
# ============================================================
#   use `async def`  when the route calls things you can `await`:
#                    httpx.AsyncClient, async DB drivers, asyncio.sleep, ...
#   use plain `def`  when the route calls BLOCKING code with no async version:
#                    time.sleep, the `requests` library, our sync SQLAlchemy CRUD (ex16).
#                    FastAPI puts it in a thread, so it is safe.
#   NEVER put blocking code inside an `async def` route.
#   Not sure? Plain `def` is the safe choice.
# ============================================================
# INTERVIEW QUESTIONS (one-liners)
# ============================================================
# Q: What is synchronous programming?
# A: Tasks run one after another; a waiting task blocks everything behind it.
#
# Q: What is asynchronous programming?
# A: While one task waits (I/O), the program runs other tasks instead of freezing,
#    so many tasks make progress at the same time.
#
# Q: What do async and await do?
# A: `async def` defines a coroutine (a pausable function); `await` pauses it until a result
#    is ready and lets the event loop run other tasks. await works only inside async def.
#
# Q: What is the event loop?
# A: The scheduler (inside uvicorn) that runs coroutines on one thread, switching to another
#    task each time one awaits.
#
# Q: Async vs sync?
# A: Sync = one at a time, blocks while waiting (9s for 3 x 3s tasks); async = overlaps the
#    waiting (~3s). A single request is not faster, but many concurrent ones are.
#
# Q: Why does FastAPI use async?
# A: It is built on ASGI (Starlette + uvicorn), so it handles many I/O-bound requests
#    concurrently on one event loop: high throughput, low resource use.
#
# Q: What is the performance benefit?
# A: Higher throughput under load: waiting time is used to serve other requests. No benefit
#    for CPU-heavy work.
#
# Q: Is async the same as multi-threading?
# A: No. Async = ONE thread, tasks cooperate and switch at `await`. Threading = several threads
#    switched by the OS. FastAPI uses both: event loop for async def, a thread pool for def.
#
# Q: What happens if a plain `def` route is used in FastAPI?
# A: FastAPI runs it in a thread pool, so blocking inside it does not freeze the server.
#
# Q: What goes wrong with time.sleep inside an async def route?
# A: It blocks the whole event loop: every other request waits until it finishes.
#
# Q: When should you use async def?
# A: When the route awaits async libraries (async DB driver, httpx.AsyncClient). Use def with
#    blocking libraries.
#
# Q: Does async make code run in parallel?
# A: No: concurrent, not parallel. Tasks overlap their waiting; only one runs at any instant.
