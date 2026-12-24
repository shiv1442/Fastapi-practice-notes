# ============================================================
# 16. CRUD API WITH A DATABASE  (FastAPI + SQLAlchemy + SQLite)
# ============================================================
# Concept : the same Todo CRUD as main.py, but the data is saved in a real
#           database (test.db), so it SURVIVES a server restart.
#           Covers: Create, Read (all + by id), Update, Delete, the flow
#           of each, testing in Swagger, and interview questions.
# Needs   : ex15 first (engine, session, model, get_db are explained there).
# Run     : uvicorn app.notes.ex16_crud_with_database:app --reload
# Test    : open http://127.0.0.1:8000/docs and try each route
#           (steps and expected results are written under each route)
#
#   CRUD      HTTP method   Route              SQLAlchemy call(s)             SQL it runs
#   -------   -----------   ----------------   ----------------------------   -----------
#   Create    POST          /todos             db.add + commit + refresh      INSERT
#   Read all  GET           /todos             db.query(Todo).all()           SELECT
#   Read one  GET           /todos/{todo_id}   db.query(Todo).filter().first()  SELECT ... WHERE
#   Update    PUT           /todos/{todo_id}   change attribute + commit      UPDATE
#   Delete    DELETE        /todos/{todo_id}   db.delete + commit             DELETE
# ============================================================
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, declarative_base, Session

app = FastAPI()

# ------------------------------------------------------------
# DATABASE SETUP (same as ex15; see there for what each line means)
# ------------------------------------------------------------
DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(bind=engine)  # factory: SessionLocal() = a new session
Base = declarative_base()                 # parent class of every model


# MODEL (the table). One Todo object = one row in the "todos" table.
class Todo(Base):
    __tablename__ = "todos"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    completed = Column(String)  # stored as text "False"/"True" to keep it simple


Base.metadata.create_all(bind=engine)  # create the table if it does not exist


# ------------------------------------------------------------
# get_db: gives each request its own DB session and closes it afterwards.
# Every route below receives it with:   db: Session = Depends(get_db)
# (how yield works: see ex15; the full trace is at the bottom of this file)
# ------------------------------------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ============================================================
# C: CREATE  (insert data)
# ============================================================
# What is CREATE? Adding a NEW row to the table  ->  HTTP POST  ->  SQL INSERT
#
# FLOW:
#   client: POST /todos?title=Buy milk
#     1. FastAPI reads `title` from the URL (query parameter) and opens a session (db)
#     2. todo = Todo(title=title, completed="False")  build the row object in Python
#                                                      (nothing is in the database yet)
#     3. db.add(todo)       stage it: "I want to insert this"
#     4. db.commit()        SAVE: sends the INSERT, the row is now permanent
#     5. db.refresh(todo)   reload the row FROM the DB, so we get the id the DB generated
#     6. return             FastAPI converts the object to JSON for the client
#
# TEST in Swagger (/docs): POST /todos -> Try it out -> title = "Buy milk" -> Execute
#   expect: 200 {"message": "todo created", "data": {"id": 1, "title": "Buy milk", ...}}
#   check the DB (run in the folder where uvicorn created test.db):
#     python3 -c "import sqlite3; print(sqlite3.connect('test.db').execute('SELECT * FROM todos').fetchall())"
#     -> [(1, 'Buy milk', 'False')]        (or: sqlite3 test.db "SELECT * FROM todos;" if installed)
#
# ------------------------------------------------------------
# WHY db.refresh(todo)?   WITH vs WITHOUT   (all of this was run and checked)
# ------------------------------------------------------------
# Key fact: db.commit() EXPIRES the object. SQLAlchemy throws away the values it
# holds in memory, because after a commit they might be out of date (the DB may have
# changed them: generated id, defaults, triggers). The row is saved correctly, but
# the Python object is now an EMPTY shell until it is reloaded.
#
# WITH refresh:
#   todo = Todo(title="Buy milk", ...)    object in memory: title, completed  (no id yet)
#   db.add(todo)                          staged, still nothing in the DB
#   db.commit()                           SQL: INSERT ...      -> row saved
#                                         object is now EXPIRED (empty shell)
#   db.refresh(todo)                      SQL: SELECT ... WHERE id = ?  -> object filled again
#   return {"data": todo}                 FastAPI reads the filled object
#   response: {"data": {"title": "Buy milk", "completed": "False", "id": 1}}   <- complete
#
# WITHOUT refresh:
#   todo = Todo(title="Buy milk", ...)
#   db.add(todo)
#   db.commit()                           SQL: INSERT ...      -> row IS saved in the DB
#                                         object is now EXPIRED (empty shell)
#   return {"data": todo}                 FastAPI reads the object, finds NOTHING loaded
#   response: {"data": {}}                <- EMPTY, even though the row exists in the DB
#
# Same thing for UPDATE: without refresh after commit, the PUT response is {"data": {}}.
#
# So refresh is a second query (SELECT) that re-reads the saved row, so that:
#   1. the object has the DB-generated id (the client needs it for GET /todos/{id})
#   2. the response is complete and shows exactly what is stored in the DB
#
# Why does FastAPI see an empty object? It converts the object to JSON using the
# values loaded in it; an expired object has none. (Reading an attribute yourself, e.g.
# `todo.id`, DOES reload it automatically, but FastAPI's conversion does not do that.)
#
# Not needed for: READ (nothing was changed) and DELETE (the row no longer exists).
# Alternative to refresh: return a small dict built from the values, e.g.
#   {"id": todo.id, "title": todo.title}   (touching todo.id/title reloads them)
# ------------------------------------------------------------
@app.post("/todos")
def create_todo(title: str, db: Session = Depends(get_db)):
    todo = Todo(title=title, completed="False")  # use the `title` variable, not the text "title"
    db.add(todo)         # stage the new row
    db.commit()          # save permanently
    db.refresh(todo)     # pull back the generated id
    return {
        "message": "todo created",
        "data": todo,
    }


