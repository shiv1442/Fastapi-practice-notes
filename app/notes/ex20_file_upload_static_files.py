# ============================================================
# 20. FILE UPLOAD AND STATIC FILES
# ============================================================
# Concept : let users UPLOAD a file (image, pdf, ...), save it in a folder on the
#           server, and let anyone VIEW it through a public URL.
#           Covers: upload files, serve images/files, interview questions.
# Install : pip install python-multipart     (needed to read uploaded files)
# Run     : uvicorn app.notes.ex20_file_upload_static_files:app --reload
# Test    : http://127.0.0.1:8000/docs  (steps at the bottom)
#
# ------------------------------------------------------------
# HOW TO REMEMBER IT:   a DROP BOX and a DISPLAY WINDOW
# ------------------------------------------------------------
#   uploads/ folder  = the box on the server where files are kept
#   POST /upload     = the slot where you DROP a file into the box   (UploadFile)
#   /files/...       = a window that SHOWS whatever is in the box     (StaticFiles mount)
#
#   Two tools, two jobs:
#       UploadFile   -> RECEIVE a file from the user and save it
#       StaticFiles  -> SERVE saved files back through a URL
#
# ------------------------------------------------------------
# THE FLOW
# ------------------------------------------------------------
#
#   UPLOAD (client -> server)
#   1. POST /upload   (the file is sent as multipart/form-data)
#   2. upload_file() receives it as an UploadFile object
#   3. the bytes are copied into  uploads/<filename>
#   4. the response contains  file_url  =  http://<host>/files/<filename>
#
#   VIEW (client -> server)
#   5. GET /files/<filename>          (browser, <img src=...>, mobile app)
#   6. the "/files" mount looks inside uploads/ and returns the file
#      with the right content type (a .png comes back as image/png)
#
#   The 4 steps in the code, in this order:
#       STEP 1  make sure the uploads/ folder exists
#       STEP 2  mount it as public static files at /files
#       STEP 3  upload API
#       STEP 4  get-file-URL API
# ============================================================
import os
import shutil

from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.staticfiles import StaticFiles

app = FastAPI()  # NOTE: FastAPI, not FasAPI

# ============================================================
# STEP 1: make sure the uploads folder exists
# ============================================================
#   MUST come before step 2: StaticFiles checks the folder when it is created and raises
#   RuntimeError: Directory 'uploads' does not exist  if it is missing (checked).
#   (os.makedirs(UPLOAD_DIR, exist_ok=True) does the same thing in one line.)
#   The folder is created where you run uvicorn from (a relative path).
UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

# ============================================================
# STEP 2: static file setup   (the "display window")
# ============================================================
#   URL:  http://127.0.0.1:8000/files/<filename>
#   app.mount(path, app, name) attaches a whole mini-app at a path.
#   StaticFiles(directory=...) is that mini-app: it serves files from a folder.
#   So every request under /files/... is handled by StaticFiles, which looks in uploads/.
#   This makes a public file path that can be given to a UI (<img src="/files/photo.png">).
#
#   What it does for you (checked):
#       GET /files/hello.txt   -> 200, the file, content-type text/plain
#       GET /files/pic.png     -> 200, the exact bytes, content-type image/png
#       GET /files/nothere.txt -> 404
#       GET /files/            -> 404 (no folder listing, so people cannot browse the folder)
#   name="files" is a label for this mount. It lets us build URLs without typing them:
#       request.url_for("files", path="photo.png")  ->  http://<host>:<port>/files/photo.png
app.mount("/files", StaticFiles(directory=UPLOAD_DIR), name="files")


