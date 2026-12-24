# ============================================================
# 13. MIDDLEWARE
# Concept : code that sits BETWEEN the client and your route handlers.
#           EVERY request passes through it on the way in, and
#           EVERY response passes through it on the way out.
#           Covers: what is middleware, logging middleware,
#           request/response flow.
# Run     : uvicorn app.notes.ex13_middleware:app --reload
# Try     : GET /hello  -> watch the terminal logs + the response header
#                          X-Process-Time (Swagger: Response headers)
# ============================================================
#
#  REQUEST / RESPONSE FLOW
#
#   +----------+                +--------------+                +--------------+
#   |          | --(1) request->|              | --(2) request->|              |
#   |  CLIENT  |                |  MIDDLEWARE  |                |    HANDLER   |
#   |          |<-(4) response--|              |<-(3) response--|              |
#   +----------+                +--------------+                +--------------+
#                               |<----------------- SERVER ------------------->|
#
#   (1) client sends a request
#   (2) middleware runs its "before" code, then passes the request on
#       to the handler (your route function) with call_next(request)
#   (3) handler returns a response back to the middleware
#   (4) middleware runs its "after" code (can change the response),
#       then sends the response to the client
#
#   Same flow as code:
#       async def my_middleware(request, call_next):
#           ...before: runs on the way IN  (log, check, start timer)
#           response = await call_next(request)   <- handler runs here
#           ...after:  runs on the way OUT (add header, log, stop timer)
#           return response
# ============================================================
import time

from fastapi import FastAPI, Request

app = FastAPI()


# ------------------------------------------------------------
# SKELETON (smallest possible middleware), kept as a comment:
#
# @app.middleware("http")
# async def my_middleware(request: Request, call_next):
#     print("request received")                 # before the handler
#     response = await call_next(request)       # <- MUST capture the response...
#     print("response sent")                    # after the handler
#     return response                           # <- ...and MUST return it
#
# GOTCHA: if you forget `return response`, every request fails with a 500.
# ------------------------------------------------------------


# ------------------------------------------------------------
# LOGGING MIDDLEWARE: logs every request and how long it took.
# ------------------------------------------------------------
# "http" = the middleware type; it is the only one supported (see Q&A below).
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()                                    # BEFORE (way in)
    print(f"--> {request.method} {request.url.path}")      # NOTE: url.path (Request has no .path)

    response = await call_next(request)                    # handler runs here

    duration = time.time() - start                         # AFTER (way out)
    response.headers["X-Process-Time"] = f"{duration:.4f}"
    print(f"<-- {response.status_code} in {duration:.4f}s")
    return response                                        # NOTE: spell it `response`


@app.get("/hello")
def hello():
    return {"message": "hello"}


# ============================================================
# INTERVIEW QUESTIONS (one-liners)
# ============================================================
# Q: What is middleware?
# A: A function that runs for every request before it reaches the route, and for every
#    response before it goes back to the client.
#
# Q: Explain the request/response flow.
# A: Client -> middleware (before) -> handler -> middleware (after) -> client.
#
# Q: What is logging middleware?
# A: Middleware that logs each request (method, path) and response (status, time) in one place.
#
# Q: Why use middleware?
# A: Apply cross-cutting logic to ALL routes without editing each one.
#
# Q: Real-world use cases?
# A: Performance tracking, debugging, API monitoring, request logging, authentication checks,
#    rate limiting, CORS, adding or removing headers, any logic that must run on every request.
#
# Q: What is call_next and what is its role?
# A: A function FastAPI hands to the middleware. `await call_next(request)` forwards the request
#    to the next layer (finally your route) and returns the response. Code before it runs on
#    the way in, code after it on the way out; skip calling it and the route never runs.
#
# Q: Why is middleware async?
# A: call_next is a coroutine you must `await`; while waiting for the route, the server can
#    handle other requests instead of blocking.
#
# Q: What does the "http" in @app.middleware("http") mean? Does it cover https?
# A: It is the middleware TYPE (only "http" is supported), not the URL scheme. The same
#    middleware handles both http:// and https:// requests.
#
# Q: Middleware vs dependency (Depends)?
# A: Middleware runs on EVERY request, before routing, and can't receive per-route data.
#    A dependency runs only on routes that declare it, and injects its result into the route.
#
# Q: With several middlewares, which runs first?
# A: The last one added is outermost, so it sees the request first and the response last.