# ============================================================
# R: READ  (fetch data)
# ============================================================
# What is READ? Getting rows from the table  ->  HTTP GET  ->  SQL SELECT
# Reading changes nothing, so there is NO commit.
#
# --- Read ALL ---
#   db.query(Todo)   "SELECT * FROM todos"  (a query object, not run yet)
#   .all()           run it, return EVERY row as a list of Todo objects
#
# TEST: GET /todos -> expect {"Total": 2, "data": [ {...}, {...} ]}
@app.get("/todos")
def get_todos(db: Session = Depends(get_db)):
    todos = db.query(Todo).all()
    return {
        "Total": len(todos),
        "data": todos,
    }


# --- Read ONE by id ---
#   .filter(Todo.id == todo_id)   adds "WHERE id = <todo_id>"  (picks matching rows)
#   .first()                      return the first match, or None if there is none
#
#   NOTE: `Todo.id == todo_id` is NOT a normal Python comparison. SQLAlchemy turns it
#   into a SQL condition. That is why we use `==` here and not `is`/`if`.
#
#   not found -> raise HTTPException(404). It stops the route and sends the error.
#   NOTE: the argument is `detail` (not "details"/"detalis"), or you get a TypeError.
#
# TEST: GET /todos/1  -> 200 the todo      |  GET /todos/99 -> 404 {"detail": "Todo not found"}
@app.get("/todos/{todo_id}")
def get_todo_by_id(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(
            status_code=404,
            detail="Todo not found",
        )
    return todo


# ============================================================
# U: UPDATE  (change data)
# ============================================================
# What is UPDATE? Changing an EXISTING row  ->  HTTP PUT  ->  SQL UPDATE
#
# FLOW:
#   client: PUT /todos/1?title=Buy tea
#     1. todo_id (from the path) and title (from the query) are read, session opened
#     2. FETCH the row first (same query as read-by-id); not found -> 404
#     3. todo.title = title    change the attribute on the Python object.
#                              SQLAlchemy NOTICES the change (it tracks the object),
#                              but the database is still unchanged.
#     4. db.commit()           SAVE: sends the UPDATE
#     5. db.refresh(todo)      reload the saved values from the DB
#
#   WHY fetch the row first? SQLAlchemy can only track changes on an object it loaded.
#   There is no db.update(...) call: you load, modify, commit.
#
# TEST: PUT /todos/1 -> title = "Buy tea" -> 200 {"message": "todo updated", ...}
#       then GET /todos/1 shows the new title  |  PUT /todos/99 -> 404
@app.put("/todos/{todo_id}")
def update_todo(todo_id: int, title: str, db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="todo not found")

    todo.title = title   # change in Python (tracked, not saved yet)
    db.commit()          # save the change
    db.refresh(todo)     # reload from the DB
    return {
        "message": "todo updated",
        "data": todo,
    }


# ============================================================
# D: DELETE  (remove data)
# ============================================================
# What is DELETE? Removing a row  ->  HTTP DELETE  ->  SQL DELETE
#
# FLOW:
#   client: DELETE /todos/1
#     1. FETCH the row; not found -> 404
#     2. db.delete(todo)   mark the row for removal (not removed yet)
#     3. db.commit()       SAVE: sends the DELETE, the row is gone for good
#     (no refresh: the row no longer exists, there is nothing to reload)
#
# TEST: DELETE /todos/1 -> 200 {"message": "todo deleted"}
#       DELETE /todos/1 again -> 404 (it is already gone)
#       GET /todos no longer lists it
@app.delete("/todos/{todo_id}")
def delete_by_id(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="todo not found")

    db.delete(todo)
    db.commit()
    return {
        "message": "todo deleted",
    }


# ============================================================
# FULL TRACE: how get_db works for ONE request   (e.g. GET /todos)
# ============================================================
#   1. Request GET /todos arrives.
#   2. FastAPI sees  db: Session = Depends(get_db)  and calls get_db().
#      get_db has `yield`, so it runs only up to the yield:
#           db = SessionLocal()      <- a new session is opened
#   3. The yielded session is passed into the route as `db`.
#   4. The route runs:  db.query(Todo).all()  -> rows come back.
#   5. The route returns its dict; FastAPI converts the Todo objects to JSON.
#   6. FastAPI resumes get_db() after the yield:
#           finally: db.close()      <- the session is closed (even if the route failed)
#   Next request -> steps 1 to 6 again with a NEW session.
#
# WHAT IS PASSED INTO THE FUNCTIONS? (3 different things, don't mix them up)
#   title: str   (create/update)  input from the client: a QUERY parameter
#   todo_id: int (read/update/delete)  input from the client: a PATH parameter
#   db: Session  NOT from the client: injected by FastAPI through Depends(get_db)
#   `todo` inside a route is a local variable: the row object fetched from the DB.
#   (In main.py, `todo: ToDo` was a Pydantic model for the request BODY. Here we use
#    simple query parameters. Real APIs send JSON and use a Pydantic model, see below.)
#
# NAMES THAT LOOK ALIKE
#   Todo  = SQLAlchemy model = the database TABLE  (this file)
#   ToDo  = Pydantic model   = the shape of request/response JSON  (main.py)
#
# POSSIBLE IMPROVEMENTS (later)
#   - accept a JSON body with a Pydantic model instead of ?title=...
#   - return a response_model (ex09) instead of the raw database object
#   - move the repeated "fetch by id or 404" lines into one helper function
# ============================================================
# INTERVIEW QUESTIONS (one-liners)
# ============================================================
# --- CRUD basics ---
# Q: What is CRUD with a database?
# A: Create, Read, Update, Delete rows: POST/INSERT, GET/SELECT, PUT/UPDATE, DELETE/DELETE.
#
# Q: Why does SQLAlchemy make the code clean and scalable?
# A: You work with Python classes and objects instead of SQL strings, the same code works
#    on other databases (SQLite -> PostgreSQL), and changes happen in one place (the model).
#
# Q: What is the SQLAlchemy CRUD flow?
# A: Open a session -> add/query/modify/delete objects -> commit to save -> close the session.
#
# --- Create ---
# Q: What do add, commit and refresh do?
# A: add = stage the new object; commit = save it permanently; refresh = reload it from the
#    DB (to get generated values like the id).
#
# Q: Why is refresh needed after commit?
# A: commit expires the object (its in-memory values are dropped), so returning it as-is gives
#    an EMPTY response ({"data": {}}) even though the row is saved. refresh re-reads the row
#    (one extra SELECT), filling the object with the saved values, including the DB-made id.
#
# Q: What happens without refresh?
# A: The row is still saved correctly; only the response is empty/incomplete.
#
# --- Read ---
# Q: Why use filter?
# A: To pick only the rows that match a condition (WHERE). Without it, query returns all rows.
#
# Q: all() vs first()?
# A: all() returns a list of every match; first() returns the first match or None.
#
# Q: Difference between filter and commit?
# A: filter SELECTS which rows you want (read side, changes nothing); commit SAVES changes
#    you made (write side). Reads need no commit.
#
# --- Update / Delete ---
# Q: How does update work in SQLAlchemy?
# A: Fetch the row, change its attribute (todo.title = ...), then commit. SQLAlchemy tracks
#    the change and sends the UPDATE.
#
# Q: What does delete do?
# A: db.delete(todo) marks the row for removal; db.commit() runs the DELETE for good.
#
# Q: What happens if you forget commit?
# A: add/modify/delete are never saved: the change is lost when the session closes.
#
# --- FastAPI side ---
# Q: What is HTTPException and why raise a 404?
# A: It stops the route and sends an error status + message; 404 tells the client the
#    todo does not exist (returning a normal dict would wrongly say 200 OK).
#
# Q: Why do we pass db: Session = Depends(get_db) into every function?
# A: Dependency injection: FastAPI creates a session per request, hands it to the route, and
#    closes it afterwards, so the route never manages connections itself.
#
# Q: What is get_db and how does it work (full trace)?
# A: A generator dependency: code before yield opens a session, the route uses it, code
#    after yield closes it. See "FULL TRACE" above.
#
# Q: Todo vs ToDo?
# A: Todo = SQLAlchemy model (a table); ToDo = Pydantic model (request/response shape).
