# ============================================================
# 19. OAUTH2 + JWT + PASSWORD HASHING   (production-style login)
# ============================================================
# Concept : ex18 was the simple version. This is the REAL-WORLD version:
#           passwords are stored HASHED, login uses the standard OAuth2 form,
#           and the token travels in the standard  Authorization: Bearer  header.
#           Covers: OAuth2, password hashing, JWT use, token validation,
#           OAuth2PasswordBearer, secure routes, interview questions.
# Install : pip install python-jose "passlib[bcrypt]" python-multipart
#           pip install "bcrypt==4.0.1"        <- REQUIRED, see GOTCHA 1 at the bottom
# Run     : uvicorn app.notes.ex19_oauth2_jwt_password_hashing:app --reload
# Test    : http://127.0.0.1:8000/docs -> click "Authorize" (steps at the bottom)
#
# ------------------------------------------------------------
# HOW TO REMEMBER THE FLOW:    HASH  ->  LOGIN  ->  TOKEN  ->  USE
# ------------------------------------------------------------
# Same hotel as ex18, with one new idea:
#
#   Hotel                                         API
#   -------------------------------------------   ------------------------------------------
#   Hotel never keeps your real password; it      HASH: the database stores only a scrambled
#   keeps only a FINGERPRINT of it                fingerprint (hash) of the password
#   Check-in: you say your secret, they take a    LOGIN: POST /login, the server hashes what
#   fingerprint and compare with the saved one    you typed and compares it with the saved hash
#   Match -> you get a KEY CARD                   TOKEN: the server returns a signed JWT
#   Every door only reads the card                USE: send  Authorization: Bearer <token>
#
#   One line to memorise:
#       "Store a HASH, LOGIN to get a TOKEN, USE the token as a BEARER."
#
# ------------------------------------------------------------
# WHAT IS NEW COMPARED TO ex18
# ------------------------------------------------------------
#                       ex18 (simple)                 ex19 (real-world)
#   password storage    plain text in the code        HASHED (bcrypt), never readable
#   login input         ?username=..&password=.. URL  a FORM body (OAuth2PasswordRequestForm)
#   token is sent in    a header called `token`       Authorization: Bearer <token>
#   who reads token     our own Header(None) code     OAuth2PasswordBearer (built in)
#   Swagger             paste token into a field      "Authorize" button (login once, works everywhere)
#   the JWT itself      same: header.payload.signature, signed, with sub + exp
#
# ------------------------------------------------------------
# THE FULL FLOW, and which piece does each step
# ------------------------------------------------------------
#
#   CLIENT (Swagger / app)                              SERVER (this file)
#   ------------------------------------------------------------------------------
#   SETUP (once, when the user is created / signs up)
#                                                       hash_password("1234") ->
#                                                       "$2b$12$..." stored in fake_user_db
#
#   PHASE 1: LOGIN
#   1. POST /login   form: username=admin&password=1234 -> login()  reads the form
#                                                       2. find the user by username
#                                                       3. verify_password(typed, stored hash)
#                                                          (no user / no match -> 400, stop)
#                                                       4. create_token() -> signed JWT
#   <---- 5. {"access_token": "<jwt>", "token_type": "bearer"}
#   6. keep the token
#
#   PHASE 2: USE
#   7. GET /protected   header: Authorization: Bearer <jwt>
#                                                       8. oauth2_scheme   pulls the token out of
#                                                          the header (no header -> 401)
#                                                       9. verify_token()  checks signature + expiry
#                                                          + that "sub" exists (else 401)
#                                                      10. protected_data() runs with the username
#   <---- 11. 200 + data
#
#   Phase 1 = login() + verify_password() + create_token()
#   Phase 2 = oauth2_scheme + verify_token() + protected_data()
# ============================================================
from datetime import datetime, timedelta, timezone

from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import jwt
from passlib.context import CryptContext

app = FastAPI()

