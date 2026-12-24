# ============================================================
# 18. AUTHENTICATION BASICS: LOGIN + JWT TOKEN
# ============================================================
# Concept : prove WHO you are once (login), get a TOKEN, then show that token on
#           every later request instead of sending your password again.
#           Covers: authentication, JWT intro, token-based auth, login API,
#           protected route, authorized vs unauthorized (401), interview Qs.
# Install : pip install python-jose        (see "Library note" at the bottom)
# Run     : uvicorn app.notes.ex18_authentication_jwt:app --reload
# Test    : steps and common mistakes are written right under the routes
#
# ------------------------------------------------------------
# HOW TO REMEMBER THE FLOW:   LOGIN  ->  TOKEN  ->  USE
# ------------------------------------------------------------
# Think of a HOTEL:
#
#   Hotel                               API
#   ---------------------------------   --------------------------------------
#   Reception checks your ID once       POST /login checks username + password
#   They give you a KEY CARD            the server gives you a TOKEN
#   Each door only reads the card       each protected route only checks the token
#   (nobody asks for your ID again)     (your password is not sent again)
#   Card stops working after checkout   the token EXPIRES after 30 minutes
#   A fake / edited card is rejected    a tampered token fails the SIGNATURE check
#
#   Three words:  LOGIN (get the card)  ->  TOKEN (keep the card)  ->  USE (show the card)
#
# ------------------------------------------------------------
# THE FULL FLOW (8 steps), and which function does each step
# ------------------------------------------------------------
#
#   CLIENT (Swagger / browser / mobile app)              SERVER (this file)
#   ------------------------------------------------------------------------------
#   PHASE 1: LOGIN (once)
#
#   1. POST /login?username=admin&password=1234  ---->   login()
#                                                        2. check username + password
#                                                           (wrong -> 401, stop here)
#                                                        3. create_token(): build the
#                                                           token and SIGN it
#   <---- 4. {"access_token": "<the token>"}
#   5. keep the token
#
#   PHASE 2: USE THE TOKEN (every protected request)
#
#   6. GET /secure  + header  token: <the token>  ---->  verify_token()  (via Depends)
#                                                        7. check the SIGNATURE is genuine
#                                                           and the token is not EXPIRED
#   <---- 8. 200 + data        (or 401 Unauthorized if step 7 fails)
#
#   Phase 1 = login() + create_token()        Phase 2 = verify_token() + secure_data()
#
# ------------------------------------------------------------
# WHAT IS AUTHENTICATION?
# ------------------------------------------------------------
#   Authentication  = proving WHO you are (login, or a valid token).
#   Authorization   = deciding WHAT you may do (admin only, own data only).
#   Authorized user   -> valid token -> request allowed.
#   Unauthorized user -> missing/invalid/expired token -> 401.
#   (401 = "I don't know who you are".  403 = "I know who you are, but you may not do this".)
#
# ------------------------------------------------------------
# WHAT IS A JWT (JSON Web Token)?
# ------------------------------------------------------------
#   A JWT is a string of 3 parts joined by dots:   HEADER . PAYLOAD . SIGNATURE
#   It is what the server hands out after a successful login.
#
#   Real example decoded from a token made by this file:
#
#   1. HEADER     {"alg": "HS256", "typ": "JWT"}
#                 which signing algorithm was used, and that this is a JWT
#
#   2. PAYLOAD    {"sub": "admin", "exp": 1794319956}
#                 the data ("claims"):
#                   sub = subject, WHO the token is about
#                   exp = expiry time (Unix seconds); after this the token is rejected
#
#   3. SIGNATURE  HMAC-SHA256( header + "." + payload , SECRET_KEY )
#                 a fingerprint made with the server's secret key.
#                 Change even one letter of the payload and it no longer matches.
#
#   IMPORTANT:
#   - The payload is only ENCODED (base64), NOT encrypted. Anyone can read it.
#     Never put passwords or secrets inside a token.
#   - The signature does not hide data. It PROVES the token was not changed and
#     was created by someone who knows the secret key.
#   - The server stores nothing about your login (it is "stateless"): it just
#     re-checks the signature on every request.
#
# ------------------------------------------------------------
# SIGNING ALGORITHMS
# ------------------------------------------------------------
#   HS256  ONE shared secret key signs AND verifies. Simple, good for a small app. (we use this)
#   RS256  a key PAIR: the private key signs, the public key verifies.
#          Used in production when other services must verify tokens but must not be able to
#          create them.
#   ES256  also a public/private key pair, built on elliptic curves (smaller, faster keys).
# ============================================================
from datetime import datetime, timedelta, timezone

