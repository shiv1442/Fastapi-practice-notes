# ============================================================
# 14. DATABASE INTEGRATION: SQLite (part 1)
# Concept : connect FastAPI to a database so data survives a
#           server restart (our earlier lists lived only in memory).
#           Covers: what is SQLite, setup DB, connect FastAPI with
#           DB, SQLite vs SQLAlchemy (and why we move to SQLAlchemy).
# Run     : uvicorn app.notes.ex14_database_sqlite:app --reload
# Try     : GET /  -> {"message": "SQLite Connected fine"}
#           A file called test.db appears in the folder you ran uvicorn from.
# STATUS  : part 1 only (connect + create table). CRUD routes come next.
# ============================================================
#
#  HOW THE PIECES FIT
#
#   +---------+      +-------------+      +--------------+      +----------+
#   | FastAPI | ---> | connection  | ---> |    cursor    | ---> | test.db  |
#   |  route  |      |   (conn)    |      | runs the SQL |      |  (file)  |
#   +---------+      +-------------+      +--------------+      +----------+
#                     commit() saves  <--- execute(sql)
#
#   conn   = the open line to the database file
#   cursor = the object that actually executes SQL queries
#   commit = save the changes permanently (without it, changes are lost)
# ============================================================
import sqlite3

from fastapi import FastAPI

app = FastAPI()

# ------------------------------------------------------------
# 1. CONNECT: pass the database file path (created if missing).
#    check_same_thread=False: FastAPI runs normal `def` routes in a
#    thread pool, but by default a SQLite connection may only be used
#    by the thread that created it. This lifts that restriction.
# ------------------------------------------------------------
conn = sqlite3.connect("test.db", check_same_thread=False)
cursor = conn.cursor()  # object used to run SQL queries

# ------------------------------------------------------------
# 2. EXECUTE a query: create the table only if it does not exist.
#    NOTE: it is PRIMARY KEY. A typo like PRIMERY KEY raises NO error: SQLite
#    reads "INTEGER PRIMERY KEY" as an odd column TYPE name, so the column is
#    NOT a primary key and ids come out as NULL instead of 1, 2, 3...
#    Also: an existing test.db keeps its old table (CREATE TABLE IF NOT
#    EXISTS skips it), so delete test.db after fixing the typo.
# ------------------------------------------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS todos(
        id INTEGER PRIMARY KEY,
        title TEXT,
        completed TEXT
    )
""")

# ------------------------------------------------------------
# 3. COMMIT: save the change to the database file.
# ------------------------------------------------------------
conn.commit()


@app.get("/")
def home():
    return {
        "message": "SQLite Connected fine",
    }


# ============================================================
# SQLite vs SQLAlchemy
# ============================================================
# SQLite
#   - A lightweight database that stores everything in ONE file (test.db).
#   - Built into Python (the sqlite3 module): nothing extra to install.
#   - You write raw SQL strings yourself: cursor.execute("SELECT ...").
#
# SQLAlchemy
#   - An ORM (Object Relational Mapper): a Python library that sits on top of a
#     database (SQLite, PostgreSQL, MySQL, ...) and lets you work with Python
#     classes/objects instead of SQL strings.
#   - Must be installed:  pip install sqlalchemy
#   - Cleaner code; with SQLite it gets messy fast.
#
# Rule of thumb: if you want to write SQL yourself, use sqlite3.
#                If you want clean Python code (we do), use SQLAlchemy.
# ============================================================
# INTERVIEW QUESTIONS (one-liners)
# ============================================================
# Q: What is SQLite?
# A: A lightweight, file-based database built into Python; no server or install needed.
#
# Q: What is check_same_thread=False?
# A: Lets the connection be used from other threads. FastAPI runs sync routes in a thread
#    pool, and SQLite blocks that by default.
#
# Q: What do connection, cursor and commit do?
# A: connection = link to the DB file; cursor = runs SQL; commit = saves the changes.
#
# Q: What is an ORM?
# A: Object Relational Mapper: maps tables to Python classes and rows to objects, so you
#    write Python instead of raw SQL.
#
# Q: What is SQLAlchemy?
# A: Python's most popular ORM / SQL toolkit; works with SQLite, PostgreSQL, MySQL, etc.
#
# Q: SQLite vs SQLAlchemy?
# A: SQLite is the database (a file) and needs raw SQL; SQLAlchemy is a library on top of
#    a database that gives clean Python code. They are not alternatives at the same level.
#
# Q: Why use SQLAlchemy instead of raw sqlite3 queries?
# A: Cleaner, easier-to-maintain code, switch databases (SQLite -> PostgreSQL) without
#    rewriting queries, and safer queries (parameter binding helps prevent SQL injection).
#
# Q: Why use a database instead of a Python list?
# A: A list lives in memory and is lost on restart; a database persists the data.