# ============================================================
# 1. CONFIG
# ============================================================
# SECRET_KEY: signs and verifies tokens. Whoever has it can forge tokens, so real apps read
#             it from an environment variable (generate one with: openssl rand -hex 32).
# ALGORITHM : HS256 = one shared secret signs AND verifies (simple, fine for one app).
#             RS256 = private key signs / public key verifies (production, many services).
#             ES256 = like RS256 on elliptic curves (smaller, faster keys).
# ------------------------------------------------------------
SECRET_KEY = "mysecret"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRY_MINUTES = 30

# ============================================================
# 2. PASSWORD HASHING   (why: never store real passwords)
# ============================================================
#   If the database leaks, the thief gets only hashes, not usable passwords.
#
#   Hashing is NOT encryption:
#       encryption = reversible (with the key you get the original back)
#       hashing    = ONE-WAY    (you can never get the password back from the hash)
#
#   bcrypt (the algorithm used here) is made for passwords:
#       - SALTED: a random value is mixed in, so the SAME password gives a DIFFERENT hash
#         every time (checked: hashing "1234" twice gave two different strings).
#       - SLOW on purpose, so guessing millions of passwords is expensive.
#
#   A bcrypt hash always looks like this (60 characters, checked):
#       $2b$12$<22-char salt><31-char hash>
#        |  |
#        |  +-- cost factor 12 (higher = slower = safer)
#        +----- bcrypt version
#   The salt is stored INSIDE the hash, so verify() can re-hash the typed password with the
#   same salt and compare. That is how the comparison works without storing the password.
#
#   CryptContext(schemes=["bcrypt"]): passlib's manager. Note `schemes` (not "schemas")
#   and `bcrypt` (not "bycrypt").
# ------------------------------------------------------------
pwd_context = CryptContext(schemes=["bcrypt"])


def hash_password(password: str):
    return pwd_context.hash(password)             # plain password -> "$2b$12$..."


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)  # True / False


# Dummy user "database". A real app reads this from a real database.
# Only the HASH is stored; the text "1234" appears here only to create it.
fake_user_db = {
    "admin": {
        "username": "admin",
        "hashed_password": hash_password("1234"),
    }
}

# ============================================================
# 3. OAUTH2 SETUP
# ============================================================
#   What is OAuth2? A standard way to log in and then use a token. Two parts we use:
#     - the client sends credentials to a "token URL" and gets back an ACCESS TOKEN
#     - the client then sends that token on every request as  Authorization: Bearer <token>
#   "Bearer" means: whoever BEARS (holds) this token gets in, so keep it secret.
#
#   OAuth2PasswordBearer(tokenUrl="login") does TWO jobs:
#     1. At request time: reads the  Authorization: Bearer <token>  header and hands the
#        plain token string to your function. No header (or not "Bearer") -> 401
#        "Not authenticated". (checked: the word "bearer" in lowercase also works)
#     2. For Swagger: tells it WHERE to log in (tokenUrl) so it can show the "Authorize"
#        button. tokenUrl must match the login route's path.
#   It does NOT check that the token is valid. It only extracts it. Checking is
#   verify_token's job.
# ------------------------------------------------------------
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")  # called "oauth2_schema" in the video


# ============================================================
# 4. CREATE TOKEN   (Phase 1, step 4)
# ============================================================
#   Payload (the data inside the token):
#       sub = subject: WHO the token is for      exp = expiry time
#   jwt.encode(payload, SECRET_KEY, algorithm=) signs it and returns "xxxx.yyyy.zzzz".
#   The payload is only encoded, NOT encrypted: anyone can read it. No secrets inside.
# ------------------------------------------------------------
def create_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRY_MINUTES)
    to_encode.update({
        "exp": expire,
    })
    token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return token


