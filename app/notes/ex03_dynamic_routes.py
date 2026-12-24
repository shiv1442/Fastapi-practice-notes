# ============================================================
# 3. DYNAMIC (PATH PARAMETER) ROUTES
# Concept : {name} in the path becomes a function argument.
#           The type hint (int) makes FastAPI validate + convert it.
# Run     : uvicorn app.notes.ex03_dynamic_routes:app --reload
# Try     : GET /users/5      -> {"user_id": 5}
#           GET /users/abc    -> 422 error (not an int)
# ============================================================
from fastapi import FastAPI

app = FastAPI()


# Users
@app.get("/users/{user_id}")
def get_user(user_id: int):
    return {"user_id": user_id}
