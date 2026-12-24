# ============================================================
# 11. EXCEPTION HANDLING: HTTPException, CUSTOM EXCEPTIONS,
#     GLOBAL ERROR HANDLER
# Concept : three levels of error handling
#             1. HTTPException        -> built in, raise it in a route
#             2. Custom exception     -> your own class, e.g. UserNotFoundException
#             3. Global handler       -> ONE place that turns a custom
#                                        exception into a response
# Run     : uvicorn app.notes.ex11_exception_handling:app --reload
# Try     : GET /user/shivam   -> 200 {"name": "shivam"}
#           GET /user/raj      -> 404 custom envelope (global handler)
#           GET /product/1     -> 404 {"detail": "Product Not Found"} (HTTPException)
# ============================================================
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

app = FastAPI()


# ------------------------------------------------------------
# 2. CUSTOM EXCEPTION: just a class that carries the details.
# It knows nothing about HTTP; the handler decides the response.
# ------------------------------------------------------------
class UserNotFoundException(Exception):
    def __init__(self, name: str):
        self.name = name


# ------------------------------------------------------------
# 3. GLOBAL HANDLER: runs whenever ANY route raises
# UserNotFoundException. Defined once, used everywhere.
#
# FLOW:  route raises UserNotFoundException("raj")
#        -> route stops
#        -> FastAPI finds the handler registered for that class
#        -> FastAPI calls it, filling in BOTH arguments itself
#        -> whatever the handler returns is sent to the client
#
# ARGUMENTS:
#   request : Request
#       The incoming HTTP request that caused the error.
#         request.url.path      -> "/user/raj"
#         request.url           -> full URL
#         request.method        -> "GET"
#         request.headers       -> all headers
#         request.query_params  -> ?a=1&b=2
#         request.client.host   -> caller's IP
#       Unused below, but FastAPI requires it in the signature.
#       Typical use: logging which URL failed.
#   exc : UserNotFoundException
#       The SAME exception object the route created, carrying its data.
#       exc.name == "raj" (set in __init__). This is how data travels
#       from the route to the handler. Need more? Add fields to the
#       exception (e.g. self.user_id) and read exc.user_id here.
# ------------------------------------------------------------
@app.exception_handler(UserNotFoundException)
def user_not_found_handler(request: Request, exc: UserNotFoundException):
    # JSONResponse = prebuilt class (from Starlette, re-exported by FastAPI).
    # Signature: JSONResponse(content, status_code=200, headers=None,
    #                         media_type=None, background=None)
    #   status_code= and content= are REAL parameter names (fixed by the class);
    #   we only choose the VALUES.
    #   The keys inside the dict ("status", "message") are OUR OWN choice,
    #   rename them freely.
    # Why here: a normal route just returns a dict (status 200 automatically);
    # in a handler we need to set the status code too, so we build the response.
    return JSONResponse(
        status_code=404,
        content={
            "status": "error",
            "message": f"User {exc.name} not found",
        },
    )


@app.get("/user/{name}")
def get_user(name: str):
    if name != "shivam":
        raise UserNotFoundException(name)  # no response built here
    return {
        "name": name,
    }


# ------------------------------------------------------------
# 1. HTTPException: for one-off errors, status + message inline.
# ------------------------------------------------------------
@app.get("/product/{product_id}")
def get_product(product_id: int):
    raise HTTPException(
        status_code=404,
        detail="Product Not Found",
    )


# ============================================================
# INTERVIEW QUESTIONS (one-liners)
# ============================================================
# Q: What is HTTPException?
# A: FastAPI's built-in exception; raise it with a status code + detail to stop the route
#    and send that error to the client.
#
# Q: What is a custom exception?
# A: Your own class (extends Exception) for a specific business error, e.g. UserNotFoundException.
#
# Q: What is a global exception handler?
# A: A function registered with @app.exception_handler(SomeException) that turns that
#    exception into a response, for every route in the app.
#
# Q: In a handler(request, exc), what are request and exc?
# A: request = the HTTP request that failed (url, method, headers); exc = the exact exception
#    object the route raised, carrying its data (e.g. exc.name).
#
# Q: What is JSONResponse and what arguments does it take?
# A: A prebuilt Starlette class (import from fastapi.responses). JSONResponse(content,
#    status_code=200, headers=None, ...): content = body, status_code = HTTP status.
#
# Q: Are the keys inside content ("status", "message") fixed?
# A: No, content= is the fixed parameter name, but the dict keys are your own choice.
#
# Q: Why use JSONResponse instead of just returning a dict?
# A: A returned dict is always 200; JSONResponse lets you set the status code (e.g. 404) too.
#
# Q: How does data get from the route to the handler?
# A: Store it on the exception (self.name = name); the handler reads it as exc.name.
#
# Q: Benefit of a global exception handler?
# A: One place controls error format and status codes, so routes stay clean and every
#    error looks the same (no repeated try/except).
#
# Q: HTTPException vs custom exception?
# A: HTTPException = HTTP status + message written inside the route (quick, one-off).
#    Custom exception = a meaningful business error; the handler decides the HTTP response.
#
# Q: Why not build the response inside the route?
# A: Repeated code in every route, and changing the error format means editing them all.
#
# Q: Real-world use case?
# A: An e-commerce API raises OutOfStockException from many routes; one handler returns
#    409 with {"status": "error", "message": ...} so the frontend always parses one format.
#
# Q: What happens to an exception with no handler?
# A: It becomes a 500 Internal Server Error.
