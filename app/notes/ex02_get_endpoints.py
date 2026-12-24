# ============================================================
# 2. GET ENDPOINTS
# Concept : one function per route, decorated with @app.get(path)
# Run     : uvicorn app.notes.ex02_get_endpoints:app --reload
# Try     : GET /   |   GET /about   |   GET /user
# ============================================================
from fastapi import FastAPI

app = FastAPI()


# Home Page
@app.get("/")
def home():
    return {"home": "welcome to home page"}


@app.get("/about")
def about():
    return {"message": "this is about page"}


@app.get("/user")
def users():
    return {"users": ["shivam", "Shilpa"]}