# ============================================================
# 5. LOGIN API   (Phase 1, steps 1 to 5)
# ============================================================
#   POST /login   with a FORM body not JSON, not the URL():
#       username=admin&password=1234
#   OAuth2PasswordRequestForm = FastAPI's ready-made reader for that standard form.
#   It provides: .username  .password  and also .scopes .client_id .client_secret .grant_type
#   (needs the python-multipart package to read form data).
#
#   One error message for BOTH "no such user" and "wrong password", so an attacker
#   cannot find out which usernames exist.
#   The response {"access_token": ..., "token_type": "bearer"} is the OAuth2 standard shape.
#   (400 is used here as in the video; FastAPI's docs use 401 plus a
#    "WWW-Authenticate: Bearer" header. You will see both.)
# ------------------------------------------------------------
@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = fake_user_db.get(form_data.username)
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=400,
            detail="Invalid username or password",
        )
    access_token = create_token({
        "sub": user["username"],
    })
    return {
        "access_token": access_token,
        "token_type": "bearer",
    }


# ============================================================
# 6. VERIFY TOKEN   (Phase 2, steps 8 and 9)   <- "how to check token validation"
# ============================================================
#   Depends(oauth2_scheme) -> gives us the raw token from the Authorization header.
#   jwt.decode(...) then checks, in one call:
#       a) the SIGNATURE is genuine  (not edited, made with our SECRET_KEY)
#       b) the token is NOT EXPIRED  (exp has not passed)
#   Any failure raises jwt.JWTError (bad signature, expired, garbage text...) -> 401.
#   Then we also check the payload really has a "sub" (a validly signed token without
#   one is still rejected).
#   algorithms=[ALGORITHM] is a LIST of algorithms we are willing to accept.
#   Returns the username, which the route receives.
# ------------------------------------------------------------
def verify_token(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")

        if username is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid token",
            )
        return username
    except jwt.JWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid token",
        )


# ============================================================
# 7. PROTECTED API   (Phase 2, steps 10 and 11)
# ============================================================
#   Depends(verify_token) runs first (dependency injection, see ex12).
#   If it raises 401 this function never runs. `username` is what verify_token returned.
#   Any route can be protected the same way: just add  username = Depends(verify_token).
# ------------------------------------------------------------
@app.get("/protected")
def protected_data(username: str = Depends(verify_token)):
    return {
        "message": "Access Granted",
        "user": username,
    }


