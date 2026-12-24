# ============================================================
# 10. STATUS CODES, CUSTOM RESPONSES, BASIC ERROR HANDLING
# Concept : the status code tells the client what happened.
#             200 OK            -> request worked (default)
#             201 Created       -> something new was created
#             400 Bad Request   -> client sent something wrong
#             404 Not Found     -> that resource doesn't exist
#             500 Server Error  -> bug in the server code
#           HTTPException = how you return an error from a route.
# Run     : uvicorn app.notes.ex10_status_codes_errors:app --reload
# Try     : POST /create_users  -> 201 (not 200)
#           GET  /users         -> 200, custom envelope
#           GET  /user/1        -> 200 {"id": 1, "name": "Shivam"}
#           GET  /user/5        -> 404 {"detail": "User Not Found"}
# ============================================================
from fastapi import FastAPI, status, HTTPException  # status = named code constants

app = FastAPI()


# ------------------------------------------------------------
# 201: set a non-default success code with status_code=
# (status.HTTP_201_CREATED is just the number 201, easier to read)
# ------------------------------------------------------------
@app.post("/create_users", status_code=status.HTTP_201_CREATED)
def create_users():
    return {
        "message": "user created"
    }


# ------------------------------------------------------------
# Custom response: your own consistent envelope
# (status / message / data) so every API reply looks the same.
# ------------------------------------------------------------
@app.get("/users")
def get_users():
    return {
        "status": "success",
        "message": "User Fetched",
        "data": {"name": "Shivam", "age": 25},
    }


# ------------------------------------------------------------
# 404: raise HTTPException. It STOPS the function immediately and
# FastAPI sends status 404 + {"detail": "..."} to the client.
# (Unlike `return {"error": ...}`, which would still be status 200.)
# ------------------------------------------------------------
@app.get("/user/{user_id}")
def get_user(user_id: int):
    if user_id != 1:
        raise HTTPException(
            status_code=404,
            detail="User Not Found",
        )
    return {
        "id": 1,
        "name": "Shivam",
    }


# ============================================================
# INTERVIEW QUESTIONS (one-liners)
# ============================================================
# Q: What is an HTTP status code?
# A: A 3-digit number in every response that says whether the request succeeded or why not.
#
# Q: Status code families?
# A: 2xx success, 3xx redirect, 4xx client's fault, 5xx server's fault.
#
# Q: Difference between 200 and 201?
# A: 200 = OK (request worked, e.g. a GET); 201 = Created (a new resource was made, e.g. POST).
#
# Q: When does 404 come?
# A: When the URL or the resource asked for doesn't exist (e.g. /user/99, no such user).
#
# Q: 400 vs 404 vs 422?
# A: 400 = bad request in general; 404 = resource not found; 422 = FastAPI's automatic
#    "data failed validation" error.
#
# Q: What is HTTPException?
# A: FastAPI's way to stop a route and send an error status + message: raise it, don't return it.
#
# Q: Why raise and not return an error dict?
# A: Returning {"error": ...} still sends status 200, so clients think it worked.
#
# Q: What is the benefit of a custom response?
# A: Every reply has the same shape (status/message/data), so frontends can parse it easily.
#
# Q: What does a 500 mean?
# A: Unhandled error in the server's own code (a bug), not the client's mistake.
#
# Q: Real-world example?
# A: Signup -> 201 Created; wrong password -> 401; open deleted profile -> 404; server crash -> 500.
