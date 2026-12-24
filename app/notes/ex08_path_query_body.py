# ============================================================
# 8. PATH + QUERY + BODY COMBINED  (real-world usage)
# Concept : one route can take all three at once:
#             PATH  -> WHICH resource   (/users/{user_id})
#             BODY  -> WHAT new data    (JSON, a Pydantic model)
#             QUERY -> HOW / options    (?notify=true)
#           FastAPI tells them apart automatically:
#             name appears in the path  -> path param
#             type is a BaseModel       -> body
#             anything else             -> query param
# Run     : uvicorn app.notes.ex08_path_query_body:app --reload
# Try     : POST /users            {"name": "shivam", "age": 25}
#           PUT  /users/0?notify=true   {"name": "shivam", "age": 26}
#           PUT  /users/9            -> "user not found"
# ============================================================
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

users = []  # in-memory list


class User(BaseModel):
    name: str
    age: int  # NOTE: no id field on purpose, see below


@app.post("/users")
def create_user(user: User):
    users.append(user)
    return {
        "message": "User created",
        "data": user,
    }


@app.put("/users/{user_id}")  # path  : user_id
def update_user(
    user_id: int,             # path  : which user
    updated_user: User,       # body  : new data
    notify: bool = False,     # query : option, ?notify=true
):
    # --------------------------------------------------------
    # WHY THIS WORKS WITHOUT AN `id` FIELD
    # User has no id, so user_id is NOT matched against a field.
    # It is the POSITION (index) in the list:
    #     first user = 0, second = 1, ...
    # `user_id < len(users)` is a bounds check ("does this slot
    # exist?"), not an "if id matches" check like the Todo app.
    # Then users[user_id] = updated_user overwrites that slot.
    #
    # LIMITS of index-as-id (good for learning, bad for real apps):
    #   - delete one user -> everyone after shifts down, ids change
    #   - negative numbers (-1) are valid list indexes, so add: user_id >= 0
    # Real apps: give each record a real id (or use a DB primary key).
    # --------------------------------------------------------
    if 0 <= user_id < len(users):
        users[user_id] = updated_user
        return {
            "message": "user updated",
            "notify": notify,
            "data": updated_user,
        }
    return {"message": "user not found"}