# ============================================================
# TEST IT IN SWAGGER   (http://127.0.0.1:8000/docs)
# ============================================================
#   1. Click the green "Authorize" button (top right).
#   2. username = admin, password = 1234 -> Authorize. Swagger calls POST /login for you,
#      keeps the token, and adds the Bearer header to every later request.
#   3. GET /protected -> Try it out -> Execute -> 200 {"message": "Access Granted", ...}
#   (Do NOT paste a token by hand and do not add quotes or the word "Bearer" yourself here.)
#
#   Same thing with curl:
#     curl -X POST http://127.0.0.1:8000/login -d "username=admin&password=1234"
#     curl http://127.0.0.1:8000/protected -H "Authorization: Bearer <paste_token_here>"
#
# WHAT I SAW (checked by running it):
#   login, right password                  -> 200 {"access_token": "...", "token_type": "bearer"}
#   login, wrong password / unknown user   -> 400 "Invalid username or password"
#   login the OLD way (?username=&password= in the URL) -> 422 (it needs a form body now)
#   /protected with Bearer token           -> 200 {"message": "Access Granted", "user": "admin"}
#   /protected, no Authorization header    -> 401 "Not authenticated"   (oauth2_scheme)
#   /protected, header  token: <token>     -> 401 "Not authenticated"   (wrong header, as in ex18)
#   /protected, garbage token              -> 401 "Invalid token"       (verify_token)
#   /protected, expired token              -> 401 "Invalid token"
#   /protected, signed with another secret -> 401 "Invalid token"
#   /protected, valid signature but no sub -> 401 "Invalid token"
#
# 401 vs 400 here:  "Not authenticated" = no usable Bearer header at all (oauth2_scheme).
#                   "Invalid token"     = a token was sent but failed the checks (verify_token).
# ============================================================
# GOTCHAS (all hit while building this)
# ============================================================
#   1. SERVER CRASHES AT START with:
#        ValueError: password cannot be longer than 72 bytes
#        (and "module 'bcrypt' has no attribute '__about__'")
#      The message is misleading. passlib 1.7.4 is old and does not work with bcrypt 5.x.
#      Fix:   pip install "bcrypt==4.0.1"
#      (FastAPI's current docs use the newer `pwdlib` package with Argon2 for hashing,
#       and PyJWT instead of python-jose. The ideas are identical; only the imports differ.)
#   2. Typos that break it:  CryptoContext -> CryptContext,  schemas= -> schemes=,
#      "bycrypt" -> "bcrypt",  HTTP_Exception -> HTTPException,  status-code= -> status_code=,
#      a missing closing quote in "bearer".
#   3. python-multipart must be installed or the form login cannot be read.
#   4. Login with ?username=..&password=.. in the URL no longer works (422): it is a FORM now.
#   5. verify_password(plain, hashed): the plain password goes FIRST.
# ============================================================
# REAL APPS ALSO DO
# ============================================================
#   - users in a real database; SECRET_KEY from an environment variable; HTTPS only
#   - a token cannot be cancelled before it expires, so keep lifetimes short (+ refresh tokens)
#   - look at the token's `sub` to load the full user from the database
# ============================================================
# INTERVIEW QUESTIONS (one-liners)
# ============================================================
# --- OAuth2 ---
# Q: What is OAuth2?
# A: A standard for logging in and using access tokens: the client gets an access token from
#    a token URL, then sends it as "Authorization: Bearer <token>" on every request.
#
# Q: What does "Bearer" mean?
# A: Whoever bears (holds) the token gets access, so it must be kept secret and sent over HTTPS.
#
# Q: What is OAuth2PasswordBearer?
# A: A FastAPI helper that reads the Bearer token from the Authorization header (401 if missing)
#    and tells Swagger the login URL (tokenUrl) so it shows the Authorize button. It extracts
#    the token; it does not validate it.
#
# Q: What is OAuth2PasswordRequestForm?
# A: A ready-made dependency that reads the standard login FORM (username, password, ...).
#    It needs python-multipart.
#
# Q: What is tokenUrl?
# A: The path of the login endpoint that issues tokens; Swagger posts credentials there.
#
# --- Password hashing ---
# Q: Why is password hashing used?
# A: So the database never holds real passwords; if it leaks, attackers get only one-way hashes.
#
# Q: Hashing vs encryption?
# A: Encryption can be reversed with a key; hashing is one-way and cannot be reversed.
#
# Q: What is a salt and why does bcrypt use one?
# A: A random value mixed into each hash, so identical passwords give different hashes and
#    precomputed (rainbow) tables are useless. It is stored inside the hash itself.
#
# Q: How does verify work if the hash cannot be reversed?
# A: It hashes the typed password again with the salt stored in the saved hash and compares
#    the results.
#
# Q: Why is bcrypt slow on purpose?
# A: To make brute-force guessing very expensive for an attacker.
#
# --- JWT and validation ---
# Q: What is the use of JWT?
# A: A signed token proving who the user is, so the server needs no session and does not ask
#    for the password again. It carries claims like sub (who) and exp (expiry).
#
# Q: How do you check a token is valid?
# A: jwt.decode verifies the signature (not tampered) and exp (not expired); raise 401 on
#    JWTError; then confirm the payload has the expected claim (sub).
#
# Q: Is the JWT payload encrypted?
# A: No, only base64-encoded and readable by anyone; the signature only prevents tampering.
#
# Q: What happens when the token expires?
# A: jwt.decode fails, the server returns 401, and the user must log in again.
#
# Q: Why one error message for wrong user and wrong password?
# A: So an attacker cannot learn which usernames exist.
#
# Q: 401 vs 403?
# A: 401 = not authenticated (no or invalid token); 403 = authenticated but not allowed.
