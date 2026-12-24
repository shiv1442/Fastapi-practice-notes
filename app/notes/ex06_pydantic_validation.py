# ============================================================
# 6. PYDANTIC VALIDATION
# Concept : a BaseModel describes the exact shape of the body.
#           Wrong or missing fields -> automatic 422 error.
# Run     : uvicorn app.notes.ex06_pydantic_validation:app --reload
# Try     : POST /create-user   {"name": "shivam", "age": 25}   -> OK
#           POST /create-user   {"name": "shivam", "age": "abc"} -> 422
# ============================================================
from fastapi import FastAPI
from pydantic import BaseModel


class User(BaseModel):
    name: str
    age: int


app = FastAPI()


@app.post("/create-user")
def create_user(user: User):
    return {
        "message": "user details",
        "data": user,
    }
