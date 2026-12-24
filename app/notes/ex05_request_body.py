# ============================================================
# 5. REQUEST BODY
# Concept : data sent in the body of a POST request (JSON).
#           Using `dict` accepts anything, with NO validation.
#           (See ex06 for validation with Pydantic.)
# Run     : uvicorn app.notes.ex05_request_body:app --reload
# Try     : POST /create-user   body: {"name": "shivam", "age": 25}
#           (easiest from the /docs page -> "Try it out")
# ============================================================
from fastapi import FastAPI

app = FastAPI()


@app.post("/create-user")
def create_user(user: dict):
    return {
        "message": "user details",
        "data": user,
    }
