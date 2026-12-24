# ============================================================
# FASTAPI CRUD: TODO APP  (main project file)
# ============================================================
# Run    : uvicorn app.main:app --reload
#            app.main -> folder "app", file "main.py"
#            :app     -> the variable `app = FastAPI()` below
# Docs   : http://127.0.0.1:8000/docs   (interactive, try every route)
#
# Routes cheat sheet
#   POST   /todos          -> create
#   GET    /todos          -> list all , read all
#   GET    /todos/{id}     -> get one
#   PUT    /todos/{id}     -> update
#   DELETE /todos/{id}     -> delete
#
# Earlier lessons live in app/notes/ (each file runs on its own):
#   ex01_hello_world        ex05_request_body
#   ex02_get_endpoints      ex06_pydantic_validation
#   ex03_dynamic_routes     ex07_nested_pydantic
#   ex04_query_params       ex08_path_query_body
#   ex09_response_models    ex10_status_codes_errors
#   ex11_exception_handling ex12_dependency_injection
#   ex13_middleware         ex14_database_sqlite (part 1)
#   ex15_database_sqlalchemy (part 2)
#   ex16_crud_with_database  (Create, Read, Update, Delete)
#   ex17_async_programming   (async / await)
#   ex18_authentication_jwt  (login + JWT token)
#   ex19_oauth2_jwt_password_hashing  (OAuth2 + hashed passwords + Bearer)
#   ex20_file_upload_static_files  (UploadFile + StaticFiles)
# ============================================================
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

# empty todo list (in-memory: resets when the server restarts)
todos = []


# ------------------------------------------------------------
# Schema definition of a todo
# ------------------------------------------------------------
class ToDo(BaseModel):
    id: int
    title: str
    completed: bool


# ------------------------------------------------------------
# CREATE todo
# ------------------------------------------------------------
@app.post("/todos")
def create_todo(todo: ToDo):
    todos.append(todo)
    return {"message": "ToDo added", "data": todo}


# ------------------------------------------------------------
# READ all todos
# ------------------------------------------------------------
@app.get("/todos")
def get_todos():
    return todos


# ------------------------------------------------------------
# READ todo by id
# NOTE: returns 200 even when not found. Better practice:
#       raise HTTPException(status_code=404, detail="todo not found")
# ------------------------------------------------------------
@app.get("/todos/{todo_id}")
def get_todo_byid(todo_id: int):
    for todo in todos:
        if todo.id == todo_id:
            return todo
    return {"error": "todo not found"}


# ------------------------------------------------------------
# UPDATE todo by id
# ------------------------------------------------------------
@app.put("/todos/{todo_id}")
def update_todo(todo_id: int, updated_todo: ToDo):
    for index, todo in enumerate(todos):
        if todo.id == todo_id:
            todos[index] = updated_todo
            return {
                "message": "todo updated",
                "data": updated_todo,
            }
    return {
        "message": "update failed no todo found"
    }


# ------------------------------------------------------------
# DELETE todo by id
# ------------------------------------------------------------
@app.delete("/todos/{todo_id}")
def delete_by_id(todo_id: int):
    for index, todo in enumerate(todos):
        if todo.id == todo_id:
            todos.pop(index)
            return {"message": "data deleted"}
    return {"error": "data not found"}


