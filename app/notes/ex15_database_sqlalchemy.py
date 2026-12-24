# ============================================================
# 15. DATABASE INTEGRATION: SQLAlchemy (part 2)
# Concept : SQLAlchemy is an ORM (Object Relational Mapper). You describe
#           tables as Python classes and talk to the DB with Python objects,
#           so you do NOT write raw SQL.
#           Covers: what is SQLAlchemy, install, setup DB, model (table),
#           create table in DB, connect FastAPI with DB, interview Qs.
# Install : pip install sqlalchemy
# Run     : uvicorn app.notes.ex15_database_sqlalchemy:app --reload
# Try     : GET /  -> {"message": "DB connected Fine"}
# STATUS  : part 2 (setup + model + session). CRUD routes come next.
# ============================================================
#
#  HOW THE PIECES FIT
#
#   +-----------+    +----------+    +----------------+    +-----------+
#   | create_   |    | Session  |    | Base + Model   |    |  test.db  |
#   | engine    |    | Local    |    | (Todo class)   |    |  (file)   |
#   | = the DB  |--->| = makes  |    | = table in     |    |           |
#   | connection|    | sessions |    |   Python       |    |           |
#   +-----------+    +----------+    +----------------+    +-----------+
#         |                |                  |
#         |                |                  +--> Base.metadata.create_all(engine)
#         |                |                       creates the table in the DB
#         |                +--> get_db() gives each request its own session
#         |                     (Depends(get_db)), closed after the response
#         +--> engine is what every session talks through
#
#   engine         = the connection to the database (made once)
#   sessionmaker   = a factory; every call SessionLocal() gives a new session
#   Session        = one "conversation" with the DB (query, add, commit)
#   declarative_base() = the parent class all models inherit from
# ============================================================
from fastapi import FastAPI, Depends                      # NOTE: Session is NOT in fastapi
from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.orm import sessionmaker, declarative_base, Session  # Session lives HERE

app = FastAPI()

# ------------------------------------------------------------
# DB URL syntax:   dialect+driver://username:password@host:port/database
#   SQLite examples:
#     sqlite:///./test.db      3 slashes = file in the CURRENT folder (relative)
#     sqlite:////abs/path.db   4 slashes = absolute path
#     sqlite:///:memory:       temporary DB in RAM, gone when the program ends
#   Other databases, same shape:
#     postgresql://user:password@localhost:5432/mydb
#   NOTE: it is "sqlite", not "sqllite" (a typo raises NoSuchModuleError).
# ------------------------------------------------------------
DATABASE_URL = "sqlite:///./test.db"

# ------------------------------------------------------------
# create_engine(): creates the DB connection (the "engine"). Common params:
#   url            -> where the DB is (DATABASE_URL above)
#   echo=True      -> print every SQL statement it runs (great for learning)
#   connect_args   -> extra args passed to the DB driver (a dict, so use ":")
#                     {"check_same_thread": False} is needed for SQLite only,
#                     same reason as in ex14 (FastAPI uses threads)
#   pool_size / max_overflow / pool_pre_ping -> connection pooling
#                     (used with servers like PostgreSQL, not needed for SQLite)
# ------------------------------------------------------------
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # NOTE: ":" not "="
)

# sessionmaker(): a FACTORY. SessionLocal() returns a new Session bound to the engine.
# A session is what you use to run operations (query, add, commit) on the DB.
SessionLocal = sessionmaker(bind=engine)

# declarative_base(): returns the base class. Every model (table) inherits it,
# so SQLAlchemy can keep track of all tables in Base.metadata.
Base = declarative_base()


# ------------------------------------------------------------
# MODEL = a table written as a Python class.
#   class      -> table      |  Column(...)  -> a column
#   attribute  -> column     |  one object   -> one row
# ------------------------------------------------------------
class Todo(Base):
    __tablename__ = "todos"          # the table's name in the database

    id = Column(Integer, primary_key=True, index=True)  # unique id; index = faster lookups
    title = Column(String)
    completed = Column(String)         # NOTE: lowercase, same style as the other columns


# Create the table in the DB (only if it does not exist yet).
Base.metadata.create_all(bind=engine)


