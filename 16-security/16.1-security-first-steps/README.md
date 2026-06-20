# 16.1 — Security First Steps

> Official docs: https://fastapi.tiangolo.com/tutorial/security/first-steps/

## What you'll learn

Build the smallest secure-ish flow: a `/token` endpoint that accepts a username
and password (via `OAuth2PasswordRequestForm`) and returns a fake token, plus a
protected route that reads the token.

> This is intentionally **insecure** (the token is just the username). Subchapters
> 16.3 and 16.4 make it real.

---

## What is this — and why does it matter?

### The concept
This is the **smallest login flow**: a `/token` endpoint that takes username +
password (via `OAuth2PasswordRequestForm`) and returns a token, plus a protected
route that reads the token. It's the skeleton of OAuth2 password flow.

### The problem it solves
Before adding hashing and JWTs (crypto is easy to get wrong), you need the
*shape* of OAuth2 working: form in, token out, token sent back on later
requests. Get the mechanics right first, then layer security on top in 16.4.

### When you'd use it in a real app
- **Learning only** — this is a stepping stone, never production (the "token" is
  just the username, trivially forgeable).
- As the first step when building auth, before you understand the full flow.

### Real-world example
You're building auth for the first time. You wire up `/token` returning a fake
token and a protected route reading it. You can now click "Authorize" in `/docs`,
log in, and call protected routes — the whole flow works end to end. Once it
does, you swap the fake token for a real signed JWT (16.4) without changing the
flow's shape.

---

## Step 1 — Read this first

Open the official **Security - First Steps** page (link above).

Plain summary: `OAuth2PasswordRequestForm` is a ready-made form dependency that
reads `username` and `password` from a form body (the standard OAuth2 way). Your
`/token` endpoint receives it, "checks" the credentials, and returns
`{"access_token": ..., "token_type": "bearer"}`.

---

## Step 2 — Type this

```python
from fastapi import Depends, FastAPI
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

app = FastAPI()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


@app.post("/token")
async def login(form: OAuth2PasswordRequestForm = Depends()):
    # 👈 OAuth2PasswordRequestForm reads username + password from a form body
    # 👈 (it's a dependency, so Depends() with no arg infers it)
    return {"access_token": form.username, "token_type": "bearer"}
    # 👈 FAKE token = the username itself (insecure; replaced in 16.4)


@app.get("/items/")
async def read_items(token: str = Depends(oauth2_scheme)):
    # 👈 pulls the Bearer token from the Authorization header
    return {"token": token}
```

Notes:
- `OAuth2PasswordRequestForm` requires `python-multipart` (included in
  `fastapi[standard]`).
- The response shape `{"access_token": ..., "token_type": "bearer"}` is the
  OAuth2 standard — the `/docs` Authorize button knows how to use it.

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

---

## Step 4 — Check it

**Get a token** (form-encoded username + password):
```bash
curl -X POST "http://127.0.0.1:8000/token" -d "username=johndoe&password=secret"
```
Expected: `{"access_token":"johndoe","token_type":"bearer"}`

**Use the token** on the protected route:
```bash
curl "http://127.0.0.1:8000/items/" -H "Authorization: Bearer johndoe"
```
Expected: `{"token":"johndoe"}`

**Protected route without token:**
```bash
curl -i "http://127.0.0.1:8000/items/"
```
Expected: `401` and `{"detail":"Not authenticated"}`.

**The full flow in `/docs`:**
1. Open http://127.0.0.1:8000/docs → click the green **Authorize** button.
2. Enter `username=johndoe`, `password=secret` → **Authorize**.
3. Now call `GET /items/` → it sends the token for you and returns `200`.

---

## Step 5 — Tiny challenge

In `/token`, reject the user `evil` by raising `HTTPException(400, "Banned user")`
when `form.username == "evil"`. Confirm `/token` with `username=evil` returns
`400`, while `johndoe` still works.

---

## Recap

- `OAuth2PasswordRequestForm` (a dependency) reads `username` + `password` from a
  form body — the standard OAuth2 login payload.
- `/token` returns `{"access_token": ..., "token_type": "bearer"}`.
- `OAuth2PasswordBearer` extracts the Bearer token on protected routes.
- The token here is fake (= the username). 16.4 makes it a real signed JWT.

Next: `../16.2-get-current-user/README.md`
