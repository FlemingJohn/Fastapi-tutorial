# 16 — Security (overview)

> Official docs: https://fastapi.tiangolo.com/tutorial/security/

## What you'll learn

Understand how FastAPI handles authentication — the pieces involved and how they
fit together — before you build a real login flow with JWT tokens.

> This is the **overview** chapter. The hands-on build is in the subchapters
> listed at the bottom.

---

## What is this — and why does it matter?

### The concept
**Security** here means **authentication** — proving who a user is. The standard
web pattern: a user logs in once and gets a **token**; they send that token in
the `Authorization` header on every later request; a dependency decodes the
token and tells you which user it is.

### The problem it solves
Most apps have per-user data. Without auth, anyone can see or edit anyone's
data — your note-taking app shows everyone's notes. Auth answers "who are you?"
*before* a route runs, so routes can filter and protect data by user.

### When you'd use it in a real app
- Any app with user accounts (login, profile, settings).
- Admin panels that only certain users can access.
- APIs where each customer's data must stay private.

### Real-world example
A note-taking app. User A should only see A's notes. The user logs in, gets a
token, and every request includes it. A dependency decodes it → "this is user
A" → the `/notes` route returns only `WHERE owner_id = A`. Without auth,
`/notes` would return every user's notes to anyone who asked.

---

## Step 1 — Read this first

Open the official **Security** page (link above).

Plain summary: "security" here means **authentication** — proving who a user is.
FastAPI provides helper tools in `fastapi.security` (like `OAuth2PasswordBearer`)
that work as **dependencies**. A user logs in once, gets a **token**, and sends
that token in the `Authorization` header on every later request. A dependency
checks the token and gives you the current user.

The flow:
1. Client sends username + password to a `/token` endpoint.
2. Server checks them and returns a signed **token** (JWT).
3. Client stores the token and sends it as `Authorization: Bearer <token>`.
4. A dependency decodes the token and returns the user object.

---

## Step 2 — Type this

This overview just installs the pieces. Type this minimal skeleton so you can
see the shape; the full version is built in the subchapters.

```python
from fastapi import Depends, FastAPI
from fastapi.security import OAuth2PasswordBearer   # 👈 the key security tool

app = FastAPI()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
# 👈 tells clients "get a token by POSTing username+password to /token"


@app.get("/items/")
async def read_items(token: str = Depends(oauth2_scheme)):
    # 👈 oauth2_scheme is a dependency: it pulls the Bearer token from the header
    return {"token": token}
```

Right now this only **extracts** the token — it doesn't validate it. Calling
`/items/` without a token returns `401`; with `Authorization: Bearer abc` it
returns `{"token": "abc"}`. The subchapters add real validation and users.

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

---

## Step 4 — Check it

**No token → 401:**
```bash
curl -i "http://127.0.0.1:8000/items/"
```
Expected: `401 Unauthorized` with `{"detail":"Not authenticated"}`.

**With a (fake) token:**
```bash
curl "http://127.0.0.1:8000/items/" -H "Authorization: Bearer abc"
```
Expected: `{"token":"abc"}`.

In `/docs`, a green **Authorize** button now appears at the top — `OAuth2PasswordBearer`
registered a login scheme. (It won't fully work until subchapter 16.4 wires up
the `/token` endpoint.)

---

## Step 5 — Tiny challenge

Change `tokenUrl="token"` to `tokenUrl="auth"` and reload `/docs`. Notice the
Authorize dialog now points to `/auth` for getting a token. Change it back.

---

## Recap

- `OAuth2PasswordBearer(tokenUrl="token")` declares "tokens come from POST /token"
  and acts as a dependency that extracts the Bearer token.
- Without a token → `401`; with one → the token string is injected.
- The `/docs` UI gets an **Authorize** button automatically.
- Real validation (users, hashing, JWT) is added in the subchapters below.

---

## Subchapters

| #    | Title                       | Link                                          |
|------|-----------------------------|-----------------------------------------------|
| 16.1 | Security First Steps        | ../16.1-security-first-steps/README.md        |
| 16.2 | Get Current User            | ../16.2-get-current-user/README.md            |
| 16.3 | Simple OAuth2 with Bearer   | ../16.3-simple-oauth2/README.md               |
| 16.4 | OAuth2 with JWT             | ../16.4-oauth2-jwt/README.md                  |

Next: `../16.1-security-first-steps/README.md`
