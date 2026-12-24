# ============================================================
# 12. DEPENDENCY INJECTION  (Depends)
# Concept : put shared logic in a normal function, then add
#           `param = Depends(that_function)` to any route that needs it.
#           FastAPI runs the dependency FIRST and passes you its result.
#           Covers: what is Depends(), reusable logic, auth example.
# Run     : uvicorn app.notes.ex12_dependency_injection:app --reload
# Try     : GET /secure-data               -> 401 Unauthorized (no token)
#           GET /secure-data  header: token: mysecrettoken -> 200
#           (Swagger /docs: the padlock/parameter "token" field)
#           GET /profile, /dashboard, /home -> reuse the same logic
# ============================================================
from fastapi import FastAPI, Depends, Header, HTTPException  # NOTE: capital D in Depends

app = FastAPI()


# ------------------------------------------------------------
# AUTH EXAMPLE: the dependency checks a header called "token".
# If wrong/missing it raises 401 and the route NEVER runs.
# If OK, its return value is handed to the route as `user`.
# ------------------------------------------------------------
def verify_token(token: str = Header(None)):  # reads the HTTP header "token"
    if token != "mysecrettoken":
        raise HTTPException(
            status_code=401,
            detail="Unauthorized",  # NOTE: `detail`, not `details`
        )
    return {
        "message": "Authorized",
    }


@app.get("/secure-data")
def secure_data(user=Depends(verify_token)):  # runs verify_token first
    return {
        "message": "Secure data accessed",
        "user": user,  # = whatever verify_token returned
    }


# ------------------------------------------------------------
# REUSABLE LOGIC: write once, use in many routes.
# ------------------------------------------------------------
def get_current_user():
    return {
        "user": "shivam",
    }


@app.get("/profile")
def profile(user=Depends(get_current_user)):
    return user


@app.get("/dashboard")
def dashboard(user=Depends(get_current_user)):  # same dependency, different route
    return user


def common_logic():
    return {
        "message": "common logic executed",
    }


@app.get("/home")
def home(data=Depends(common_logic)):
    return data


# ============================================================
# INTERVIEW QUESTIONS (one-liners)
# ============================================================
# Q: What is dependency injection?
# A: Instead of a route creating/doing something itself, FastAPI runs a helper function
#    first and injects its result into the route as an argument.

#OR

#B: "It's a way to declare shared logic once, like auth or a DB session, and 
#   let FastAPI run it and inject the result into any route through Depends().

#or

#C: A dependency is a helper function with shared logic. I attach it to a route using Depends(), 
#FastAPI runs it first, pulls its parameters like headers from the request automatically, 
#and injects the return value into the route. If it raises an error, the route doesn't run."
#
# Q: What is Depends()?
# A: FastAPI's marker that says "run this function first and pass me its return value".
#
# Q: Why use it? (reusable logic)
# A: Write common logic once (auth(verify token), DB session, pagination) and reuse it in many routes,
#    no copy-paste.
#
# Q: How does the auth example work?
# A: verify_token reads the "token" header; wrong/missing -> raises 401 and the route never
#    runs; correct -> returns user info that the route receives.
#
# Q: What happens if a dependency raises an exception?
# A: The route body is skipped and the error response (e.g. 401) goes straight to the client.
#
# Q: Where is it used in real projects?
# A: Authentication/current user, database sessions, permission checks, pagination params.
#
# Q: Depends vs calling the function directly?
# A: Depends lets FastAPI call it for you, handle its parameters (headers, query, etc.),
#    show them in Swagger, and allow easy overriding in tests.
#
# Q: Header(None)?
# A: Reads a value from the HTTP request headers; None = optional (missing header -> None).
#    Parameter `token` is read from the header named "token".
