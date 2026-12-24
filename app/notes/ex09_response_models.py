# ============================================================
# 9. RESPONSE MODELS
# Concept : response_model tells FastAPI the exact shape of what
#           goes OUT. Anything not in that model is filtered out.
#           Covers: response validation, hiding sensitive data,
#           output formatting, request vs response model.
# Run     : uvicorn app.notes.ex09_response_models:app --reload
# Try     : GET  /users  -> {"name": "shivam", "age": 25}  (no password!)
#           POST /users  {"name": "shivam", "age": 25, "password": "12345"}
#                        -> {"name": "shivam", "age": 25}  (password not echoed)
# ============================================================
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


# REQUEST model: what the client SENDS IN (has the password)
class User(BaseModel):
    name: str
    age: int
    password: str


# RESPONSE model: what the client GETS BACK (no password)
class UserResponse(BaseModel):
    name: str
    age: int


# ------------------------------------------------------------
# GET: function returns a dict WITH password, but response_model
# filters it out. Also "age": "25" (a string) is converted to int 25.
# ------------------------------------------------------------
@app.get("/users", response_model=UserResponse)
def get_user():
    return {
        "name": "shivam",
        "age": "25",
        "password": "12345",
    }


# ------------------------------------------------------------
# POST: request model in, response model out. Same function, two
# different shapes. This is the real-world pattern for signup.
# ------------------------------------------------------------
@app.post("/users", response_model=UserResponse)
def create_user(user: User):
    # a real app would hash the password and save it to a DB here
    return user  # still returned with password, filtered on the way out


# ============================================================
# INTERVIEW QUESTIONS (one-liners)
# ============================================================
# Q: What is a response model?
# A: A Pydantic model, set via response_model=..., that defines the shape of the API's output.
#
# Q: How do you use it?
# A: @app.get("/users", response_model=UserResponse); return any object/dict with those fields.
#
# Q: Why use it?
# A: Filters output, hides sensitive fields, validates/converts types, and documents the
#    response in Swagger.
#
# Q: How do you hide sensitive data (password, tokens)?
# A: Keep them out of the response model; FastAPI drops extra fields automatically.
#
# Q: How does FastAPI validate the response?
# A: It runs the returned data through the response model; types are converted ("25" -> 25),
#    and if a required field is missing or wrong, it raises a 500 (server bug), not a 422.
#
# Q: Request model vs response model?
# A: Request = what the client sends in (validated, 422 on error);
#    response = what the server sends out (filtered, 500 on a server bug).
#
# Q: 422 vs 500 here?
# A: 422 = client sent bad input; 500 = your code returned data that doesn't match the response model.