# ------------------------------------------------------------
# DEPENDENCY: one DB session per request (this is the Depends topic, ex12).
#   open a session -> `yield` it to the route -> close it afterwards.
#   `finally` guarantees it is closed even if the route raises an error.
# ------------------------------------------------------------
#
# WHAT IS `yield` AND HOW DOES IT WORK?
#   `return` hands back a value and the function ENDS. Nothing after it runs.
#   `yield`  hands back a value and PAUSES the function. It can RESUME later
#            from the exact same line. A function containing `yield` is a
#            GENERATOR function: calling it runs nothing yet, it just gives you
#            a generator object.
#
#   Plain Python:
#       def gen():
#           print("setup")          # runs on the 1st next()
#           yield "VALUE"           # pauses here, gives "VALUE" out
#           print("cleanup")        # runs on the 2nd next()
#       g = gen()                   # nothing printed yet
#       next(g)                     # prints "setup", returns "VALUE"
#       next(g)                     # prints "cleanup", then StopIteration (finished)
#
#   In FastAPI, a dependency with `yield` = setup + cleanup in ONE function:
#
#       1. request arrives
#       2. FastAPI runs get_db() up to `yield`      -> SessionLocal() opens a session
#       3. the yielded value (db) is injected into the route
#       4. the route runs and returns its result
#       5. FastAPI resumes get_db() after `yield`   -> `finally: db.close()` runs
#
#   Checked: the cleanup (step 5) ran after a normal 200, after a raised
#   HTTPException (404), and even after a crash (500), because of `finally`.
#   It runs once per request, so every request gets its own fresh session.
#
#   Why not just `return db`? Nothing after `return` can run, so the session
#   would never be closed (connection leak). `yield` gives a place for cleanup.
#   Why `try/finally`? So the cleanup runs even when the route raises an error.
def get_db():
    db = SessionLocal()
    try:
        yield db          # the route receives this session
    finally:
        db.close()        # runs after the route finishes, always


@app.get("/")
def home(db: Session = Depends(get_db)):
    return {
        "message": "DB connected Fine",
    }


# ============================================================
# GOTCHAS (all of these were hit while writing this topic)
# ============================================================
# - "sqllite:///..."              -> use "sqlite:///..."
# - {"check_same_thread"=False}   -> a dict needs ":" -> {"check_same_thread": False}
# - from fastapi import Session   -> ImportError. Session comes from sqlalchemy.orm
# - Text used but not imported    -> add Text to `from sqlalchemy import ...`
# - a space before `Base =` / `class Todo` -> IndentationError; keep top-level code at column 0
# - An existing test.db keeps its OLD table: create_all() never alters a table that already
#   exists. If you change a model's columns, delete test.db (or use migrations / Alembic).
# ============================================================
# INTERVIEW QUESTIONS (one-liners)
# ============================================================
# Q: What is SQLite?
# A: A lightweight, file-based database for small applications; built into Python.
#
# Q: What is SQLAlchemy?
# A: Python's most popular ORM: maps Python classes to database tables so you don't write SQL.
#    (It works with many databases, not only SQLite.)
#
# Q: What is an ORM?
# A: Object Relational Mapper: a way to interact with the DB through Python code
#    (classes and objects) instead of writing SQL queries.
#
# Q: What does create_engine do?
# A: Creates the connection to the database from a URL; takes options like echo,
#    connect_args and pool_size.
#
# Q: What is the DB URL syntax?
# A: dialect+driver://user:password@host:port/database; for SQLite "sqlite:///./test.db".
#
# Q: What is sessionmaker?
# A: A factory that produces Session objects bound to the engine; call SessionLocal() per request.
#
# Q: What is a Session?
# A: One conversation with the database: you query, add and commit through it.
#
# Q: What is declarative_base?
# A: The base class for all models; it records every table so create_all can build them.
#
# Q: How does a model become a table?
# A: Base.metadata.create_all(bind=engine) creates every missing table from the model classes.
#
# Q: What is yield?
# A: Like return, it gives a value back, but it PAUSES the function instead of ending it, so
#    the function can resume later from the same line. A function with yield is a generator.
#
# Q: Difference between return and yield?
# A: return ends the function (nothing after it runs); yield pauses it and code after the
#    yield runs when the function is resumed.
#
# Q: How does yield work in a FastAPI dependency?
# A: Code before yield = setup (open session); the yielded value is injected into the route;
#    code after yield = cleanup (close session), run after the route finishes.
#
# Q: Why try/finally around yield?
# A: So cleanup (db.close()) runs even if the route raises an exception.
#
# Q: Why get_db with yield and Depends?
# A: Gives each request its own session and always closes it afterwards (finally), so no
#    connection leaks.
#
# Q: SQLite vs SQLAlchemy?
# A: SQLite is the database (a file, raw SQL); SQLAlchemy is the library on top that gives
#    clean Python code and lets you switch databases (e.g. to PostgreSQL) easily.
