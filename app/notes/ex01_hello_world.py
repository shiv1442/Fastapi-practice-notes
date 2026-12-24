# ============================================================
# 1. FIRST THING: HELLO WORLD
# Concept : the smallest possible FastAPI app
# Run     : uvicorn app.notes.ex01_hello_world:app --reload
# Try     : GET http://127.0.0.1:8000/
# ============================================================
from fastapi import FastAPI

app = FastAPI()  # the object uvicorn looks for (the part after the colon)


@app.get("/")
def home():
    return {"message": "Hello Shivam"}