from fastapi import FastAPI, Depends, HTTPException, Header
from jose import jwt  # python-jose: JOSE = JavaScript Object Signing and Encryption (the JWT standard family)

app = FastAPI()

# ------------------------------------------------------------
# SETTINGS
# SECRET_KEY: used to sign and to verify. Whoever knows it can make valid tokens, so it
#             must stay secret (real apps: read it from an environment variable, never
#             write it in the code or commit it).
# ALGORITHM : how the signature is calculated (see above).
# ------------------------------------------------------------
SECRET_KEY = "mysecret"
ALGORITHM = "HS256"


# ------------------------------------------------------------
# STEP 3: create_token(): build the payload and SIGN it.
#   We add "exp" (now + 30 minutes) so the token stops working by itself.
#   jwt.encode(payload, key, algorithm=) returns the finished "xxxx.yyyy.zzzz" string.
#   NOTE: the keyword is `algorithm` (a typo like `algorighm` raises a TypeError).
# ------------------------------------------------------------
def create_token(data: dict):
    to_encode = data.copy()  # copy, so we don't change the caller's dict
    expire = datetime.now(timezone.utc) + timedelta(minutes=30)
    to_encode.update({
        "exp": expire,
    })
    token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return token


# ------------------------------------------------------------
# STEPS 1, 2, 4: LOGIN API (token generation)
#   POST /login?username=admin&password=1234
#   - wrong username/password -> 401, no token
#   - correct                 -> {"access_token": "<token>"}
#   NOTE: the path must start with "/" -> "/login" (not "login"), or Swagger builds a
#   broken URL like http://localhost:5000login.
#   (Demo only: hard-coded user, password in the URL. See "REAL APPS" below.)
# ------------------------------------------------------------
@app.post("/login")
def login(username: str, password: str):
    if username != "admin" or password != "1234":
        raise HTTPException(
            status_code=401,
            detail="Invalid username and password",
        )
    token = create_token({
        "sub": username,  # "subject": who this token belongs to
    })
    return {
        "access_token": token,
    }


# ------------------------------------------------------------
# STEPS 6, 7: VERIFY TOKEN: a dependency (Depends, see ex12).
#   It reads the header named `token`, then jwt.decode() does BOTH checks for us:
#     1. is the signature genuine?   (not tampered, made with our SECRET_KEY)
#     2. is the token not expired?   (the "exp" time has not passed)
#   If either fails it raises an error -> we answer 401.
#   If OK it returns the payload ({"sub": "admin", "exp": ...}) which the route receives.
#
#   algorithms=[ALGORITHM] (a LIST) tells it which algorithms it may accept.
# ------------------------------------------------------------
def verify_token(token: str = Header(None)):
    if token is None:
        raise HTTPException(status_code=401, detail="Token missing")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except Exception as e:
        # f"{e}" shows the real reason while learning. In a real app, don't leak it
        # to the client; send a plain "Invalid token" and log the reason on the server.
        raise HTTPException(
            status_code=401,
            detail=f"Invalid token: {e}",
        )


# ------------------------------------------------------------
# STEP 8: PROTECTED API: only reachable with a valid token.
#   Depends(verify_token) runs FIRST. If it raises 401 the function body never runs.
#   `user` is whatever verify_token returned (the payload).
# ------------------------------------------------------------
@app.get("/secure")
def secure_data(user=Depends(verify_token)):
    return {
        "message": "Secure Data Accessed",
        "user": user,
    }