# ============================================================
# STEP 3: UPLOAD FILE API   (the "drop box slot")
# ============================================================
#   file: UploadFile = File(...)
#       UploadFile  the type: an object that represents the uploaded file
#       File(...)   says "this comes from the uploaded form data"; the ... means REQUIRED
#       (no file sent -> FastAPI answers 422 "Field required" by itself, checked)
#
#   What an UploadFile gives you (checked):
#       file.filename      "photo.png"          the name the user's computer had
#       file.content_type  "image/png"          the type the client reported
#       file.size          8                    size in bytes
#       file.file          the actual file object (a SpooledTemporaryFile: kept in memory
#                          while small, moved to a temp file on disk when large)
#
#   Saving it:
#       open(file_path, "wb")             "wb" = write BINARY (images are not text)
#       shutil.copyfileobj(src, dst)      copies in small chunks, so a big file is never
#                                         loaded into memory all at once
#       the `with` block closes the saved file for us
#
#   This route is a plain `def` (not async): copying is blocking work, so FastAPI runs it
#   in a thread (see ex17). With `async def` you would write `data = await file.read()`.
#
#   THE FILE NAME IS USER INPUT, so we clean it with os.path.basename():
#       "../evil.txt" -> "evil.txt"
#   Without it, a file named "../evil.txt" is written OUTSIDE the uploads folder (checked:
#   it really escaped). This attack is called PATH TRAVERSAL.
#
#   file_url uses request.url_for(...) instead of a hard-coded "http://127.0.0.1:8000/..."
#   so it stays correct on any port or domain.
@app.post("/upload")
def upload_file(request: Request, file: UploadFile = File(...)):
    if not file.filename:  # safety net: FastAPI already answers 422 when no file is sent
        raise HTTPException(status_code=400, detail="File not selected")

    filename = os.path.basename(file.filename)  # strip any folder parts
    file_path = os.path.join(UPLOAD_DIR, filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {
        "message": "File Uploaded successfully",
        "fileName": filename,
        "content_type": file.content_type,
        "file_url": str(request.url_for("files", path=filename)),
    }


# ============================================================
# STEP 4: GET FILE URL API
# ============================================================
#   Give a file name, get its public URL, or 404 if the file is not there.
#   os.path.isfile (not exists) so a folder name like ".." does not count as a file.
#
#   NOTE: this route is at /file-url/{filename}, NOT /files/{filename}.
#   /files/... already belongs to the static mount from step 2, and the mount WINS (it was
#   added first), so a route on the same path would never run (checked).
#   The video version also had `files/{filename}` without the leading "/" and used
#   StaticFiles(...).serve_file(...), which does not exist (checked).
@app.get("/file-url/{filename}")
def get_file_url(filename: str, request: Request):
    file_path = os.path.join(UPLOAD_DIR, filename)  # NOTE: join the FILENAME, not just the folder

    if not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    return {
        "fileName": filename,
        "file_url": str(request.url_for("files", path=filename)),
    }


# ============================================================
# TEST IT IN SWAGGER   (http://127.0.0.1:8000/docs)
# ============================================================
#   1. POST /upload -> Try it out -> "Choose File" -> pick an image -> Execute
#      expect 200 {"message": "File Uploaded successfully", "fileName": "...", "file_url": "..."}
#   2. Copy file_url into the browser address bar -> the image opens
#   3. Look in the uploads/ folder next to where you ran uvicorn: the file is there
#   4. GET /file-url/{filename} -> your file name -> 200 with the URL; a wrong name -> 404
#
# WHAT I SAW (checked by running it):
#   upload a file                       -> 200, saved to uploads/, correct file_url
#   open file_url                       -> 200, exact same bytes, content-type image/png
#   missing file under /files/          -> 404
#   POST /upload with no file           -> 422 "Field required"
#   same file name uploaded twice       -> the second OVERWRITES the first
#   file named ../evil.txt              -> saved as uploads/evil.txt (basename), not outside
#   /file-url/<existing>  /  <missing>  -> 200 with URL  /  404
# ============================================================
# GOTCHAS (all hit while building this)
# ============================================================
#   - FasAPI()                     -> FastAPI()
#   - status-code=400              -> status_code=400          (a minus sign is a SyntaxError)
#   - `with open(...) as buffer`   -> needs a colon at the end: `as buffer:`
#   - the `with` block indented under `if not filename:` -> it sat AFTER the raise and could
#     never run. The save code must be at the normal level, below the if.
#   - filesname                    -> filename
#   - iF                           -> if
#   - @app.get("files/{filename}") -> needs a leading "/", and must not clash with the mount
#   - os.path.join(UPLOAD_DIR)     -> forgot the filename, so it only checked the folder
#   - "http://127.0.0.1:8000/..." hard-coded -> breaks on another port; use request.url_for
#   - python-multipart missing     -> uploads cannot be read
# ============================================================
# REAL APPS ALSO DO
# ============================================================
#   - keep users from overwriting each other: save as a unique name (e.g. a uuid + the
#     original extension) and store the original name in the database
#   - check the file TYPE (content_type / extension) and limit the SIZE (this code limits
#     nothing; check file.size or limit it in the web server)
#   - never serve uploads from a place where the server could run them as code
#   - store big or many files in object storage (e.g. S3) instead of the server's disk
# ============================================================
# INTERVIEW QUESTIONS (one-liners)
# ============================================================
# --- Upload ---
# Q: How do you upload a file in FastAPI?
# A: Declare a parameter  file: UploadFile = File(...)  in a POST route, then read file.file
#    (or await file.read()) and save it. It needs python-multipart installed.
#
# Q: What is UploadFile?
# A: A FastAPI/Starlette object for an uploaded file with .filename, .content_type, .size and
#    .file (the file itself, kept in memory while small and spooled to disk when large).
#
# Q: UploadFile vs bytes?
# A: bytes reads the whole file into memory; UploadFile spools big files to disk and gives you
#    the file-like object, so it suits large files and has metadata (name, type).
#
# Q: What is multipart/form-data and why python-multipart?
# A: The request format browsers use to send files (and form fields) in one request;
#    python-multipart is the library FastAPI uses to parse it.
#
# Q: What does File(...) mean?
# A: The parameter comes from the uploaded form data, and ... means required (no file -> 422).
#
# Q: What does shutil.copyfileobj do and why use it?
# A: Copies from one file object to another in chunks, so large files are not loaded into
#    memory all at once.
#
# Q: Why open the saved file with "wb"?
# A: "wb" = write binary; images, PDFs and other non-text files must be written as bytes.
#
# --- Static files ---
# Q: What are static files and how do you serve them?
# A: Files that are sent as they are (images, CSS, JS, uploads). Mount StaticFiles on a path:
#    app.mount("/files", StaticFiles(directory="uploads"), name="files").
#
# Q: What does app.mount do?
# A: Attaches a separate mini-app at a path; every request under that path goes to it. A
#    mount added before a route on the same path takes priority over the route.
#
# Q: Why create the uploads folder before mounting?
# A: StaticFiles raises RuntimeError if the directory does not exist when it is created.
#
# Q: Why use request.url_for instead of hard-coding the URL?
# A: It builds the URL from the current request, so it is right on any host or port.
#
# --- Security ---
# Q: What are the security risks of file upload?
# A: Path traversal (a name like ../x.txt writing outside the folder: use os.path.basename),
#    overwriting other users' files, huge files, and dangerous file types.
#
# Q: How do you stop users from overwriting files?
# A: Save with a unique generated name (uuid) and keep the original name separately.
