# ============================================================
# 7. NESTED PYDANTIC MODELS
# Concept : a model can contain another model as a field.
# Run     : uvicorn app.notes.ex07_nested_pydantic:app --reload
# Try     : POST /create-user
#           {"name": "shivam", "age": 25,
#            "address": {"city": "Pune", "pin": 411001}}
# ============================================================
from fastapi import FastAPI
from pydantic import BaseModel


class Address(BaseModel):
    city: str
    pin: int


class User(BaseModel):
    name: str
    age: int
    address: Address  # nested model


app = FastAPI()


@app.post("/create-user")
def create_user(user: User):
    return {
        "message": "user details",
        "data": user,
    }
