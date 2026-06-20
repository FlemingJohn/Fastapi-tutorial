# 15.2 — Sub-dependencies

> Official docs: https://fastapi.tiangolo.com/tutorial/dependencies/sub-dependencies/

## What you'll learn

Chain dependencies: a dependency that itself depends on another dependency.
FastAPI resolves the whole chain for you.

---

## What is this — and why does it matter?

### The concept
A **sub-dependency** is a dependency that itself uses `Depends(...)` —
dependencies can depend on other dependencies, forming a chain. FastAPI
resolves the whole chain in order and passes each result to the next.

### The problem it solves
Real logic is layered: "get the current user" depends on "decode the token"
depends on "read the header." Writing that as one big function mixes concerns
and is hard to test. Sub-dependencies let you build small, focused pieces
(each doing one thing) and compose them — and each piece is reusable and
testable on its own.

### When you'd use it in a real app
- Auth chains: `get_current_active_user` → `get_current_user` →
  `get_token_from_header` → `decode_jwt`.
- Any time one piece of setup needs another piece to run first.
- When you want to swap a layer (e.g. mock the DB layer in tests).

### Real-world example
`get_current_active_user` → `get_current_user` → `get_token_from_header` →
`decode_jwt`. Each layer does one thing. If any layer fails (bad token, expired,
inactive user), the chain stops there with the right error. You compose four
tiny functions into "who is this user, and are they allowed?" — no 50-line
function doing everything.

---

## Step 1 — Read this first

Open the official **Sub-dependencies** page (link above).

Plain summary: dependencies can use `Depends(...)` too. If `B` depends on `A`,
and your route depends on `B`, FastAPI runs `A` first, feeds its result to `B`,
then feeds `B`'s result to your route. You can nest as deep as you need.

---

## Step 2 — Type this

```python
from fastapi import Depends, FastAPI, HTTPException

app = FastAPI()


def query_extractor(q: str | None = None):
    # 👈 the inner dependency: pulls q from the query string
    return q


def query_checker(q: str | None = Depends(query_extractor)):
    # 👈 this dependency depends on ANOTHER dependency
    if q == "badword":
        raise HTTPException(status_code=400, detail="Bad word")
    return q + "_checked" if q else None    # 👈 transforms the value


@app.get("/search/")
async def search(q: str | None = Depends(query_checker)):
    # 👈 the route depends on query_checker, which depends on query_extractor
    return {"q": q}
```

Flow for `GET /search/?q=hello`:
1. `query_extractor(q="hello")` → returns `"hello"`.
2. `query_checker(q="hello")` → returns `"hello_checked"`.
3. `search(q="hello_checked")` → returns `{"q": "hello_checked"}`.

Flow for `GET /search/?q=badword`: `query_checker` raises `400` — the route
never runs.

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

---

## Step 4 — Check it

```bash
curl "http://127.0.0.1:8000/search/?q=hello"
```
Expected: `{"q":"hello_checked"}` (the value was transformed by the chain).

```bash
curl -i "http://127.0.0.1:8000/search/?q=badword"
```
Expected: `400` with `{"detail":"Bad word"}`.

```bash
curl "http://127.0.0.1:8000/search/"
```
Expected: `{"q":null}` (no `q` sent).

---

## Step 5 — Tiny challenge

Add a third layer: make `query_checker` depend on a new `query_logger(q=
Depends(query_extractor))` that just returns `q` (simulating logging). Confirm
`/search/?q=hi` still returns `{"q":"hi_checked"}` — the chain now has three
links.

---

## Recap

- A dependency can itself use `Depends(...)`, forming a chain.
- FastAPI resolves the chain in order and passes each result to the next.
- If any dependency raises (e.g. `HTTPException`), the request stops there.
- Sub-dependencies let you compose small, focused pieces into bigger behaviors.

Next: `../15.3-dependencies-in-path-operation-decorators/README.md`