# ============================================================
# INTERVIEW PREP (one-liners)
# ============================================================
#
# --- CRUD basics ---
# Q: What is CRUD?
# A: Create, Read, Update, Delete: the 4 basic operations on data.
#
# Q: CRUD -> HTTP method mapping?
# A: Create=POST, Read=GET, Update=PUT/PATCH, Delete=DELETE.
#
# Q: Real-world example of CRUD?
# A: Instagram: post a photo (C), view feed (R), edit caption (U), delete post (D).
#
# --- HTTP methods: the commonly confused ones ---
# Q: PUT vs PATCH?
# A: PUT replaces the whole resource; PATCH changes only the fields you send.
#    e.g. PUT a profile = send name+email+phone; PATCH = send just the phone.
#
# Q: PUT vs POST?
# A: POST creates a new resource (server picks the id); PUT sets a resource at a known id.
#
# Q: Is there an "UPDATE" HTTP method?
# A: No. "Update" is the CRUD action; the HTTP methods for it are PUT or PATCH.
#    (UPDATE is a SQL keyword, not HTTP.)
#
# Q: What is idempotent?
# A: Same request repeated = same end result. GET, PUT, DELETE are; POST is not
#    (clicking "Pay" twice can charge twice).
#
# Q: Safe vs idempotent?
# A: Safe = doesn't change data (GET). Idempotent = repeating changes nothing more (PUT, DELETE).
#
# Q: GET vs POST?
# A: GET reads, params in URL, no body, cacheable; POST sends data in the body to create/process.
#
# --- Status codes ---
# Q: Key status codes?
# A: 200 OK, 201 Created, 204 No Content, 400 Bad Request, 401 Unauthorized,
#    403 Forbidden, 404 Not Found, 422 Validation Error (FastAPI), 500 Server Error.
#
# Q: 401 vs 403?
# A: 401 = not logged in; 403 = logged in but not allowed.
#
# --- FastAPI ---
# Q: Path param vs query param?
# A: Path = identifies a resource (/todos/5); query = filters/options (/todos?limit=5).
#
# Q: How does FastAPI tell path, query and body apart in one function?
# A: Name in the route path = path; Pydantic model type = body; everything else = query.
#    e.g. PUT /users/{user_id}?notify=true  with JSON body (see notes/ex08).
#
# Q: Path vs query vs body: when to use which?
# A: Path = which resource; body = the data to save; query = optional flags/filters.
#
# Q: No id field on the model, so how did the update's `if` work?
# A: user_id was the list INDEX, so `user_id < len(users)` just checks the slot exists.
#
# Q: What is an ORM / SQLAlchemy, and what do engine, sessionmaker, declarative_base do?
# A: ORM = use Python classes instead of SQL. engine = DB connection; sessionmaker = factory of
#    sessions; declarative_base = parent class of all models (tables). See notes/ex15.
#
# Q: What is JWT and how does token-based authentication work?
# A: JWT = signed string header.payload.signature. Flow: LOGIN (server checks credentials, signs a
#    token) -> TOKEN (client keeps it) -> USE (sends it each request; server checks signature +
#    expiry, else 401). Payload is readable, not encrypted. See notes/ex18.
#
# Q: How do you upload and serve files in FastAPI?
# A: Upload: file: UploadFile = File(...) in a POST route, save with shutil.copyfileobj (needs
#    python-multipart). Serve: app.mount("/files", StaticFiles(directory="uploads")). See notes/ex20.
#
# Q: UploadFile vs bytes, and what are the upload security risks?
# A: UploadFile spools big files to disk and has filename/content_type; bytes loads it all in memory.
#    Risks: path traversal (use os.path.basename), overwrites, huge files, dangerous types.
#
# Q: OAuth2 + JWT + password hashing: what is the flow?
# A: HASH (store only a bcrypt hash) -> LOGIN (form; verify typed password against the hash) ->
#    TOKEN (signed JWT) -> USE (Authorization: Bearer <token>). See notes/ex19.
#
# Q: Why hash passwords, and hashing vs encryption?
# A: A leaked DB then holds no usable passwords. Hashing is one-way and salted (same password ->
#    different hash); encryption is reversible.
#
# Q: What is OAuth2PasswordBearer?
# A: Reads the Bearer token from the Authorization header (401 if missing) and gives Swagger the
#    login URL (Authorize button). It extracts the token; jwt.decode validates it.
#
# Q: Authentication vs authorization; 401 vs 403?
# A: Authentication = who you are; authorization = what you may do. 401 = not authenticated,
#    403 = authenticated but not allowed.
#
# Q: Sync vs async, and what do async/await do?
# A: Sync = one task at a time, waiting blocks everything. Async = while a task waits (I/O),
#    others run; `async def` makes a pausable coroutine, `await` pauses it. See notes/ex17.
#
# Q: Why does FastAPI use async? What is the trap?
# A: Many I/O-bound requests run concurrently on one event loop. Trap: blocking code (time.sleep)
#    inside `async def` freezes the whole server; in a plain `def` route it is safe (thread pool).
#
# Q: What are add, commit, refresh, filter and first in SQLAlchemy CRUD?
# A: add = stage a new row; commit = save changes; refresh = reload from DB (gets the id);
#    filter = WHERE; first = first match or None. Reads need no commit. See notes/ex16.
#
# Q: How do you update / delete with SQLAlchemy?
# A: Fetch the row, then change an attribute (update) or db.delete(row), then commit.
#
# Q: Todo vs ToDo?
# A: Todo = SQLAlchemy model (DB table); ToDo = Pydantic model (request/response shape).
#
# Q: What is yield and how does it differ from return?
# A: yield gives a value AND pauses the function (code after it runs later); return ends it.
#    In a dependency: before yield = setup, after yield = cleanup. See notes/ex15.
#
# Q: Why get_db() with yield + Depends?
# A: One DB session per request, always closed afterwards (finally), so no connection leaks.
#
# Q: SQLite vs SQLAlchemy?
# A: SQLite = the file database, raw SQL, built into Python; SQLAlchemy = an ORM library on top
#    of any database for clean Python code (pip install). See notes/ex14.
#
# Q: What is middleware and what is its flow?
# A: Code that runs for EVERY request/response: client -> middleware -> handler -> middleware
#    -> client. Used for logging, CORS, timing. See notes/ex13.
#
# Q: Middleware vs Depends?
# A: Middleware runs for every request; Depends runs only on routes that declare it.
#
# Q: What is Depends() / dependency injection?
# A: Depends(func) makes FastAPI run func first and inject its result into the route;
#    write shared logic (auth, DB session) once, reuse everywhere. See notes/ex12.
#
# Q: HTTPException vs custom exception?
# A: HTTPException = status + message inline in the route; custom exception = a business error
#    class that a global handler turns into a response. See notes/ex11.
#
# Q: What is a global exception handler and why use it?
# A: @app.exception_handler(Exc) once, for all routes: consistent error format, clean routes.
#
# Q: 200 vs 201?
# A: 200 = OK (request worked); 201 = Created (a new resource was made). See notes/ex10.
#
# Q: What is HTTPException and why raise it instead of returning an error dict?
# A: It stops the route and sends a real error status (e.g. 404); returning a dict would still be 200.
#
# Q: What is a response model and why use it?
# A: response_model=Model sets the output shape: filters fields, hides passwords, converts types.
#
# Q: Request model vs response model?
# A: Request = data in (bad input -> 422); response = data out (mismatch -> 500). See notes/ex09.
#
# Q: Why Pydantic?
# A: Auto-validates and parses request data; bad input -> automatic 422.
#
# Q: What is /docs?
# A: Swagger UI, auto-generated interactive API docs ( /redoc is the alternative).
#
# Q: Why uvicorn?
# A: FastAPI is only the framework; uvicorn is the ASGI server that runs it.
#
# Q: def vs async def?
# A: async def doesn't block while waiting (DB/API calls); plain def runs in a thread pool.
#
# Q: What does --reload do?
# A: Restarts the server on code change. Dev only, never production.
#
# Q: Why does this app lose data on restart?
# A: `todos` is an in-memory list; real apps store data in a database.
#
# Q: What should "not found" return?
# A: HTTP 404 via HTTPException, not 200 with an error body (as done above for learning).
