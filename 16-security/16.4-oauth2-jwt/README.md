# 16.4 — OAuth2 with Password (and hashing), Bearer with JWT tokens

> Official docs: https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/

## What you'll learn

Make security **real**: hash passwords with bcrypt, and sign login tokens as
JWTs so they can't be tampered with. This is the production-ready pattern.

---

## What is this — and why does it matter?

### The concept
This is **real, production-grade auth**: passwords are hashed with **bcrypt**
(one-way; the plaintext is never stored), and login tokens are signed as **JWTs**
(signed JSON; tampering breaks the signature). The two cryptographic tools that
make 16.3 safe.

### The problem it solves
In 16.3 the "token" was just the username — anyone could forge one and log in as
anyone. And passwords were plaintext — a DB leak exposed every user's password.
**Hashing** protects passwords at rest (bcrypt can't be reversed). **JWT
signing** makes tokens unforgeable without your `SECRET_KEY`. These two fixes
close the two doors attackers go after first.

### When you'd use it in a real app
- **Production.** Any real app with login.
- Anywhere you store user credentials.
- Any API where tokens grant access to private data.

### Real-world example
Two worst-case scenarios, both handled:
1. **Your DB is stolen.** Hashed passwords can't be reversed (bcrypt is
   deliberately slow to crack) — users' passwords stay safe.
2. **An attacker intercepts a token and changes a byte** (e.g. flips the
   username to "admin"). `jwt.decode` fails the signature check → `401`. The
   token is useless without your `SECRET_KEY`.

---

## Step 1 — Read this first

Open the official **OAuth2 with Password (and hashing), Bearer with JWT tokens**
page (link above).

Plain summary:
- **Hashing** (passlib + bcrypt): store passwords as one-way hashes. When a user
  logs in, hash the entered password and compare hashes — you never store or see
  the plaintext.
- **JWT** (python-jose): the token returned at login is a signed JSON object
  ("JSON Web Token"). It contains a claim like `{"sub": "johndoe", "exp": ...}`.
  The signature means if anyone changes the token, decoding fails.

> Install the two extra libraries (not part of `fastapi[standard]`):
> ```bash
> pip install "python-jose[cryptography]" "passlib[bcrypt]"
> ```
> Note: if `bcrypt` 5.x is installed you'll hit a passlib error. Pin a working
> version: `pip install "bcrypt==4.0.1"`. (This was needed while verifying this
> chapter.)

---

## Step 2 — Type this

```python
from datetime import datetime, timedelta, timezone
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel

# 👈 --- config ---
SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
# 👈 a long random string used to SIGN tokens (keep it secret! load from env in real apps)
ALGORITHM = "HS256"                       # 👈 signing algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = 30          # 👈 tokens live 30 minutes

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
# 👈 passlib context configured to use bcrypt
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

app = FastAPI()

fake_users_db = {
    "johndoe": {
        "username": "johndoe",
        "hashed_password": pwd_context.hash("secret"),   # 👈 bcrypt hash of "secret"
        "email": "john@example.com",
        "disabled": False,
    }
}


class Token(BaseModel):
    access_token: str
    token_type: str


class User(BaseModel):
    username: str
    email: str | None = None
    disabled: bool | None = None


# 👈 --- password helpers ---
def verify_password(plain, hashed):
    return pwd_context.verify(plain, hashed)   # 👈 hash "plain", compare to "hashed"


def authenticate_user(db, username, password):
    user = db.get(username)
    if not user or not verify_password(password, user["hashed_password"]):
        return False
    return user


# 👈 --- JWT helpers ---
def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})            # 👈 expiry claim
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)  # 👈 signed token


async def get_current_user(token: str = Depends(oauth2_scheme)):
    cred_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])  # 👈 verify signature
        username = payload.get("sub")           # 👈 "sub" = subject = username
        if username is None:
            raise cred_exc
    except JWTError:
        raise cred_exc                          # 👈 bad signature / expired → 401
    user = fake_users_db.get(username)
    if user is None:
        raise cred_exc
    return User(**{k: v for k, v in user.items() if k != "hashed_password"})


async def get_current_active_user(current_user: User = Depends(get_current_user)):
    if current_user.disabled:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user


# 👈 --- routes ---
@app.post("/token", response_model=Token)
async def login(form: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(fake_users_db, form.username, form.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(
        data={"sub": user["username"]},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/users/me", response_model=User)
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    return current_user
```

Key ideas:
- `pwd_context.hash(pw)` → store this. `pwd_context.verify(pw, stored)` → check
  a login. You never compare plaintext.
- `jwt.encode({...}, SECRET_KEY, algorithm=...)` signs the token. Anyone with the
  token can **read** it, but they can't **change** it without the SECRET_KEY.
- `jwt.decode(token, SECRET_KEY, ...)` verifies the signature and expiry. If
  either is wrong, it raises `JWTError` → you return `401`.

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

---

## Step 4 — Check it

**Login → get a real JWT:**
```bash
curl -X POST "http://127.0.0.1:8000/token" -d "username=johndoe&password=secret"
```
Expected: `{"access_token":"<long jwt string>","token_type":"bearer"}`. The
token has three dot-separated parts (header.payload.signature) — that's a JWT.

**Use it:**
```bash
TOKEN=$(curl -s -X POST "http://127.0.0.1:8000/token" -d "username=johndoe&password=secret" | python -c "import sys,json; print(json.load(sys.stdin)['access_token'])")
curl "http://127.0.0.1:8000/users/me" -H "Authorization: Bearer $TOKEN"
```
Expected: `{"username":"johndoe","email":"john@example.com","disabled":false}`.

**Wrong password → 401:**
```bash
curl -i -X POST "http://127.0.0.1:8000/token" -d "username=johndoe&password=wrong"
```
Expected: `401` and `{"detail":"Incorrect username or password"}`.

**Tampered token → 401:**
```bash
curl -i "http://127.0.0.1:8000/users/me" -H "Authorization: Bearer not.a.jwt"
```
Expected: `401` and `{"detail":"Could not validate credentials"}` (JWT decode
failed → signature invalid).

**Full flow in `/docs`:** Authorize with `johndoe` / `secret` → call `/users/me`
→ `200`. The Authorize button stores the JWT and sends it automatically.

---

## Step 5 — Tiny challenge

Make tokens expire in 1 second: set `ACCESS_TOKEN_EXPIRE_MINUTES` such that
`expires_delta=timedelta(seconds=1)`. Log in, wait 2 seconds, then call
`/users/me` — you should get `401` (token expired). Change it back to 30 minutes.

---

## Recap

- Hash passwords with `passlib` + bcrypt: `hash()` to store, `verify()` to check.
- Sign tokens as JWTs with `python-jose`: `jwt.encode(..., SECRET_KEY, ...)`.
- Decode + verify with `jwt.decode(...)`; a bad signature or expiry raises
  `JWTError` → return `401`.
- The token's `sub` claim carries the username; `exp` carries the expiry.
- Keep `SECRET_KEY` hidden (use an env var in real apps, not a literal).

Next: `../../17-middleware/README.md`
