# 16.3 — Simple OAuth2 with Password and Bearer

> Official docs: https://fastapi.tiangolo.com/tutorial/security/simple-oauth2/

## What you'll learn

Wire `/token` and `get_current_user` together so login returns a token and
protected routes turn that token into a real user — still with a fake "decode"
(no hashing or JWT yet; that's 16.4).

---

## What is this — and why does it matter?

### The concept
This wires `/token` and `get_current_user` together so the **full login → access
flow works end to end** — but with a fake "decode" (the token is just the
username). Login returns a token; send it on a protected route; get the user
back.

### The problem it solves
You want to test the *entire* flow (log in, get token, use token, get user, get
errors on bad token) *before* adding cryptography. This is the dress rehearsal:
if the mechanics work here, swapping in real JWTs (16.4) is a small change, not
a rewrite.

### When you'd use it in a real app
- **Learning only** — still not production (no password hashing, tokens aren't
  signed, anyone can forge one).
- To validate the flow before you commit to the crypto layer.

### Real-world example
You can now log in via `/docs` Authorize (`johndoe` / `fakesecret`) and hit
`/users/me` to see your profile. The mechanics work. The *only* things left for
production are: hash the passwords (so a DB leak doesn't expose them) and sign
the tokens (so they can't be forged) — both done in 16.4.

---

## Step 1 — Read this first

Open the official **Simple OAuth2 with Password and Bearer** page (link above).

Plain summary: combine 16.1 and 16.2. The `/token` endpoint checks the username
+ password against a fake in-memory "database" and returns a token. The
`get_current_user` dependency turns the token back into a user. Now the whole
login → access flow works end to end (just without secure hashing/signing).

---

## Step 2 — Type this

```python
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel

app = FastAPI()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

fake_users_db = {                       # 👈 pretend database (plaintext — fixed in 16.4)
    "johndoe": {
        "username": "johndoe",
        "email": "john@example.com",
        "hashed_password": "fakesecret",   # 👈 NOT really hashed yet
        "disabled": False,
    }
}


class User(BaseModel):
    username: str
    email: str | None = None
    disabled: bool | None = None


def get_user(db, username: str):
    if username in db:
        return User(**{k: v for k, v in db[username].items() if k != "hashed_password"})


def fake_decode_token(token):
    # 👈 stand-in: looks up the user by "token == username" (insecure)
    return get_user(fake_users_db, token)


async def get_current_user(token: str = Depends(oauth2_scheme)):
    user = fake_decode_token(token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


@app.post("/token")
async def login(form: OAuth2PasswordRequestForm = Depends()):
    user_dict = fake_users_db.get(form.username)
    if not user_dict:
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    if form.password != user_dict["hashed_password"]:   # 👈 plaintext check (16.4 fixes)
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    return {"access_token": user_dict["username"], "token_type": "bearer"}


@app.get("/users/me")
async def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user
```

Now: login as `johndoe` / `fakesecret` → get a token (= `"johndoe"`) → use it →
get the user back.

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

---

## Step 4 — Check it

**Login (wrong password → 400):**
```bash
curl -i -X POST "http://127.0.0.1:8000/token" -d "username=johndoe&password=wrong"
```
Expected: `400` and `{"detail":"Incorrect username or password"}`.

**Login (correct → token):**
```bash
curl -X POST "http://127.0.0.1:8000/token" -d "username=johndoe&password=fakesecret"
```
Expected: `{"access_token":"johndoe","token_type":"bearer"}`.

**Access protected route with the token:**
```bash
curl "http://127.0.0.1:8000/users/me" -H "Authorization: Bearer johndoe"
```
Expected: `{"username":"johndoe","email":"john@example.com","disabled":false}`.

**Bad token → 401:**
```bash
curl -i "http://127.0.0.1:8000/users/me" -H "Authorization: Bearer nobody"
```
Expected: `401` and `{"detail":"Invalid authentication credentials"}`.

**Full flow in `/docs`:** Authorize with `johndoe` / `fakesecret`, then call
`/users/me` → `200` with the user object.

---

## Step 5 — Tiny challenge

Add a second fake user `alice` (password `alicepass`, `disabled=True`) to
`fake_users_db`. Add `get_current_active_user` that raises `400 "Inactive user"`
when `disabled` is `True`, and make `/users/me` depend on it. Confirm logging in
as `alice` and accessing `/users/me` returns `400`.

---

## Recap

- `/token` checks credentials against a fake DB and returns a token.
- `get_current_user` turns the token into a `User` (or `401` if invalid).
- The whole login → access flow now works end to end.
- Still **insecure**: passwords are plaintext and the token isn't signed.
  Chapter 16.4 fixes both with bcrypt hashing and JWT.

Next: `../16.4-oauth2-jwt/README.md`
