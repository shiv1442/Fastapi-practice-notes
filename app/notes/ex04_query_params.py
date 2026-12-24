# ============================================================
# 4. QUERY PARAMETERS
# Concept : values after "?" in the URL. Any function argument that
#           is NOT in the path becomes a query parameter.
# Run     : uvicorn app.notes.ex04_query_params:app --reload
# Try     : GET /user?name=shivam
#           GET /users            (name optional)
#           GET /products?limit=5
#           GET /items?name=pen&price=20
# ============================================================
from fastapi import FastAPI

app = FastAPI()


# Required query parameter (no default -> must be sent, else 422)
@app.get("/user")
def get_user(name):
    return {"name": name}


# Optional query parameter
# NOTE: default "None" here is the *string* "None". Use `str | None = None`
#       if you want a real "not provided" value.
@app.get("/users")
def get_users(name: str = "None"):
    return {"name": name}


# Default value
@app.get("/products")
def get_products(limit: int = 10):
    return {"limit": limit}


# Multiple query parameters
# NOTE: `str | None = None` is the correct way to say "optional string".
@app.get("/items")
def get_items(name: str | None = None, price: int = 0):
    return {
        "name": name,
        "price": price,
    }
