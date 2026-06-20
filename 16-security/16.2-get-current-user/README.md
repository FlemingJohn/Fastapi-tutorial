# 16.2 — Get Current User

> Official docs: https://fastapi.tiangolo.com/tutorial/security/get-current-user/

## What you'll learn

Turn "I have a token" into "I have a **user object**" by writing a dependency
that decodes the token and returns the user. Routes then depend on **the user**,
not the raw token.

---

## What is this — and why does it matter?

### The concept
`get_current_user` is a dependency that turns the raw token into a **User
object**. Routes then depend on **the user**, not the token — they receive a
clean, typed object and never deal with decoding themselves.

### The problem it solves
Routes don't care about tokens — they care about users. If every route decoded
the token itself, you'd duplicate decoding logic everywhere (and inevitably
miss it on one route — a security hole). Centralizing it in one dependency means
decoding lives in one place and every route gets a consistent User.

### When you'd use it in a real app
- **Any** authenticated app, the moment you can extract a token.
- On every protected route: `current_user: User = Depends(get_current_user)`.
- As the base layer you extend (e.g. `get_current_active_user` in 16.4).

### Real-world example
15 routes all need "who is calling this?" Without this dependency, each route
opens with 5 lines of token-decoding boilerplate. With
`current_user = Depends(get_current_user)`, those 5 lines become one
declaration — decoding lives in one function, and a route that forgets auth
simply won't have the `current_user` argument (a visible signal it's unprotected).

---

## Step 1 — Read this first

Open the official **Get Current User** page (link above).

Plain summary: instead of every route doing `token = Depends(oauth2_scheme)` and
decoding it, you write one `get_current_user(token = Depends(oauth2_scheme))`
dependency that returns a `User`. Routes depend on `get_current_user` and
receive a clean user object. This is a **sub-dependency** (chapter 15.2).

---

## Step 2 — Type this

```python
from fastapi import Depends, FastAPI
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel

app = FastAPI()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


class User(BaseModel):          # 👈 the clean shape routes want to work with
    username: str
    email: str | None = None
    disabled: bool | None = None


def fake_decode_token(token) -> User:
    # 👈 STAND-IN for real JWT decoding (done in 16.4)
    return User(username=token + "fakedecoded", email="john@example.com")


async def get_current_user(token: str = Depends(oauth2_scheme)):
    # 👈 this dependency: token in → User out
    user = fake_decode_token(token)
    return user


@app.get("/users/me")
async def read_users_me(current_user: User = Depends(get_current_user)):
    # 👈 the route depends on get_current_user, NOT on the raw token
    return current_user
```

The chain: `read_users_me` → `get_current_user` → `oauth2_scheme`. FastAPI runs
them in order and hands `read_users_me` a `User`.

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

---

## Step 4 — Check it

**Without token → 401:**
```bash
curl -i "http://127.0.0.1:8000/users/me"
```
Expected: `401` and `{"detail":"Not authenticated"}`.

**With a (fake) token:**
```bash
curl "http://127.0.0.1:8000/users/me" -H "Authorization: Bearer abc"
```
Expected:
```json
{"username":"abcfakedecoded","email":"john@example.com","disabled":null}
```

The route got a **User object**, not a token string — that's the whole point.

---

## Step 5 — Tiny challenge

Add `disabled: bool = False` handling: create `get_current_active_user(current_user:
User = Depends(get_current_user))` that raises `HTTPException(400, "Inactive
user")` if `current_user.disabled` is `True`. Change `/users/me` to depend on the
**active** user. Confirm a `disabled=True` user (hardcode one in
`fake_decode_token`) gets `400`.

---

## Recap

- Write `get_current_user(token = Depends(oauth2_scheme))` → returns a `User`.
- Routes depend on `get_current_user` and receive a clean user object.
- This is a sub-dependency chain (route → get_current_user → oauth2_scheme).
- `fake_decode_token` is a placeholder; 16.4 replaces it with real JWT decoding.

Next: `../16.3-simple-oauth2/README.md`
