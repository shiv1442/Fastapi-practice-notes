# FastAPI Learning Notes

My notes while learning FastAPI from a video tutorial. Each topic is a small, runnable
file with the flow explained in comments, test steps, and interview one-liners.

## Setup

```bash
python3 -m venv fenv
source fenv/bin/activate
pip install -r requirements.txt
```

## Run any topic

Every file in `app/notes/` runs on its own:

```bash
uvicorn app.notes.ex04_query_params:app --reload
```

Then open <http://127.0.0.1:8000/docs> (Swagger UI) to try the routes.
Run commands from this folder (the one that contains `app/`).

## Topics

| # | File | Topic |
|---|------|-------|
| 1 | `ex01_hello_world.py` | First FastAPI app |
| 2 | `ex02_get_endpoints.py` | GET endpoints |
| 3 | `ex03_dynamic_routes.py` | Dynamic (path parameter) routes |
| 4 | `ex04_query_params.py` | Query parameters |
| 5 | `ex05_request_body.py` | Request body |
| 6 | `ex06_pydantic_validation.py` | Pydantic validation |
| 7 | `ex07_nested_pydantic.py` | Nested Pydantic models |
| 8 | `ex08_path_query_body.py` | Path + query + body combined |
| 9 | `ex09_response_models.py` | Response models |
| 10 | `ex10_status_codes_errors.py` | Status codes, custom responses, basic errors |
| 11 | `ex11_exception_handling.py` | HTTPException, custom exceptions, global handler |
| 12 | `ex12_dependency_injection.py` | Dependency injection (`Depends`) |
| 13 | `ex13_middleware.py` | Middleware |
| 14 | `ex14_database_sqlite.py` | Database: SQLite |
| 15 | `ex15_database_sqlalchemy.py` | Database: SQLAlchemy |
| 16 | `ex16_crud_with_database.py` | CRUD API with a database |
| 17 | `ex17_async_programming.py` | Async programming (`async` / `await`) |
| 18 | `ex18_authentication_jwt.py` | Login with a JWT token |
| 19 | `ex19_oauth2_jwt_password_hashing.py` | OAuth2 + JWT + password hashing |
| 20 | `ex20_file_upload_static_files.py` | File upload and static files |

## Other files

- `app/main.py`: the Todo CRUD app (in memory) plus a longer interview-prep Q&A section.
- `app/kuch.py`: my raw scratch notes, exactly as I typed them while watching the video.

## Note on bcrypt

`requirements.txt` pins `bcrypt==4.0.1`. `passlib` 1.7.4 crashes at startup with
`bcrypt` 5.x, with a misleading error: `password cannot be longer than 72 bytes`.