# ============================================================
# TEST IT IN SWAGGER (http://127.0.0.1:8000/docs)
# ============================================================
#   1. POST /login -> Try it out -> username = admin, password = 1234 -> Execute
#   2. In the response copy ONLY the token (the characters BETWEEN the quotes)
#   3. GET /secure -> Try it out -> paste it into the `token` field -> Execute -> 200
#
# WHAT I SAW (checked by running it):
#   valid token                        -> 200 {"message": "Secure Data Accessed", "user": {...}}
#   no token header                    -> 401 "Token missing"
#   expired token                      -> 401 "Invalid token: Signature has expired."
#   payload edited (sub -> "hacker")   -> 401 "Invalid token: Signature verification failed."
#   signed with a different secret     -> 401 "Invalid token: Signature verification failed."
#   wrong username/password at /login  -> 401 "Invalid username and password"
#
# 401 ON /secure? CHECK THESE (all of them happened while building this):
#   - quotes copied with the token   ("eyJ..." instead of eyJ...)     -> paste WITHOUT quotes
#   - "Bearer " typed before token   -> this route wants the RAW token only
#   - wrong header name              -> this route reads a header called `token`
#                                       (not `Authorization`)
#   - token older than 30 minutes    -> call /login again
#   - a character cut off / extra space at the end
#   Read the message after "Invalid token:"; it tells you the real reason.
# ============================================================
# REAL APPS DO MORE (this file is the learning version)
# ============================================================
#   - users come from a database, passwords are HASHED (never stored as plain text)
#   - the password is sent in a POST body / form over HTTPS, never in the URL
#   - SECRET_KEY comes from an environment variable
#   - the token is sent as  Authorization: Bearer <token>  (FastAPI's OAuth2PasswordBearer
#     reads it and gives Swagger an "Authorize" button)
#   - a token cannot be cancelled before it expires; use short lifetimes (+ refresh tokens)
#
# LIBRARY NOTE
#   This file uses python-jose. FastAPI's official tutorial now uses PyJWT instead
#   (pip install pyjwt), because python-jose is barely maintained. The code is almost
#   identical:  import jwt  ->  jwt.encode(payload, key, algorithm=...)  and
#   jwt.decode(token, key, algorithms=[...]);  errors are jwt.InvalidTokenError.
# ============================================================
# INTERVIEW QUESTIONS (one-liners)
# ============================================================
# --- Basics ---
# Q: What is authentication?
# A: Verifying WHO the user is: by login (username/password) or by a valid token.
#
# Q: Authentication vs authorization?
# A: Authentication = who are you; authorization = what are you allowed to do.
#
# Q: 401 vs 403?
# A: 401 = not authenticated (no/invalid/expired token); 403 = authenticated but not allowed.
#
# --- JWT ---
# Q: What is JWT?
# A: JSON Web Token: a signed string (header.payload.signature) the server gives after login,
#    which the client sends back to prove who it is.
#
# Q: How many parts does a JWT have, and what are they?
# A: Three: header (algorithm + type), payload (claims like sub and exp), signature (proof
#    it was not changed).
#
# Q: Is a JWT encrypted?
# A: No. The payload is only base64-encoded, so anyone can read it; the signature only
#    prevents tampering. Never store passwords or secrets in it.
#
# Q: What do sub and exp mean?
# A: sub = subject (who the token is for); exp = expiry time, after which the token is rejected.
#
# Q: Why should a token expire?
# A: If it is stolen, it only works for a short time, which limits the damage.
#
# Q: HS256 vs RS256 vs ES256?
# A: HS256 = one shared secret for signing and verifying; RS256 = RSA key pair (private signs,
#    public verifies); ES256 = key pair on elliptic curves (smaller and faster).
#
# --- Token-based authentication ---
# Q: How does token-based authentication work?
# A: Login -> server checks credentials and signs a token -> client stores it -> client sends it
#    with every request -> server verifies signature + expiry -> allows or returns 401.
#
# Q: How does the server know a token was not tampered with?
# A: It recalculates the signature with its SECRET_KEY; if the payload changed, the signature
#    no longer matches and decoding fails.
#
# Q: Why is it called stateless?
# A: The server keeps no session for the user; everything it needs is inside the token.
#
# Q: Where does the client send the token?
# A: Usually in the Authorization header as "Bearer <token>" (here simplified to a `token` header).
#
# Q: What if the SECRET_KEY leaks?
# A: Anyone can forge valid tokens for any user; change the key (this logs everyone out).
#
# Q: How is verify_token connected to Depends?
# A: It is a dependency (ex12): FastAPI runs it before the route, and a 401 stops the route.
